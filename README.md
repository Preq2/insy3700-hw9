# INSY 3700 — Homework 9 (Vince Visser)

Chapter 9 lot sizing: the Silver-Meal programming assignment from the homework
sheet, plus a capacitated version of the Section 9.4/9.5 problem for
cross-checking the write-up numbers.

## What's in here

| File | Purpose |
| --- | --- |
| `hw9silverMeal.py` | **The submission file.** `silverMeal(demands, setup_cost, holding_cost=1)`, no imports, name in the first line. |
| `test_silverMeal.py` | Sanity checks: textbook case, edge cases, 200 random instances cross-checked against an exact Wagner-Whitin optimum. |
| `gurobi_capacitated.py` | Section 9.5 capacitated lot-sizing MIP (needs a Gurobi license). |
| `capacitated_dp.py` | The same optimum computed exactly by dynamic programming — no license needed, and it validates the MIP. |

## The function

```python
from hw9silverMeal import silverMeal

summary, detail = silverMeal([500, 300, 210, 660, 450, 300], 300, 0.45)
summary   # [1426.5, 900.0, 3, 526.5]
detail[0] # [1, 0, 0, 1, 0, 1]        periods 1, 4, 6 produce
detail[1] # [1010, 0, 0, 1110, 0, 300]
detail[2] # [324.0, 0, 0, 202.5, 0, 0]
```

`summary` is `[total cost, total setup cost, number of production periods, total holding cost]`.
`detail` is the three per-period lists required by the assignment.

The test cases at the bottom of `hw9silverMeal.py` are commented out, as the
instructions require.

## Running things

```
py test_silverMeal.py
py capacitated_dp.py
```

## Gurobi license (not stored in this repo)

The WLS access id, WLS secret and license id are **credentials** — they must not
be committed to GitHub. Keep them out of the repo and set them per machine:

PowerShell:

```powershell
setx WLSAccessID  "your-access-id"
setx WLSSecret    "your-secret"
setx LicenseID    "2778648"
```

Or copy `.env.example` to `.env` (gitignored) and fill it in; the script reads it.

`gurobi_capacitated.py` also runs fine from an already-licensed environment with
no WLS variables set.

## Section 9.5 numbers from the code

Demand `500 300 210 660 450 300`, capacity `900 900 900 600 300 300`, setup $300,
holding $0.45/unit/week:

| Policy | Total cost |
| --- | --- |
| Lot-for-lot | 1,800.00 |
| Silver-Meal (uncapacitated) | 1,426.50 |
| **Capacitated optimum** | **1,767.00** |

Capacitated optimal plan: 800 / 0 / 720 / 600 / 0 / 300
(setup $1,200 + holding $567).

That is a **23.9 % increase** over the Silver-Meal solution — the number the
9.5 write-up asks for. Check the other three heuristics the same way against
their own uncapacitated totals.
