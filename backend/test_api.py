import unittest

from fastapi.testclient import TestClient

from backend.main import app
from risk_engine.prioritizer import top_risks


class PrioritizerTests(unittest.TestCase):
    def test_orders_by_risk_weighted_business_impact_and_keeps_ties_stable(self):
        low_total = {"machine_id": "A", "risk_score": 90, "business_impact": {"units_at_risk": 2}}
        high_impact = {"machine_id": "B", "risk_score": 60, "business_impact": {"units_at_risk": 10}}
        tie = {"machine_id": "C", "risk_score": 60, "business_impact": {"units_at_risk": 10}}

        self.assertEqual(
            [item["machine_id"] for item in top_risks([low_total, high_impact, tie])],
            ["B", "C", "A"],
        )


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_all_required_endpoints(self):
        dashboard = self.client.get("/api/dashboard")
        self.assertEqual(dashboard.status_code, 200)
        self.assertGreater(dashboard.json()["total_machines"], 0)

        for path in ("/api/machines", "/api/predictions", "/api/alerts", "/api/recommendations"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            self.assertIsInstance(response.json(), list)

        alerts = self.client.get("/api/alerts").json()
        expected = top_risks(alerts)
        self.assertEqual(alerts, expected)

    def test_post_predict_and_filter(self):
        payload = self.client.get("/api/machines").json()[0]
        payload.pop("risk_score")
        for field in ("risk_level", "disruption_type", "top_factors", "recommended_actions", "explanation", "business_impact"):
            payload.pop(field)

        response = self.client.post("/api/predict", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn(response.json()["risk_level"], {"LOW", "MEDIUM", "HIGH", "CRITICAL"})

        filtered = self.client.get("/api/machines", params={"machine_id": "M-101"})
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual([item["machine_id"] for item in filtered.json()], ["M-101"])

    def test_rejects_out_of_range_input(self):
        response = self.client.post(
            "/api/predict",
            json={
                "machine_id": "M-X",
                "line_id": "L-X",
                "temperature": 20,
                "vibration": 1,
                "downtime_hours": 0,
                "maintenance_overdue": False,
                "material_availability": 1.5,
                "quality_defect_rate": 0,
                "workforce_availability": 1,
                "production_target": 100,
                "actual_output": 90,
            },
        )
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()

