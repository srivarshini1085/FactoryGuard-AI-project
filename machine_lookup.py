"""Look up a machine and display its complete risk prediction."""

import argparse
import csv
from pathlib import Path

from ai_engine.predictor import predict_disruption


DATA_FILE = Path(__file__).with_name("factory_data.csv")

DETAIL_OPTIONS = (
    "all",
    "machine",
    "risk",
    "factors",
    "actions",
    "impact",
    "explanation",
    "confidence",
)


def normalize_machine_id(machine_id):
    """Accept M-001, M-1, or 1 as a machine identifier."""
    value = machine_id.strip().upper()
    if value.isdigit():
        return f"M-{int(value):03d}"
    if value.startswith("M-") and value[2:].isdigit():
        return f"M-{int(value[2:]):03d}"
    return value


def find_machine(machine_id, data_file=DATA_FILE):
    """Return the raw data record for a machine, or None if not found."""
    normalized_id = normalize_machine_id(machine_id)

    with data_file.open("r", newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row["machine_id"].upper() == normalized_id:
                return {
                    "machine_id": row["machine_id"],
                    "line_id": row["line_id"],
                    "temperature": float(row["temperature"]),
                    "vibration": float(row["vibration"]),
                    "downtime_hours": float(row["downtime_hours"]),
                    "maintenance_overdue": row["maintenance_overdue"] == "True",
                    "material_availability": float(row["material_availability"]),
                    "quality_defect_rate": float(row["quality_defect_rate"]),
                    "workforce_availability": float(row["workforce_availability"]),
                    "production_target": float(row["production_target"]),
                    "actual_output": float(row["actual_output"]),
                }

    return None


def _print_value(label, value):
    if isinstance(value, list):
        print(f"{label}:")
        for item in value:
            print(f"  - {item}")
    elif isinstance(value, dict):
        print(f"{label}:")
        for key, item in value.items():
            print(f"  {key}: {item}")
    else:
        print(f"{label}: {value}")


def display_machine(machine_id, detail="all", data_file=DATA_FILE):
    """Print selected details and the risk prediction for a machine."""
    record = find_machine(machine_id, data_file)
    if record is None:
        print(f"No machine found for '{machine_id}'.")
        return False

    prediction = predict_disruption(record)
    detail = detail.strip().lower()

    if detail in ("all", "machine"):
        print("\n=== MACHINE DETAILS ===")
        for field, value in record.items():
            print(f"{field}: {value}")

    if detail == "all":
        print("\n=== DISRUPTION PREDICTION ===")

    if detail in ("all", "risk"):
        _print_value("risk_score", prediction["risk_score"])
        _print_value("risk_level", prediction["risk_level"])
        _print_value("disruption_type", prediction["disruption_type"])

    if detail in ("all", "factors"):
        _print_value("top_factors", prediction["top_factors"])

    if detail in ("all", "actions"):
        _print_value("recommended_actions", prediction["recommended_actions"])

    if detail in ("all", "impact"):
        _print_value("business_impact", prediction["business_impact"])

    if detail in ("all", "explanation"):
        _print_value("explanation", prediction["explanation"])

    if detail in ("all", "confidence"):
        _print_value("confidence", prediction["confidence"])

    if detail in record:
        _print_value(detail, record[detail])
    elif detail in prediction:
        _print_value(detail, prediction[detail])
    elif detail not in DETAIL_OPTIONS:
        print(
            f"Unknown detail '{detail}'. Choose all, machine, risk, factors, "
            "actions, impact, explanation, confidence, or a field name."
        )
        return False

    return True


def main():
    parser = argparse.ArgumentParser(
        description="Show all details for one factory machine."
    )
    parser.add_argument(
        "machine_id",
        nargs="?",
        help="Machine ID, such as M-001 or 1.",
    )
    parser.add_argument(
        "detail",
        nargs="?",
        help="Detail to show, such as temperature, risk, actions, or all.",
    )
    args = parser.parse_args()

    machine_id = args.machine_id
    if machine_id is None:
        machine_id = input("Enter machine ID (for example M-001 or 1): ").strip()

    if not machine_id:
        print("A machine ID is required.")
        return

    detail = args.detail
    if detail is None:
        detail = input(
            "Which detail? (all, machine, risk, factors, actions, impact, "
            "explanation, confidence, or a field name): "
        ).strip()

    if not detail:
        print("A detail is required.")
        return

    display_machine(machine_id, detail)


if __name__ == "__main__":
    main()
