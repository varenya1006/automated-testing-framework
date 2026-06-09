import logging
import uuid
from datetime import datetime, timezone

from bson import json_util
from flask import Blueprint, Response, jsonify, request, send_file
from pydantic import ValidationError

from app.api.validators import TestRunInput
from app.extensions import mongo
from app.services.evaluator import SemanticEvaluator
from app.services.report_generator import ReportGenerator

logger = logging.getLogger("testing_framework")
api_bp = Blueprint("api", __name__)


def _utcnow():
    return datetime.now(timezone.utc)


def _mongo_safe(doc: dict) -> dict:
    """Strip MongoDB-internal _id and convert datetimes to ISO strings."""
    doc = dict(doc)
    if "_id" in doc:
        doc["id"] = str(doc.pop("_id"))
    for key, val in doc.items():
        if isinstance(val, datetime):
            doc[key] = val.isoformat()
    return doc


@api_bp.route("/evaluate", methods=["POST"])
def evaluate():
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "JSON body required"}), 400

        try:
            body = TestRunInput(**data)
        except ValidationError as exc:
            return jsonify({"error": "Validation failed", "details": exc.errors()}), 422

        threshold = body.threshold if body.threshold is not None else 0.75

        evaluator = SemanticEvaluator()
        report_gen = ReportGenerator()

        run_id = str(uuid.uuid4())
        test_case_ids = []
        result_records = []

        logger.info(f"Starting test run {run_id}", extra={"test_run_id": run_id})

        mongo.db.test_runs.insert_one(
            {
                "_id": run_id,
                "run_name": body.run_name,
                "sprint_id": body.sprint_id,
                "status": "running",
                "threshold": threshold,
                "created_at": _utcnow(),
            }
        )

        for tc in body.test_cases:
            tc_id = str(uuid.uuid4())
            test_case_ids.append(tc_id)

            mongo.db.test_cases.insert_one(
                {
                    "_id": tc_id,
                    "run_id": run_id,
                    "name": tc.name,
                    "expected_output": tc.expected_output,
                    "actual_output": tc.actual_output,
                    "metadata": tc.metadata or {},
                    "created_at": _utcnow(),
                }
            )

            eval_result = evaluator.evaluate(tc.expected_output, tc.actual_output, threshold)

            result_id = str(uuid.uuid4())
            record = {
                "_id": result_id,
                "run_id": run_id,
                "test_case_id": tc_id,
                "test_case_name": tc.name,
                **eval_result,
            }
            result_records.append(record)
            mongo.db.results.insert_one(dict(record))  # insert a copy so _id isn't popped later

            logger.info(
                f"Evaluated '{tc.name}': score={eval_result['similarity_score']} passed={eval_result['passed']}",
                extra={"test_run_id": run_id, "test_case_id": tc_id},
            )

        passed = sum(1 for r in result_records if r["passed"])
        total = len(result_records)
        summary = {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "pass_rate": round(passed / total * 100, 2) if total else 0,
            "avg_similarity": (
                round(sum(r["similarity_score"] for r in result_records) / total, 4)
                if total
                else 0
            ),
        }

        mongo.db.test_runs.update_one(
            {"_id": run_id},
            {
                "$set": {
                    "status": "completed",
                    "test_cases": test_case_ids,
                    "results": [r["_id"] for r in result_records],
                    "summary": summary,
                    "completed_at": _utcnow(),
                }
            },
        )

        report_path = report_gen.generate(
            run_name=body.run_name,
            sprint_id=body.sprint_id,
            results=result_records,
            model_used=evaluator.model_name,
            threshold=threshold,
        )

        mongo.db.test_runs.update_one(
            {"_id": run_id}, {"$set": {"report_path": report_path}}
        )

        safe_results = [_mongo_safe(r) for r in result_records]

        return (
            jsonify(
                {
                    "run_id": run_id,
                    "status": "completed",
                    "summary": summary,
                    "results": safe_results,
                    "report_url": f"/api/v1/reports/{run_id}",
                }
            ),
            201,
        )

    except Exception as e:
        logger.exception("Evaluation failed")
        return jsonify({"error": "Internal server error", "detail": str(e)}), 500


@api_bp.route("/runs", methods=["GET"])
def list_runs():
    try:
        page = max(int(request.args.get("page", 1)), 1)
        limit = min(int(request.args.get("limit", 20)), 100)
        skip = (page - 1) * limit

        runs = list(
            mongo.db.test_runs.find({}, {"test_cases": 0, "results": 0})
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )
        total = mongo.db.test_runs.count_documents({})
        return jsonify(
            {
                "runs": [_mongo_safe(r) for r in runs],
                "pagination": {"page": page, "limit": limit, "total": total},
            }
        )
    except Exception as e:
        logger.exception("Failed to list runs")
        return jsonify({"error": str(e)}), 500


@api_bp.route("/runs/<run_id>", methods=["GET"])
def get_run(run_id):
    try:
        run = mongo.db.test_runs.find_one({"_id": run_id})
        if not run:
            return jsonify({"error": "Run not found"}), 404

        results = list(mongo.db.results.find({"run_id": run_id}))
        return jsonify(
            {
                "run": _mongo_safe(run),
                "results": [_mongo_safe(r) for r in results],
            }
        )
    except Exception as e:
        logger.exception(f"Failed to get run {run_id}")
        return jsonify({"error": str(e)}), 500


@api_bp.route("/reports/<run_id>", methods=["GET"])
def get_report(run_id):
    try:
        run = mongo.db.test_runs.find_one({"_id": run_id}, {"report_path": 1})
        if not run or not run.get("report_path"):
            return jsonify({"error": "Report not found"}), 404

        return send_file(run["report_path"], mimetype="text/html")
    except Exception as e:
        logger.exception(f"Failed to serve report for {run_id}")
        return jsonify({"error": str(e)}), 500
