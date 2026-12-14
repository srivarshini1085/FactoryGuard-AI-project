"""FastAPI backend for FactoryGuard AI (in-memory startup data, no database)."""

from __future__ import annotations

import json
import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.schemas import (
    PRIORITY_RANK,
    AlertItem,
    DashboardResponse,
    ErrorResponse,
    MachineRecord,
    PlannedVsActualItem,
    PredictionResult,
    RecommendationItem,
    normalize_priority,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DATA_PATH = PROJECT_ROOT / "data" / "sample_data.json"
HIGH_RISK_LEVELS = {"HIGH", "CRITICAL"}

logger = logging.getLogger("factoryguard.backend")
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s | %(message)s")

try:
    from ai_engine.predictor import predict  # type: ignore[import-not-found]

    USING_MOCK_PREDICTOR = False
    logger.info("Loaded ai_engine.predictor.predict")
except ImportError:
    USING_MOCK_PREDICTOR = True
    logger.warning("ai_engine.predictor not found; using schema-compliant mock predictor.")

    def predict(machine: dict[str, Any]) -> dict[str, Any]:
        """Schema-compliant fallback mock predictor when ai_engine.predictor is unavailable."""
        machine_id = str(machine.get("machine_id") or machine.get("id") or "UNKNOWN")
        machine_name = machine.get("name") or machine.get("machine_name") or machine_id
        temp = float(machine.get("temperature") or 65.0)
        vib = float(machine.get("vibration") or 2.0)
        machine_status = str(machine.get("status") or "RUNNING").upper()

        # Simple deterministic scoring for mock responses (no ML logic).
        score = 22.0
        if temp >= 90.0 or vib >= 7.0 or machine_status == "CRITICAL":
            score = 92.0
        elif temp >= 80.0 or vib >= 5.0 or machine_status == "WARNING":
            score = 74.5
        elif temp >= 72.0 or vib >= 3.5:
            score = 48.0

        if score >= 80.0:
            risk_level = "CRITICAL"
            issue = "Severe thermal and vibration anomaly detected"
            recommendations = [
                {
                    "action": f"Schedule immediate emergency inspection for {machine_id}",
                    "priority": "CRITICAL",
                    "description": "Isolate unit and inspect bearings and cooling circuit.",
                    "timeframe": "Immediate (< 1 hour)",
                },
                {
                    "action": f"Reduce load by 30% on {machine_id} until cleared",
                    "priority": "HIGH",
                    "description": "Prevent cascading mechanical wear during shutdown prep.",
                    "timeframe": "Immediate",
                },
            ]
        elif score >= 60.0:
            risk_level = "HIGH"
            issue = "Elevated operating temperature and vibration trend"
            recommendations = [
                {
                    "action": f"Perform preventive bearing lubrication and alignment check on {machine_id}",
                    "priority": "HIGH",
                    "description": "Address rising vibration before threshold breach.",
                    "timeframe": "Within 4 hours",
                },
                {
                    "action": f"Verify coolant flow rate on {machine_id}",
                    "priority": "MEDIUM",
                    "description": "Confirm thermal dissipation matches baseline spec.",
                    "timeframe": "Within 8 hours",
                },
            ]
        elif score >= 35.0:
            risk_level = "MEDIUM"
            issue = "Minor telemetry drift observed"
            recommendations = [
                {
                    "action": f"Monitor telemetry trend on {machine_id} during next shift",
                    "priority": "MEDIUM",
                    "description": "Log vibration and temperature readings at 30-min intervals.",
                    "timeframe": "Next shift",
                }
            ]
        else:
            risk_level = "LOW"
            issue = "Operating within nominal parameters"
            recommendations = [
                {
                    "action": f"Continue routine scheduled maintenance for {machine_id}",
                    "priority": "LOW",
                    "description": "No immediate intervention required.",
                    "timeframe": "Scheduled cycle",
                }
            ]

        return {
            "machine_id": machine_id,
            "machine_name": machine_name,
            "risk_score": round(score, 2),
            "risk_level": risk_level,
            "failure_probability": round(min(score / 100.0, 0.99), 3),
            "predicted_issue": issue,
            "confidence": 0.88,
            "estimated_rul_hours": max(4.0, round((100.0 - score) * 2.5, 1)),
            "recommendations": recommendations,
            "timestamp": machine.get("timestamp"),
        }


FALLBACK_SAMPLE_MACHINES: list[dict[str, Any]] = [
    {
        "machine_id": "M-101",
        "name": "CNC Milling Unit A1",
        "type": "CNC Mill",
        "line": "Line A",
        "status": "WARNING",
        "temperature": 93.4,
        "vibration": 7.6,
        "pressure": 118.0,
        "rpm": 3250,
        "power_consumption": 48.5,
        "runtime_hours": 4120.5,
        "planned_units": 500,
        "actual_units": 410,
        "timestamp": "2026-12-14T08:00:00Z",
    },
    {
        "machine_id": "M-102",
        "name": "Hydraulic Press B2",
        "type": "Hydraulic Press",
        "line": "Line B",
        "status": "WARNING",
        "temperature": 82.1,
        "vibration": 5.4,
        "pressure": 215.0,
        "rpm": 1450,
        "power_consumption": 62.0,
        "runtime_hours": 3280.0,
        "planned_units": 420,
        "actual_units": 385,
        "timestamp": "2026-12-14T08:00:00Z",
    },
    {
        "machine_id": "M-103",
        "name": "Robotic Welder C1",
        "type": "Welder",
        "line": "Line C",
        "status": "RUNNING",
        "temperature": 73.5,
        "vibration": 3.8,
        "pressure": 95.0,
        "rpm": 1900,
        "power_consumption": 34.2,
        "runtime_hours": 2150.0,
        "planned_units": 600,
        "actual_units": 590,
        "timestamp": "2026-12-14T08:00:00Z",
    },
    {
        "machine_id": "M-104",
        "name": "Packaging Conveyor D1",
        "type": "Conveyor",
        "line": "Line D",
        "status": "RUNNING",
        "temperature": 58.2,
        "vibration": 1.6,
        "pressure": 40.0,
        "rpm": 950,
        "power_consumption": 18.7,
        "runtime_hours": 1490.0,
        "planned_units": 800,
        "actual_units": 795,
        "timestamp": "2026-12-14T08:00:00Z",
    },
]


def _normalize_machine_dict(raw: dict[str, Any], index: int) -> dict[str, Any]:
    """Normalize common field aliases in machine records before Pydantic validation."""
    item = dict(raw)
    if "machine_id" not in item or item["machine_id"] is None:
        raw_id = item.get("id")
        item["machine_id"] = str(raw_id) if raw_id is not None else f"M-{index + 1:03d}"
    else:
        item["machine_id"] = str(item["machine_id"])

    if "name" not in item or not item["name"]:
        item["name"] = str(item.get("machine_name") or item["machine_id"])
    else:
        item["name"] = str(item["name"])

    if "planned_units" not in item and "planned_output" in item:
        item["planned_units"] = item["planned_output"]
    if "actual_units" not in item and "actual_output" in item:
        item["actual_units"] = item["actual_output"]
    return item


def _normalize_planned_vs_actual(raw: dict[str, Any], index: int) -> dict[str, Any]:
    """Normalize planned_vs_actual items into PlannedVsActualItem shape."""
    planned = float(raw.get("planned") if raw.get("planned") is not None else raw.get("planned_units") or 0.0)
    actual = float(raw.get("actual") if raw.get("actual") is not None else raw.get("actual_units") or 0.0)
    variance = float(raw.get("variance")) if raw.get("variance") is not None else round(actual - planned, 2)
    efficiency_pct = (
        float(raw["efficiency_pct"])
        if raw.get("efficiency_pct") is not None
        else (round((actual / planned) * 100.0, 1) if planned > 0 else 0.0)
    )
    return {
        **raw,
        "label": str(raw.get("label") or raw.get("name") or raw.get("machine_id") or f"Item {index + 1}"),
        "machine_id": raw.get("machine_id"),
        "planned": planned,
        "actual": actual,
        "variance": variance,
        "efficiency_pct": efficiency_pct,
    }


def _load_startup_data() -> tuple[list[MachineRecord], list[PlannedVsActualItem], str]:
    """Load data/sample_data.json into memory, or use fallback data if absent."""
    if not DATA_PATH.exists():
        logger.warning(
            "Data file %s not found; using built-in fallback sample records in memory.",
            DATA_PATH,
        )
        raw_machines = FALLBACK_SAMPLE_MACHINES
        raw_pva: list[dict[str, Any]] | None = None
        source = "fallback_in_memory"
    else:
        raw_text = DATA_PATH.read_text(encoding="utf-8")
        payload = json.loads(raw_text)
        raw_pva = None
        if isinstance(payload, list):
            raw_machines = payload
        elif isinstance(payload, dict):
            raw_machines = (
                payload.get("machines")
                or payload.get("records")
                or payload.get("data")
                or []
            )
            if isinstance(payload.get("planned_vs_actual"), list):
                raw_pva = payload["planned_vs_actual"]
        else:
            raise ValueError("data/sample_data.json must contain a JSON array or object.")
        source = str(DATA_PATH)

    if not isinstance(raw_machines, list):
        raise ValueError("Machines payload in data/sample_data.json must be a list.")

    machines = [
        MachineRecord.model_validate(_normalize_machine_dict(item, idx))
        for idx, item in enumerate(raw_machines)
    ]

    planned_vs_actual: list[PlannedVsActualItem] = []
    if raw_pva is not None:
        planned_vs_actual = [
            PlannedVsActualItem.model_validate(_normalize_planned_vs_actual(item, idx))
            for idx, item in enumerate(raw_pva)
        ]

    return machines, planned_vs_actual, source


def _run_all_predictions(machines: list[MachineRecord]) -> list[PredictionResult]:
    """Invoke ai_engine.predictor.predict on each machine and sort by risk_score desc."""
    results: list[PredictionResult] = []
    for machine in machines:
        machine_dict = machine.model_dump()
        try:
            raw_pred = predict(machine_dict)
        except Exception as exc:
            logger.exception("Predictor failed for machine_id=%s", machine.machine_id)
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Prediction engine failed for machine '{machine.machine_id}': {exc}",
            ) from exc

        if isinstance(raw_pred, BaseModel):
            pred_dict = raw_pred.model_dump()
        elif isinstance(raw_pred, dict):
            pred_dict = dict(raw_pred)
        else:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Predictor returned unsupported type for machine '{machine.machine_id}'.",
            )

        pred_dict.setdefault("machine_id", machine.machine_id)
        pred_dict.setdefault("machine_name", machine.name)
        if "recommendations" not in pred_dict:
            pred_dict["recommendations"] = (
                pred_dict.get("recommended_actions") or pred_dict.get("actions") or []
            )

        results.append(PredictionResult.model_validate(pred_dict))

    results.sort(key=lambda item: item.risk_score, reverse=True)
    return results


