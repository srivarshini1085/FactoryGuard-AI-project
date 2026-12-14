# FactoryGuard AI integration contract

This contract is the shared boundary between the manufacturing data, risk
engine, FastAPI backend, and React frontend.

## Manufacturing record

All values are one machine's current operational snapshot:

```json
{
  "machine_id": "M-101",
  "line_id": "L-01",
  "temperature": 82.0,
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

`material_availability` and `workforce_availability` are fractions from 0 to 1.
`quality_defect_rate` is a fraction from 0 to 1. Counts and durations must be
non-negative. Machine and line identifiers are non-empty strings.

## Prediction

The backend returns the input snapshot with this prediction shape:

```json
{
  "machine_id": "M-101",
  "line_id": "L-01",
  "risk_score": 70,
  "risk_level": "HIGH",
  "disruption_type": "Machine Downtime",
  "top_factors": ["Elevated temperature", "Overdue maintenance"],
  "recommended_actions": ["Schedule a maintenance inspection"],
  "explanation": "Elevated temperature and overdue maintenance indicate elevated operational risk.",
  "business_impact": {
    "units_at_risk": 70,
    "basis": "Illustrative exposure: production_target × risk_score / 100"
  }
}
```

Risk scoring is a transparent, deterministic rules demonstration. It is not a
trained or validated ML model and does not provide a probability of failure.
`units_at_risk` is a planning estimate based on the stated formula, not a
measured loss or guaranteed outcome.

## API

All endpoints are prefixed with `/api`; responses are JSON.

| Method | Path | Response |
|---|---|---|
| GET | `/api/dashboard` | Plant-level counts and illustrative exposure |
| GET | `/api/machines` | Machine snapshots and current predictions |
| GET | `/api/predictions` | Current predictions |
| POST | `/api/predict` | Prediction for a submitted manufacturing record |
| GET | `/api/alerts` | HIGH and CRITICAL predictions, ranked by `risk_score × units_at_risk` |
| GET | `/api/recommendations` | Risk-ranked suggested actions |

`machine_id` and `line_id` are optional exact-match query parameters on
`/machines`, `/predictions`, `/alerts`, and `/recommendations`. The POST body
must match the manufacturing record schema above.

