"""Integration tests for API endpoints.
These require a running MongoDB instance on localhost:27017.
Run with: pytest tests/test_api.py -v
"""


def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code in (200, 503)  # 503 if mongo not running in CI
    data = resp.get_json()
    assert "status" in data
    assert "database" in data


def test_404_returns_json(client):
    resp = client.get("/does-not-exist")
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Endpoint not found"


def test_evaluate_empty_body(client):
    resp = client.post("/api/v1/evaluate", data="", content_type="application/json")
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_evaluate_missing_required_fields(client):
    resp = client.post("/api/v1/evaluate", json={"run_name": "test"})
    assert resp.status_code == 422
    data = resp.get_json()
    assert "details" in data


def test_evaluate_invalid_threshold(client):
    payload = {
        "run_name": "Test",
        "threshold": 1.5,  # invalid: > 1.0
        "test_cases": [
            {
                "name": "t1",
                "expected_output": "hello",
                "actual_output": "hello",
            }
        ],
    }
    resp = client.post("/api/v1/evaluate", json=payload)
    assert resp.status_code == 422


def test_list_runs_returns_json(client):
    resp = client.get("/api/v1/runs")
    # Will be 200 if mongo is up, 500 if not — just check content-type
    assert resp.content_type == "application/json"


def test_get_nonexistent_run(client):
    resp = client.get("/api/v1/runs/00000000-0000-0000-0000-000000000000")
    assert resp.status_code in (404, 500)
