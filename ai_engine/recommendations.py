"""Recommended actions keyed by risk factor."""

RECOMMENDATIONS = {
    "temperature": "Inspect cooling systems and reduce machine temperature.",
    "vibration": "Inspect the machine for alignment or bearing issues.",
    "maintenance_overdue": "Schedule immediate preventive maintenance.",
    "material_availability": "Escalate material shortages and secure alternate supply.",
    "quality_defect_rate": "Pause affected production and inspect quality controls.",
    "workforce_availability": "Rebalance staffing and arrange backup coverage.",
    "output_gap": "Review the production plan and recover the output gap.",
}


def get_recommendation(factor):
    """Return the recommended action for a factor."""
    return RECOMMENDATIONS[factor]
