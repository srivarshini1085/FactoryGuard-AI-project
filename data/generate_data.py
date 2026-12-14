import csv
import json
import random
from pathlib import Path


random.seed(42)

FIELDS = [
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

SCENARIOS = (
    ["normal"] * 14
    + ["warning"] * 9
    + ["critical"] * 7
)


def generate_record(machine_id, line_id, scenario):
    if scenario == "normal":
        temperature = round(random.uniform(60, 78), 1)
        vibration = round(random.uniform(1.5, 3.0), 2)
        downtime_hours = round(random.uniform(0, 1), 2)
        maintenance_overdue = False
        material_availability = random.randint(80, 100)
        quality_defect_rate = round(random.uniform(0, 3), 1)
        workforce_availability = random.randint(85, 100)
        output_rate = random.uniform(0.92, 1.00)
    elif scenario == "warning":
        temperature = round(random.uniform(80, 90), 1)
        vibration = round(random.uniform(3.2, 4.2), 2)
        downtime_hours = round(random.uniform(1, 3), 2)
        maintenance_overdue = random.choice([True, False])
        material_availability = random.randint(60, 78)
        quality_defect_rate = round(random.uniform(4, 6), 1)
        workforce_availability = random.randint(72, 84)
        output_rate = random.uniform(0.75, 0.90)
    else:
        temperature = round(random.uniform(90, 102), 1)
        vibration = round(random.uniform(4.3, 6.0), 2)
        downtime_hours = round(random.uniform(3, 7), 2)
        maintenance_overdue = True
        material_availability = random.randint(40, 60)
        quality_defect_rate = round(random.uniform(6, 12), 1)
        workforce_availability = random.randint(55, 72)
        output_rate = random.uniform(0.50, 0.72)

    production_target = random.randint(400, 600)
    actual_output = round(production_target * output_rate)

    return {
        "machine_id": machine_id,
        "line_id": line_id,
        "temperature": temperature,
        "vibration": vibration,
        "downtime_hours": downtime_hours,
        "maintenance_overdue": maintenance_overdue,
        "material_availability": material_availability,
        "quality_defect_rate": quality_defect_rate,
        "workforce_availability": workforce_availability,
        "production_target": production_target,
        "actual_output": actual_output,
    }


def main():
    random.shuffle(SCENARIOS)
    machines = [f"M-{number}" for number in range(101, 111)]
    lines = ["L-01", "L-02", "L-03"]
    line_by_machine = {
        machine_id: lines[index % len(lines)]
        for index, machine_id in enumerate(machines)
    }
    records = [
        generate_record(
            machines[index % len(machines)],
            line_by_machine[machines[index % len(machines)]],
            scenario,
        )
        for index, scenario in enumerate(SCENARIOS)
    ]

    output_dir = Path(__file__).resolve().parent
    json_path = output_dir / "sample_data.json"
    csv_path = output_dir / "sample_data.csv"

    with json_path.open("w", encoding="utf-8") as json_file:
        json.dump(records, json_file, indent=2)
        json_file.write("\n")

    with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)

    print(f"Generated {len(records)} synthetic manufacturing records.")


if __name__ == "__main__":
    main()