def _build_alerts(predictions: list[PredictionResult]) -> list[AlertItem]:
    """Filter HIGH and CRITICAL predictions and sort highest priority first."""
    alerts: list[AlertItem] = []
    for pred in predictions:
        level = normalize_priority(pred.risk_level, default="LOW")
        if level not in HIGH_RISK_LEVELS:
            continue
        top_action = pred.recommendations[0].action if pred.recommendations else None
        alerts.append(
            AlertItem(
                alert_id=f"ALT-{pred.machine_id}",
                machine_id=pred.machine_id,
                machine_name=pred.machine_name,
                priority=level,
                severity=level,
                risk_score=pred.risk_score,
                title=f"{level} Risk Alert: {pred.machine_name or pred.machine_id}",
                message=pred.predicted_issue or f"Risk score reached {pred.risk_score}",
                recommended_action=top_action,
                status="ACTIVE",
                timestamp=pred.timestamp,
            )
        )

    alerts.sort(
        key=lambda item: (PRIORITY_RANK.get(item.priority, 0), item.risk_score),
        reverse=True,
    )
    return alerts


def _build_recommendations(predictions: list[PredictionResult]) -> list[RecommendationItem]:
    """Flatten per-machine recommendations and sort highest priority first."""
    flattened: list[RecommendationItem] = []
    for pred in predictions:
        for idx, rec in enumerate(pred.recommendations, start=1):
            priority = normalize_priority(rec.priority, default=pred.risk_level)
            flattened.append(
                RecommendationItem(
                    recommendation_id=f"REC-{pred.machine_id}-{idx}",
                    machine_id=pred.machine_id,
                    machine_name=pred.machine_name,
                    action=rec.action,
                    priority=priority,
                    risk_score=pred.risk_score,
                    risk_level=pred.risk_level,
                    timeframe=rec.timeframe,
                    description=rec.description,
                )
            )

    flattened.sort(
        key=lambda item: (PRIORITY_RANK.get(item.priority, 0), item.risk_score),
        reverse=True,
    )
    return flattened


