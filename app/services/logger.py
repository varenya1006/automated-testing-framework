import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from flask import has_request_context, request


class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_obj = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        if hasattr(record, "test_run_id"):
            log_obj["test_run_id"] = record.test_run_id
        if hasattr(record, "test_case_id"):
            log_obj["test_case_id"] = record.test_case_id
        if record.exc_info:
            log_obj["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_obj)


class RequestContextFilter(logging.Filter):
    def filter(self, record):
        if has_request_context():
            record.request_id = request.headers.get("X-Request-ID", "N/A")
            record.method = request.method
            record.path = request.path
        else:
            record.request_id = "N/A"
            record.method = "N/A"
            record.path = "N/A"
        return True


def setup_logging(app):
    log_dir = Path(app.config["LOG_DIR"])
    log_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("testing_framework")
    logger.setLevel(getattr(logging, app.config["LOG_LEVEL"]))
    logger.handlers = []

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(JSONFormatter())
    console_handler.addFilter(RequestContextFilter())
    logger.addHandler(console_handler)

    # File handler
    file_handler = logging.FileHandler(
        log_dir / f"app_{datetime.utcnow().strftime('%Y%m%d')}.log"
    )
    file_handler.setFormatter(JSONFormatter())
    file_handler.addFilter(RequestContextFilter())
    logger.addHandler(file_handler)

    app.logger = logger
