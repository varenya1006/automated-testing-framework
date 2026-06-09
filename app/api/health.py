import logging

from flask import Blueprint, jsonify

from app.extensions import mongo

logger = logging.getLogger("testing_framework")
health_bp = Blueprint("health", __name__)


@health_bp.route("", methods=["GET"])
def health_check():
    db_status = "disconnected"
    try:
        result = mongo.db.command("ping")
        if result.get("ok") == 1.0:
            db_status = "connected"
    except Exception as exc:
        logger.warning(f"Health check DB ping failed: {exc}")

    healthy = db_status == "connected"
    return (
        jsonify(
            {
                "status": "healthy" if healthy else "degraded",
                "database": db_status,
                "service": "automated-testing-framework",
            }
        ),
        200 if healthy else 503,
    )
