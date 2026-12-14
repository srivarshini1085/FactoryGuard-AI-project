
import csv
from ai_engine.predictor import predict_disruption

results = []

print("Starting FactoryGuard AI predictions...")

with open("factory_data.csv", "r") as file:
    reader = csv.DictReader(file)

    for row in reader:
        data = {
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
            "actual_output": float(row["actual_output"])
        }

        results.append(predict_disruption(data))

with open("prediction_results.csv", "w", newline="") as file:
    fields = results[0].keys()
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()

    for result in results:
        result["top_factors"] = ", ".join(result["top_factors"])
        result["recommended_actions"] = " | ".join(result["recommended_actions"])
        writer.writerow(result)

print("Predictions completed!")
print("Total records analysed:", len(results))

for level in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
    count = sum(1 for r in results if r["risk_level"] == level)
    print(level, ":", count)

print("Saved as prediction_results.csv")
