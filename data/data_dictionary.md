# FactoryGuard AI Synthetic Data Dictionary

All records are synthetic demo data. Percentage-like fields are represented on a 0-100 scale.

| Name | Type | Unit | Meaning | Valid range | Synthetic status |
|---|---|---|---|---|---|
| `machine_id` | string | — | Unique machine identifier | `M-101` through `M-110` | Synthetic |
| `line_id` | string | — | Production line identifier | `L-01` through `L-03` | Synthetic |
| `temperature` | float | °C | Machine operating temperature | 60-102 | Synthetic |
| `vibration` | float | vibration units | Machine vibration level | 1.50-6.00 | Synthetic |
| `downtime_hours` | float | hours | Machine downtime in the observation period | 0-7 | Synthetic |
| `maintenance_overdue` | boolean | — | Whether scheduled maintenance is overdue | `true` or `false` | Synthetic |
| `material_availability` | integer | % | Availability of required production materials | 40-100 | Synthetic |
| `quality_defect_rate` | float | % | Rate of quality defects | 0-12 | Synthetic |
| `workforce_availability` | integer | % | Availability of assigned workforce | 55-100 | Synthetic |
| `production_target` | integer | units | Planned production quantity | 400-600 | Synthetic |
| `actual_output` | integer | units | Actual production quantity | 200-600 | Synthetic |

All records are synthetic. Some machine fields are similar to those in public predictive maintenance datasets; real plant data would need field mapping and validation.
