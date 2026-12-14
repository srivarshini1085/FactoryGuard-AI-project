
from collections.abc import Mapping
from math import isfinite

from ai_engine.recommendations import get_recommendation


REQUIRED_FIELDS = [
    "machine_id",
    "line_id",
    "temperature",
    "vibration",
    "downtime_hours",
    "maintenance_overdue",
    "material_availability",
    "quality_defect_rate",
    "workforce_availability",
    "production_target",
    "actual_output",
]


FACTOR_CATEGORIES = {
    "temperature": "equipment_failure",
    "vibration": "equipment_failure",
    "maintenance_overdue": "maintenance",
    "material_availability": "material_shortage",
    "quality_defect_rate": "quality",
    "workforce_availability": "workforce",
    "output_gap": "production_shortfall",
}


def validate_data(data):
    if not isinstance(data, Mapping):
        raise ValueError("Input must be a dictionary.")

    missing = [field for field in REQUIRED_FIELDS if field not in data]

    if missing:
        raise ValueError(f"Missing fields: {missing}")

    numeric_fields = [
        "temperature",
        "vibration",
        "downtime_hours",
        "material_availability",
        "quality_defect_rate",
        "workforce_availability",
        "production_target",
        "actual_output",
    ]

    for field in numeric_fields:
        value = data[field]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{field} must be numeric.")

        if not isfinite(value):
            raise ValueError(f"{field} must be finite.")

    if not isinstance(data["maintenance_overdue"], bool):
        raise ValueError("maintenance_overdue must be True or False.")

    if data["production_target"] <= 0:
        raise ValueError("production_target must be greater than zero.")

    if data["temperature"] < 0 or data["vibration"] < 0:
        raise ValueError("Temperature and vibration cannot be negative.")

    if data["downtime_hours"] < 0:
        raise ValueError("downtime_hours cannot be negative.")

    for field in [
        "material_availability",
        "quality_defect_rate",
        "workforce_availability",
    ]:
        if not 0 <= data[field] <= 100:
            raise ValueError(f"{field} must be between 0 and 100.")


def predict_disruption(data):
    validate_data(data)

    contributions = {}

    if data["temperature"] > 85:
        contributions["temperature"] = 25

    if data["vibration"] > 4:
        contributions["vibration"] = 15

    if data["maintenance_overdue"]:
        contributions["maintenance_overdue"] = 20

    if data["material_availability"] < 70:
        contributions["material_availability"] = 15

    if data["quality_defect_rate"] > 5:
        contributions["quality_defect_rate"] = 15

    if data["workforce_availability"] < 80:
        contributions["workforce_availability"] = 10

    output_gap = max(
        0,
        1 - data["actual_output"] / data["production_target"]
    ) * 20

    if output_gap > 0:
        contributions["output_gap"] = output_gap

    risk_score = min(100, sum(contributions.values()))
    risk_score = round(risk_score, 2)

    if risk_score >= 80:
        risk_level = "CRITICAL"
    elif risk_score >= 60:
        risk_level = "HIGH"
    elif risk_score >= 40:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    top_factors = sorted(
        contributions,
        key=contributions.get,
        reverse=True
    )

    if top_factors:
        biggest_factor = top_factors[0]
        disruption_type = FACTOR_CATEGORIES[biggest_factor]
    else:
        disruption_type = "none"

    recommended_actions = [
        get_recommendation(factor)
        for factor in top_factors
    ]

    units_at_risk = max(
        0,
        data["production_target"] - data["actual_output"]
    )

    business_impact = {
        "units_at_risk": units_at_risk,
        "production_target": data["production_target"],
        "actual_output": data["actual_output"],
    }

    explanation = (
        f"Machine {data['machine_id']} has a risk score of "
        f"{risk_score}/100. "
    )

    if top_factors:
        explanation += (
            "The main contributing factors are: "
            + ", ".join(top_factors)
            + "."
        )
    else:
        explanation += "No risk conditions were detected."

    return {
        "machine_id": data["machine_id"],
        "line_id": data["line_id"],
        "risk_score": risk_score,
        "risk_level": risk_level,
        "disruption_type": disruption_type,
        "top_factors": top_factors,
        "recommended_actions": recommended_actions,
        "business_impact": business_impact,
        "explanation": explanation,
        "confidence": "Rule-based (synthetic data)",
    }


# Alternative function names for compatibility
predict_risk = predict_disruption
predict_machine_risk = predict_disruption

predict = predict_disruption
