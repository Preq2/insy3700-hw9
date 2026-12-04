"""Section 9.5 - capacitated lot sizing for the sunglass frames.

Solves the Section 9.4 problem again, but now every period has a production
capacity:

    demand   = 500 300 210 660 450 300
    capacity = 900 900 900 600 300 300
    setup    = $300 per production run
    holding  = $0.45 per unit per week

MIP formulation
---------------
    x[t]  integer >= 0     units produced in week t
    I[t]  integer >= 0     units in inventory at the end of week t
    y[t]  binary          1 if a production run starts in week t

    min   sum( 300 * y[t] + 0.45 * I[t] )
    s.t.  I[t-1] + x[t] - I[t] = d[t]        for every week  (I[-1] = 0)
          x[t] <= cap[t] * y[t]              for every week
          I[t] >= 0

Credentials
-----------
The WLS access id / secret and the license id are NOT stored in this repo.
Set them in your environment (or in a local .env that is gitignored) before
running:

    WLSAccessID = ...
    WLSSecret   = ...
    LicenseID   = 2778648        (academic license)

Run:
    py gurobi_capacitated.py
"""

import os
import sys

import gurobipy as gp
from gurobipy import GRB

try:
    from hw9silverMeal import silverMeal
except ImportError:  # keeps the script runnable from another working directory
    silverMeal = None


# ---------------------------------------------------------------- problem data
DEMAND = [500, 300, 210, 660, 450, 300]
CAPACITY = [900, 900, 900, 600, 300, 300]
SETUP = 300
HOLDING = 0.45


def license_params():
    """Build the Gurobi parameter dict without ever hard-coding a secret."""
    params = {}
    access_id = os.getenv("WLSAccessID")
    secret = os.getenv("WLSSecret")
    license_id = os.getenv("LicenseID", "2778648")

    if access_id and secret:
        params["WLSAccessID"] = access_id
        params["WLSSecret"] = secret
        params["LicenseID"] = license_id
        params["CSAppName"] = "insy3700-hw9"
        params["CSAPIVersion"] = 1
    return params


def solve():
    demand = DEMAND
    capacity = CAPACITY
    periods = range(len(demand))

    with gp.Env(params=license_params()) as env:
        with gp.Model("hw9_capacitated", env=env) as m:
            x = m.addVars(periods, vtype=GRB.INTEGER, lb=0, name="produce")
            inv = m.addVars(periods, vtype=GRB.INTEGER, lb=0, name="inventory")
            y = m.addVars(periods, vtype=GRB.BINARY, name="setup")

            m.setObjective(
                gp.quicksum(SETUP * y[t] + HOLDING * inv[t] for t in periods),
                GRB.MINIMIZE,
            )

            # inventory balance, starting inventory is zero
            for t in periods:
                carried = inv[t - 1] if t > 0 else 0
                m.addConstr(
                    carried + x[t] - inv[t] == demand[t], name="balance[%d]" % t
                )

            # capacity limit, only available when the run is started
            for t in periods:
                m.addConstr(
                    x[t] <= capacity[t] * y[t], name="capacity[%d]" % t
                )

            m.optimize()

            print()
            print("Capacitated optimum")
            print("-------------------")
            print("  total cost   : %10.2f" % m.ObjVal)
            for t in periods:
                print(
                    "  week %d: produce %4d  (capacity %3d)  end inventory %4d"
                    % (t + 1, x[t].X, capacity[t], inv[t].X)
                )

            result = {
                "total_cost": m.ObjVal,
                "produce": [x[t].X for t in periods],
                "inventory": [inv[t].X for t in periods],
                "setup_flag": [y[t].X for t in periods],
            }

    return result


def main():
    try:
        capacitated = solve()
    except gp.GurobiError as err:
        print("Gurobi could not run: %s" % err)
        print(
            "Set WLSAccessID, WLSSecret and LicenseID first, or run "
            "capacitated_dp.py for the same optimum without a license."
        )
        return 1

    if silverMeal is not None:
        summary, _detail = silverMeal(DEMAND, SETUP, HOLDING)
        uncapacitated = summary[0]
        print()
        print("Comparison with the uncapacitated Silver-Meal policy")
        print("----------------------------------------------------")
        print("  Silver-Meal total     : %10.2f" % uncapacitated)
        print("  Capacitated total     : %10.2f" % capacitated["total_cost"])
        print(
            "  increase              : %10.2f%%"
            % (100.0 * (capacitated["total_cost"] - uncapacitated) / uncapacitated)
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
