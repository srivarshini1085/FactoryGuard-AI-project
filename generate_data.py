
import csv
import random

random.seed(42)

rows = []

for i in range(1, 501):
    production_target = random.randint(500, 1000)

    temperature = round(random.uniform(55, 105), 2)
    vibration = round(random.uniform(1, 6), 2)
    downtime_hours = round(random.uniform(0, 12), 2)
    maintenance_overdue = random.choice([True, False])
    material_availability = random.randint(40, 100)
    quality_defect_rate = round(random.uniform(0, 10), 2)
    workforce_availability = random.randint(50, 100)

    actual_output = random.randint(
        int(production_target * 0.5),
        production_target
    )

    rows.append({
        "machine_id": f"M-{i:03}",
        "line_id": f"L-{random.randint(1, 10):02}",
        "temperature": temperature,
        "vibration": vibration,
        "downtime_hours": downtime_hours,
        "maintenance_overdue": maintenance_overdue,
        "material_availability": material_availability,
        "quality_defect_rate": quality_defect_rate,
        "workforce_availability": workforce_availability,
        "production_target": production_target,
        "actual_output": actual_output
    })

with open("factory_data.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print("500 factory records generated successfully!")
