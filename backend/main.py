"""FastAPI demo API for FactoryGuard AI."""

import csv
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from risk_engine.prioritizer import top_risks

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DATA_PATH = PROJECT_ROOT / "data" / "sample_data.csv"


class ManufacturingRecord(BaseModel):
    machine_id: str = Field(min_length=1)
    line_id: str = Field(min_length=1)
    temperature: float = Field(ge=0)
    vibration: float = Field(ge=0)
    downtime_hours: float = Field(ge=0)
    maintenance_overdue: bool
    material_availability: float = Field(ge=0, le=1)
    quality_defect_rate: float = Field(ge=0, le=1)
    workforce_availability: float = Field(ge=0, le=1)
    production_target: int = Field(ge=0)
    actual_output: int = Field(ge=0)


def _load_sample_records() -> list[ManufacturingRecord]:
    with SAMPLE_DATA_PATH.open(encoding="utf-8", newline="") as sample_file:
        return [
            ManufacturingRecord(
                **{
                    **row,
                    "temperature": float(row["temperature"]),
                    "vibration": float(row["vibration"]),
                    "downtime_hours": float(row["downtime_hours"]),
                    "maintenance_overdue": row["maintenance_overdue"].lower() == "true",
                    "material_availability": float(row["material_availability"]),
                    "quality_defect_rate": float(row["quality_defect_rate"]),
                    "workforce_availability": float(row["workforce_availability"]),
                    "production_target": int(row["production_target"]),
                    "actual_output": int(row["actual_output"]),
                }
            )
            for row in csv.DictReader(sample_file)
        ]


def _prediction(record: ManufacturingRecord) -> dict[str, Any]:
    values = record.model_dump()
    factors: list[str] = []
    score = 0

    if record.temperature >= 85:
        score += 25
        factors.append("High temperature")
    elif record.temperature >= 75:
        score += 15
        factors.append("Elevated temperature")

    if record.vibration >= 7:
        score += 20
        factors.append("High vibration")
    elif record.vibration >= 4:
        score += 10
        factors.append("Elevated vibration")

    if record.downtime_hours >= 6:
        score += 20
        factors.append("Extended downtime")
    elif record.downtime_hours >= 2:
        score += 10
        factors.append("Recent downtime")

    if record.maintenance_overdue:
        score += 15
        factors.append("Overdue maintenance")

    if record.material_availability < 0.4:
        score += 20
        factors.append("Low material availability")
    elif record.material_availability < 0.7:
        score += 10
        factors.append("Reduced material availability")

    if record.quality_defect_rate >= 0.05:
        score += 20
        factors.append("High defect rate")
    elif record.quality_defect_rate >= 0.02:
        score += 10
        factors.append("Elevated defect rate")

    if record.workforce_availability < 0.7:
        score += 15
        factors.append("Low workforce availability")
    elif record.workforce_availability < 0.9:
        score += 8
        factors.append("Reduced workforce availability")

    if record.production_target and record.actual_output < record.production_target:
        score += 10
        factors.append("Output below target")

    risk_score = min(score, 100)
    risk_level = (
        "CRITICAL" if risk_score >= 75 else
        "HIGH" if risk_score >= 50 else
        "MEDIUM" if risk_score >= 25 else
        "LOW"
    )

    if any("material" in factor.lower() for factor in factors):
        disruption_type = "Material Shortage"
    elif any("defect" in factor.lower() for factor in factors):
        disruption_type = "Quality Deviation"
    elif any("workforce" in factor.lower() for factor in factors):
        disruption_type = "Workforce Constraint"
    elif any(
        term in factor.lower()
        for factor in factors
        for term in ("temperature", "vibration", "maintenance", "downtime")
    ):
        disruption_type = "Machine Downtime"
    else:
        disruption_type = "Production Shortfall"

    actions: list[str] = []
    if any(term in factor.lower() for factor in factors for term in ("temperature", "vibration", "maintenance", "downtime")):
        actions.append("Schedule a maintenance inspection")
    if any("material" in factor.lower() for factor in factors):
        actions.append("Review material replenishment and supplier timing")
    if any("defect" in factor.lower() for factor in factors):
        actions.append("Inspect the process and verify recent quality checks")
    if any("workforce" in factor.lower() for factor in factors):
        actions.append("Review shift coverage for the affected line")
    if not actions and risk_score >= 25:
        actions.append("Review the production plan for this line")

    explanation = (
        f"{', '.join(factors[:3])} indicate elevated operational risk."
        if factors
        else "No configured risk indicators crossed their warning thresholds."
    )
    units_at_risk = round(record.production_target * risk_score / 100)

    return {
        **values,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "disruption_type": disruption_type,
        "top_factors": factors[:3],
        "recommended_actions": actions or ["Continue routine monitoring"],
        "explanation": explanation,
        "business_impact": {
            "units_at_risk": units_at_risk,
            "basis": "Illustrative exposure: production_target × risk_score / 100",
        },
    }


