"""Pydantic schemas for FactoryGuard AI FastAPI backend."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

RiskLevel = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]

PRIORITY_RANK: dict[str, int] = {
    "CRITICAL": 4,
    "HIGH": 3,
    "MEDIUM": 2,
    "LOW": 1,
}


def normalize_priority(value: str | None, default: str = "MEDIUM") -> str:
    """Normalize risk/priority labels to uppercase strings."""
    if not value:
        return default
    upper = str(value).strip().upper()
    return upper if upper in PRIORITY_RANK else default


class MachineRecord(BaseModel):
    """Schema for an individual factory machine record loaded from sample_data.json."""

    model_config = ConfigDict(extra="allow")

    machine_id: str = Field(..., min_length=1, description="Unique machine identifier")
    name: str = Field(..., min_length=1, description="Human-readable machine name")
    type: str | None = Field(default=None, description="Machine category or type")
    line: str | None = Field(default=None, description="Production line identifier")
    status: str = Field(default="RUNNING", description="Current operational status")
    temperature: float | None = Field(default=None, description="Operating temperature")
    vibration: float | None = Field(default=None, description="Vibration reading")
    pressure: float | None = Field(default=None, description="Pressure reading")
    rpm: float | None = Field(default=None, description="Rotational speed (RPM)")
    power_consumption: float | None = Field(default=None, description="Power draw (kW)")
    runtime_hours: float | None = Field(default=None, ge=0, description="Total runtime hours")
    planned_units: float | None = Field(default=None, ge=0, description="Planned output units")
    actual_units: float | None = Field(default=None, ge=0, description="Actual output units")
    timestamp: str | None = Field(default=None, description="Last telemetry timestamp")


class RecommendedAction(BaseModel):
    """Schema for a maintenance or operational action inside a prediction."""

    model_config = ConfigDict(extra="allow")

    action: str = Field(..., min_length=1)
    priority: str = Field(default="MEDIUM")
    description: str | None = None
    timeframe: str | None = None

    @field_validator("priority", mode="before")
    @classmethod
    def _normalize_priority(cls, v: Any) -> str:
        return normalize_priority(v, default="MEDIUM")


class PredictionResult(BaseModel):
    """Validated output schema returned for each machine prediction."""

    model_config = ConfigDict(extra="allow")

    machine_id: str = Field(..., min_length=1)
    machine_name: str | None = None
    risk_score: float = Field(..., ge=0.0)
    risk_level: str
    failure_probability: float | None = Field(default=None, ge=0.0, le=1.0)
    predicted_issue: str | None = None
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    estimated_rul_hours: float | None = Field(default=None, ge=0.0)
    recommendations: list[RecommendedAction] = Field(default_factory=list)
    timestamp: str | None = None

    @field_validator("risk_level", mode="before")
    @classmethod
    def _normalize_risk_level(cls, v: Any) -> str:
        return normalize_priority(v, default="LOW")

    @field_validator("recommendations", mode="before")
    @classmethod
    def _coerce_recommendations(cls, v: Any) -> list[Any]:
        if v is None:
            return []
        coerced: list[Any] = []
        for item in v:
            if isinstance(item, str):
                coerced.append({"action": item, "priority": "MEDIUM"})
            elif isinstance(item, dict):
                if "action" not in item and "title" in item:
                    item = {**item, "action": item["title"]}
                coerced.append(item)
            else:
                coerced.append(item)
        return coerced


class AlertItem(BaseModel):
    """Schema for HIGH and CRITICAL machine alerts."""

    alert_id: str
    machine_id: str
    machine_name: str | None = None
    priority: str
    severity: str
    risk_score: float
    title: str
    message: str
    recommended_action: str | None = None
    status: str = "ACTIVE"
    timestamp: str | None = None


class RecommendationItem(BaseModel):
    """Flattened recommendation entry with priority and machine context."""

    recommendation_id: str
    machine_id: str
    machine_name: str | None = None
    action: str
    priority: str
    risk_score: float
    risk_level: str
    timeframe: str | None = None
    description: str | None = None


class PlannedVsActualItem(BaseModel):
    """Production comparison item for dashboard reporting."""

    model_config = ConfigDict(extra="allow")

    label: str
    machine_id: str | None = None
    planned: float = Field(..., ge=0.0)
    actual: float = Field(..., ge=0.0)
    variance: float = 0.0
    efficiency_pct: float = Field(default=0.0, ge=0.0)


class DashboardResponse(BaseModel):
    """Aggregated factory overview returned by GET /api/dashboard."""

    total_machines: int = Field(..., ge=0)
    active_alerts: int = Field(..., ge=0)
    high_risk_machines: int = Field(..., ge=0)
    production_status: str
    planned_vs_actual: list[PlannedVsActualItem]


class ErrorResponse(BaseModel):
    """Structured error response returned across all exception handlers."""

    error: str
    detail: Any = None
    status_code: int
    path: str | None = None
