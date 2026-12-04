"""Exact optimum for the Section 9.5 capacitated lot sizing problem.

A plain dynamic program - no Gurobi license required.  It gives the right answer
on its own, and it doubles as a check on the MIP in gurobi_capacitated.py: both
must report the same objective value.

State  = units carried in inventory at the end of a week
Action = units produced that week, between 0 and that week's capacity

Every demand and capacity here is a whole number, so searching every reachable
inventory level finds the exact optimal integer solution.

Run:
    py capacitated_dp.py
"""

DEMAND = [500, 300, 210, 660, 450, 300]
CAPACITY = [900, 900, 900, 600, 300, 300]
SETUP = 300
HOLDING = 0.45


def solve(demand, capacity, setup, holding):
    """Return (total, production, ending_inventory, setup_cost, holding_cost)."""
    weeks = len(demand)

    # remaining[t] = total demand from week t to the end
    remaining = [0] * (weeks + 1)
    for t in range(weeks - 1, -1, -1):
        remaining[t] = remaining[t + 1] + demand[t]

    # layers[t][inv] = (cheapest cost to reach the end of week t-1 holding inv,
    #                   inventory carried in, units produced in week t-1)
    layers = [{0: (0.0, None, None)}]

    for t in range(weeks):
        nxt = {}
        for inv, (cost, _prev_inv, _produced) in layers[t].items():
            low = max(0, demand[t] - inv)           # this week's demand must be met
            high = min(capacity[t], remaining[t])   # no point producing past the end
            for produced in range(low, high + 1):
                end_inv = inv + produced - demand[t]
                if end_inv > remaining[t + 1]:
                    continue                        # would be junk inventory
                total = cost + (setup if produced > 0 else 0.0) + holding * end_inv
                if end_inv not in nxt or total < nxt[end_inv][0]:
                    nxt[end_inv] = (total, inv, produced)
        layers.append(nxt)

    # finish with nothing left in inventory
    total = layers[weeks][0][0]

    production = [0] * weeks
    ending = [0] * weeks
    inv = 0
    for t in range(weeks - 1, -1, -1):
        _cost, prev_inv, produced = layers[t + 1][inv]
        production[t] = produced
        ending[t] = inv
        inv = prev_inv

    setup_cost = sum(setup for q in production if q > 0)
    holding_cost = sum(holding * q for q in ending)

    return total, production, ending, setup_cost, holding_cost


def main():
    total, production, ending, setup_cost, holding_cost = solve(
        DEMAND, CAPACITY, SETUP, HOLDING
    )
    print("Capacitated optimum (exact, dynamic programming)")
    print("------------------------------------------------")
    for t in range(len(DEMAND)):
        print(
            "  week %d: produce %4d  (capacity %3d)  end inventory %4d"
            % (t + 1, production[t], CAPACITY[t], ending[t])
        )
    print("  setup cost   : %8.2f" % setup_cost)
    print("  holding cost : %8.2f" % holding_cost)
    print("  total cost   : %8.2f" % total)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
