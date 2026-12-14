<<<<<<< HEAD
# FactoryGuard AI
<<<<<<< HEAD

Rule-based factory disruption-risk engine with synthetic data.

## Run all predictions

```powershell
py run_predictions.py
```

This reads `factory_data.csv` and writes `prediction_results.csv`.

## Look up one machine

Pass a machine ID and a detail:

```powershell
py machine_lookup.py M-001 temperature
py machine_lookup.py M-001 risk
py machine_lookup.py M-001 actions
```

Use `all` to display every detail:

```powershell
py machine_lookup.py M-001 all
```

You can use the numeric part of the machine ID:

```powershell
py machine_lookup.py 1 risk
```

Run without arguments for interactive prompts:

```powershell
py machine_lookup.py
```

Available detail choices include `all`, `machine`, `risk`, `factors`,
`actions`, `impact`, `explanation`, `confidence`, or a field name such as
`temperature`, `vibration`, `downtime_hours`, or `risk_score`.
=======
=======
﻿# FactoryGuard AI Project
>>>>>>> origin/backnd
>>>>>>> origin/main