def _matches(
    prediction: dict[str, Any],
    machine_id: str | None,
    line_id: str | None,
) -> bool:
    return (
        (machine_id is None or prediction["machine_id"] == machine_id)
        and (line_id is None or prediction["line_id"] == line_id)
    )


def _current_predictions(
    machine_id: str | None = None,
    line_id: str | None = None,
) -> list[dict[str, Any]]:
    return [
        prediction
        for record in _load_sample_records()
        if _matches(prediction := _prediction(record), machine_id, line_id)
    ]


app = FastAPI(title="FactoryGuard AI API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/dashboard")
def get_dashboard() -> dict[str, Any]:
    predictions = _current_predictions()
    active_alerts = sum(p["risk_level"] in {"HIGH", "CRITICAL"} for p in predictions)
    high_risk_machines = sum(p["risk_level"] in {"HIGH", "CRITICAL"} for p in predictions)
    return {
        "plant_status": "AT RISK" if active_alerts else "NORMAL",
        "production_lines": len({p["line_id"] for p in predictions}),
        "total_machines": len(predictions),
        "active_alerts": active_alerts,
        "high_risk_machines": high_risk_machines,
        "average_risk_score": round(sum(p["risk_score"] for p in predictions) / len(predictions), 1)
        if predictions else 0,
        "units_at_risk": sum(p["business_impact"]["units_at_risk"] for p in predictions),
    }


@app.get("/api/machines")
def get_machines(
    machine_id: str | None = None,
    line_id: str | None = None,
) -> list[dict[str, Any]]:
    return _current_predictions(machine_id, line_id)


@app.get("/api/predictions")
def get_predictions(
    machine_id: str | None = None,
    line_id: str | None = None,
) -> list[dict[str, Any]]:
    return _current_predictions(machine_id, line_id)


@app.post("/api/predict")
def predict(record: ManufacturingRecord) -> dict[str, Any]:
    return _prediction(record)


@app.get("/api/alerts")
def get_alerts(
    machine_id: str | None = None,
    line_id: str | None = None,
) -> list[dict[str, Any]]:
    alerts = [
        prediction
        for prediction in _current_predictions(machine_id, line_id)
        if prediction["risk_level"] in {"HIGH", "CRITICAL"}
    ]
    return [dict(prediction) for prediction in top_risks(alerts)]


@app.get("/api/recommendations")
def get_recommendations(
    machine_id: str | None = None,
    line_id: str | None = None,
) -> list[dict[str, Any]]:
    predictions = [
        prediction
        for prediction in _current_predictions(machine_id, line_id)
        if prediction["risk_level"] != "LOW"
    ]
    return [
        {
            "machine_id": prediction["machine_id"],
            "line_id": prediction["line_id"],
            "risk_level": prediction["risk_level"],
            "recommended_actions": prediction["recommended_actions"],
        }
        for prediction in top_risks(predictions)
    ]

