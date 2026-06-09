"""
Pytest configuration and shared fixtures.
Tests that hit MongoDB require a running Mongo instance or mongomock.
Set MONGO_URI env var to override, or tests will use the default localhost URI.
"""
import os

import pytest

from app import create_app


@pytest.fixture(scope="session")
def app():
    """Create application for the test session."""
    os.environ.setdefault("MONGO_URI", "mongodb://localhost:27017/testing_framework_test")
    os.environ.setdefault("SECRET_KEY", "test-secret-key")
    os.environ.setdefault("REPORT_DIR", "/tmp/test_reports")
    os.environ.setdefault("LOG_DIR", "/tmp/test_logs")

    application = create_app()
    application.config["TESTING"] = True
    yield application


@pytest.fixture
def client(app):
    with app.test_client() as c:
        yield c
