# Automated Testing & Evaluation Framework

A production-ready Flask microservice for **semantic evaluation of LLM / NLP outputs**.  
Integrates Hugging Face Sentence-Transformers for free-text scoring, stores every run in MongoDB, and generates self-contained HTML reports — designed for Agile SDLC sprint testing workflows.

---

## Architecture at a glance

```
POST /api/v1/evaluate
        │
        ▼
 ┌─────────────────┐     cosine similarity     ┌──────────────────────────┐
 │  Flask API      │ ──────────────────────►   │  SemanticEvaluator       │
 │  (Gunicorn)     │ ◄──────────────────────   │  (all-MiniLM-L6-v2)      │
 └────────┬────────┘    score + pass/fail       └──────────────────────────┘
          │
    ┌─────┴──────┐
    ▼            ▼
 MongoDB     HTML Report
 (runs,       (./reports/)
  cases,
  results)
```

---

## Quick start

### Option 1 — Docker Compose (recommended)

```bash
git clone <repo>
cd automated-testing-framework

# 1. Create your .env
cp .env.example .env
# Edit .env — at minimum set SECRET_KEY:
#   python -c "import secrets; print(secrets.token_hex(32))"

# 2. Build and start
docker-compose up --build -d

# 3. Wait ~90 s for model to load, then verify
curl http://localhost:5000/health
# {"status":"healthy","database":"connected","service":"automated-testing-framework"}
```

### Option 2 — Local development

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements-dev.txt
cp .env.example .env            # edit as needed

# MongoDB must be running on localhost:27017
python wsgi.py
```

---

## API reference

### `POST /api/v1/evaluate`

Run a batch of semantic test cases and receive scores + an HTML report.

**Request**
```json
{
  "run_name": "Sprint-14 Semantic QA",
  "sprint_id": "SP-14",
  "threshold": 0.80,
  "test_cases": [
    {
      "name": "Greeting check",
      "expected_output": "Hello! How can I help you today?",
      "actual_output":   "Hello! How may I assist you today?"
    },
    {
      "name": "Refund policy",
      "expected_output": "Refunds are processed within 5-7 business days.",
      "actual_output":   "You will receive your refund in 5 to 7 working days."
    }
  ]
}
```

| Field | Type | Required | Notes |
|---|---|---|---|
| `run_name` | string | ✅ | Max 200 chars |
| `sprint_id` | string | ❌ | e.g. `"SP-14"` |
| `threshold` | float | ❌ | `0.0–1.0`, default `0.75` |
| `test_cases` | array | ✅ | At least 1 item |
| `test_cases[].name` | string | ✅ | |
| `test_cases[].expected_output` | string | ✅ | Ground-truth text |
| `test_cases[].actual_output` | string | ✅ | Model / system output |
| `test_cases[].metadata` | object | ❌ | Any extra fields |

**Response `201 Created`**
```json
{
  "run_id": "3fa85f64-...",
  "status": "completed",
  "summary": {
    "total": 2,
    "passed": 2,
    "failed": 0,
    "pass_rate": 100.0,
    "avg_similarity": 0.9412
  },
  "results": [...],
  "report_url": "/api/v1/reports/3fa85f64-..."
}
```

---

### `GET /api/v1/runs`

List recent runs (newest first).

| Query param | Default | Max |
|---|---|---|
| `page` | 1 | — |
| `limit` | 20 | 100 |

---

### `GET /api/v1/runs/<run_id>`

Full run detail including all per-case results.

---

### `GET /api/v1/reports/<run_id>`

Serve the HTML report for a run.  
Open in a browser or download:
```bash
curl http://localhost:5000/api/v1/reports/<run_id> -o report.html
```

---

### `GET /health`

Returns `200` (healthy) or `503` (degraded — DB unreachable).

---

## Configuration

Copy `.env.example` to `.env` and set values:

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | **required** | Random hex string — `python -c "import secrets; print(secrets.token_hex(32))"` |
| `MONGO_URI` | `mongodb://localhost:27017/testing_framework` | Overridden to service name in docker-compose |
| `MODEL_NAME` | `all-MiniLM-L6-v2` | Any Sentence-Transformers model |
| `SIMILARITY_THRESHOLD` | `0.75` | Default threshold if not sent in request |
| `LOG_LEVEL` | `INFO` | `DEBUG` / `INFO` / `WARNING` / `ERROR` |
| `REPORT_DIR` | `./reports` | Report output directory |
| `LOG_DIR` | `./logs` | JSON log file directory |
| `GUNICORN_WORKERS` | `cpu_count` | Override worker count |

---

## Running tests

```bash
# Unit tests only — no MongoDB needed
pytest tests/test_evaluator.py -v

# All tests (requires MongoDB on localhost)
pytest

# With coverage
pytest --cov=app --cov-report=term-missing

# Via Make
make test-unit
make test-cov
```

---

## Makefile shortcuts

```
make help          # list all commands
make build         # docker-compose build
make up            # start services (detached)
make down          # stop services
make logs          # tail API container logs
make shell         # exec into API container
make test-unit     # fast unit tests, no DB
make test          # full test suite
make clean         # remove __pycache__ etc.
```

---

## Project structure

```
automated-testing-framework/
├── app/
│   ├── __init__.py              # App factory (create_app)
│   ├── config.py                # Config from environment
│   ├── extensions.py            # PyMongo singleton
│   ├── api/
│   │   ├── health.py            # GET /health
│   │   ├── routes.py            # Core evaluation routes
│   │   └── validators.py        # Pydantic request schemas
│   ├── models/
│   │   └── test_result.py       # Pydantic response models
│   └── services/
│       ├── evaluator.py         # Sentence-Transformers (singleton)
│       ├── report_generator.py  # HTML report builder
│       └── logger.py            # JSON structured logging
├── tests/
│   ├── conftest.py
│   ├── test_api.py              # Integration tests
│   └── test_evaluator.py        # Unit tests (no DB)
├── logs/                        # JSON logs (volume-mounted)
├── reports/                     # HTML reports (volume-mounted)
├── Dockerfile                   # Multi-stage, non-root user
├── docker-compose.yml           # API + MongoDB with health deps
├── mongo-init.js                # Index creation on first start
├── gunicorn.conf.py
├── wsgi.py
├── requirements.txt             # Production deps (CPU torch)
├── requirements-dev.txt         # + pytest, coverage
├── Makefile
├── pytest.ini
└── .env.example
```

---

## Deploying to cloud

### AWS ECS / Fargate
1. Push image to ECR: `docker build -t <ecr-uri>/testing-framework . && docker push`
2. Create ECS task definition pointing to ECR image
3. Set environment variables via ECS task secrets (SSM Parameter Store)
4. Use DocumentDB or MongoDB Atlas instead of the compose Mongo service
5. Mount an EFS volume to `/app/reports` for report persistence

### Google Cloud Run
```bash
gcloud builds submit --tag gcr.io/<project>/testing-framework
gcloud run deploy testing-framework \
  --image gcr.io/<project>/testing-framework \
  --set-env-vars MONGO_URI=<atlas-uri>,SECRET_KEY=<key> \
  --memory 2Gi --cpu 2
```

### DigitalOcean App Platform
Use `docker-compose.yml` directly via the DO App Platform "Docker Compose" option.

### General notes
- Set `GUNICORN_WORKERS=2` on small instances (model is ~300 MB RAM per worker)
- Use **MongoDB Atlas** free tier for managed persistence
- Mount `reports/` to object storage (S3, GCS) for durable report access
- Place a reverse proxy (nginx, Caddy) in front for TLS termination