def _derive_planned_vs_actual(
    machines: list[MachineRecord],
    preloaded_pva: list[PlannedVsActualItem],
) -> list[PlannedVsActualItem]:
    """Return preloaded planned_vs_actual or derive entries from machine records."""
    if preloaded_pva:
        return preloaded_pva

    derived: list[PlannedVsActualItem] = []
    for machine in machines:
        planned = float(machine.planned_units if machine.planned_units is not None else 100.0)
        if machine.actual_units is not None:
            actual = float(machine.actual_units)
        else:
            status_upper = machine.status.upper()
            ratio = 0.75 if status_upper in {"WARNING", "CRITICAL", "DOWN"} else 0.96
            actual = round(planned * ratio, 1)

        variance = round(actual - planned, 2)
        efficiency = round((actual / planned) * 100.0, 1) if planned > 0 else 0.0
        derived.append(
            PlannedVsActualItem(
                label=machine.name,
                machine_id=machine.machine_id,
                planned=planned,
                actual=actual,
                variance=variance,
                efficiency_pct=efficiency,
            )
        )
    return derived


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Load sample_data.json into memory once on startup."""
    machines, planned_vs_actual, data_source = _load_startup_data()
    application.state.machines = machines
    application.state.planned_vs_actual = planned_vs_actual
    application.state.data_source = data_source
    logger.info("Loaded %d machine records from %s", len(machines), data_source)
    yield
    application.state.machines = []
    application.state.planned_vs_actual = []


app = FastAPI(
    title="FactoryGuard AI Backend",
    description="In-memory FastAPI backend for FactoryGuard AI predictive maintenance.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _error_response(
    status_code: int,
    error: str,
    detail: Any,
    path: str,
) -> JSONResponse:
    body = ErrorResponse(
        error=error,
        detail=detail,
        status_code=status_code,
        path=path,
    )
    return JSONResponse(status_code=status_code, content=body.model_dump())


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    return _error_response(
        status_code=exc.status_code,
        error="HTTPException",
        detail=exc.detail,
        path=request.url.path,
    )


@app.exception_handler(RequestValidationError)
async def request_validation_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return _error_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        error="RequestValidationError",
        detail=exc.errors(),
        path=request.url.path,
    )


@app.exception_handler(ValidationError)
async def pydantic_validation_handler(request: Request, exc: ValidationError) -> JSONResponse:
    logger.exception("Data validation error on %s", request.url.path)
    return _error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        error="DataValidationError",
        detail=exc.errors(),
        path=request.url.path,
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception on %s", request.url.path)
    return _error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        error="InternalServerError",
        detail="An unexpected server error occurred.",
        path=request.url.path,
    )


def _get_machines_from_state(request: Request) -> list[MachineRecord]:
    machines: list[MachineRecord] | None = getattr(request.app.state, "machines", None)
    if machines is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Machine data has not been initialized in memory.",
        )
    return machines


@app.get("/health", tags=["Health"])
async def health_check(request: Request) -> dict[str, Any]:
    """Return service health and startup load metadata."""
    machines = _get_machines_from_state(request)
    return {
        "status": "ok",
        "machines_loaded": len(machines),
        "using_mock_predictor": USING_MOCK_PREDICTOR,
        "data_source": getattr(request.app.state, "data_source", "unknown"),
    }


@app.get("/api/machines", response_model=list[MachineRecord], tags=["Machines"])
async def get_machines(request: Request) -> list[MachineRecord]:
    """Return all machine records loaded into memory at startup."""
    return _get_machines_from_state(request)


@app.get("/api/predictions", response_model=list[PredictionResult], tags=["Predictions"])
async def get_predictions(request: Request) -> list[PredictionResult]:
    """Run ai_engine.predictor.predict on each machine, sorted by risk_score descending."""
    machines = _get_machines_from_state(request)
    return _run_all_predictions(machines)


@app.get("/api/alerts", response_model=list[AlertItem], tags=["Alerts"])
async def get_alerts(request: Request) -> list[AlertItem]:
    """Return HIGH and CRITICAL alerts only, sorted highest priority first."""
    machines = _get_machines_from_state(request)
    predictions = _run_all_predictions(machines)
    return _build_alerts(predictions)


@app.get(
    "/api/recommendations",
    response_model=list[RecommendationItem],
    tags=["Recommendations"],
)
async def get_recommendations(request: Request) -> list[RecommendationItem]:
    """Return flattened recommended actions across all machines with priority."""
    machines = _get_machines_from_state(request)
    predictions = _run_all_predictions(machines)
    return _build_recommendations(predictions)


@app.get("/api/dashboard", response_model=DashboardResponse, tags=["Dashboard"])
async def get_dashboard(request: Request) -> DashboardResponse:
    """Return aggregated factory dashboard summary and planned_vs_actual breakdown."""
    machines = _get_machines_from_state(request)
    predictions = _run_all_predictions(machines)
    alerts = _build_alerts(predictions)

    high_risk_machine_ids = {
        pred.machine_id
        for pred in predictions
        if normalize_priority(pred.risk_level, default="LOW") in HIGH_RISK_LEVELS
    }

    if not machines:
        production_status = "OFFLINE"
    elif any(alert.priority == "CRITICAL" for alert in alerts):
        production_status = "CRITICAL"
    elif alerts:
        production_status = "WARNING"
    else:
        production_status = "NORMAL"

    preloaded_pva: list[PlannedVsActualItem] = getattr(
        request.app.state, "planned_vs_actual", []
    )
    planned_vs_actual = _derive_planned_vs_actual(machines, preloaded_pva)

    return DashboardResponse(
        total_machines=len(machines),
        active_alerts=len(alerts),
        high_risk_machines=len(high_risk_machine_ids),
        production_status=production_status,
        planned_vs_actual=planned_vs_actual,
    )
