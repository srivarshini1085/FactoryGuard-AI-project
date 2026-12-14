# FactoryGuard AI

FactoryGuard AI is a local demonstration of an early-warning workflow for
manufacturing operations. It displays synthetic machine snapshots, transparent
rule-based risk assessments, business-impact-ranked alerts, and suggested
actions.

> **Scope and evidence:** This demo uses five synthetic sample records and
> deterministic thresholds. It does not contain a trained or validated ML
> model, real plant telemetry, or measured predictive accuracy. `units_at_risk`
> is an illustrative planning estimate, not a forecast or actual loss.

## Requirements

- Python 3.10 or later (Python 3.11+ recommended)
- Node.js 20 or later and npm
- Windows PowerShell, macOS, or Linux terminal

## Run locally

Open two terminals from the project root.

### 1. Install and start the backend

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

If PowerShell blocks activation, run the venv interpreter directly instead:

```powershell
py -m pip install -r backend\requirements.txt
py -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

The API listens at `http://localhost:8000`; interactive API documentation is
available at `http://localhost:8000/docs`.

### 2. Install and start the frontend

In another terminal:

```text
cd frontend
npm install
```

Copy `frontend/.env.example` to `frontend/.env` (or `.env.local`) and keep:

```dotenv
VITE_USE_MOCK=false
VITE_API_URL=http://localhost:8000
```

Then start Vite:

```text
npm run dev
```

Open the localhost URL printed by Vite (normally `http://localhost:5173`).
The frontend fetches dashboard, machine, alert, and recommendation data from
the running backend; it does not silently substitute mock data on failure.

## Test

From the project root, after installing backend requirements:

```text
python -m unittest backend.test_api -v
```

The tests cover the ranking rule, each required API endpoint, a prediction,
filtering, and invalid input validation.

To check the API manually, use `http://localhost:8000/docs` or these URLs:

```text
GET  http://localhost:8000/api/dashboard
GET  http://localhost:8000/api/machines
GET  http://localhost:8000/api/predictions
GET  http://localhost:8000/api/alerts
GET  http://localhost:8000/api/recommendations
POST http://localhost:8000/api/predict
```

Example POST body:

```json
{
  "machine_id": "M-TEST",
  "line_id": "L-01",
  "temperature": 82,
  "vibration": 5.4,
  "downtime_hours": 1.5,
  "maintenance_overdue": true,
  "material_availability": 0.62,
  "quality_defect_rate": 0.03,
  "workforce_availability": 0.9,
  "production_target": 100,
  "actual_output": 86
}
```

Optional exact-match `machine_id` and `line_id` query filters are supported on
`/api/machines`, `/api/predictions`, `/api/alerts`, and
`/api/recommendations`.

## Risk ranking

`risk_engine/prioritizer.py` orders predictions by
`risk_score × business_impact.units_at_risk`. It uses `heapq` as a max-heap
(negative weighted scores) and a hash map to retrieve each prediction. The
alerts API returns only HIGH and CRITICAL records in that order. The score is a
ranking value, not a probability.

## Project map

```text
backend/             FastAPI endpoints and focused API tests
data/sample_data.csv Synthetic demo records
docs/                Scaling-path presentation slide
frontend/            React + Vite dashboard
risk_engine/         Business-impact ranking utility
CONTRACT.md          Shared request/response contract and field definitions
```

## Production Scaling Path

The one-slide presentation is [docs/production-scaling-path-slide.html](docs/production-scaling-path-slide.html).
It marks Kafka, Temporal, MLflow, and Kubernetes as **designed, not built**.
It can be opened in any browser and printed to PDF.

