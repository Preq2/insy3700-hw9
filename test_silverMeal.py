"""Validation tests for hw9silverMeal.silverMeal - run with: py test_silverMeal.py

Not part of the Gradescope submission, just a sanity check.  The last test
compares the heuristic against a brute-force Wagner-Whitin optimum on small
random instances: Silver-Meal should be at or slightly above the optimum, never
below it.
"""

import random

from hw9silverMeal import silverMeal


def check(demands, setup, holding, expected_summary=None, expected_qty=None):
    summary, detail = silverMeal(demands, setup, holding)
    assert len(summary) == 4, "summary must have 4 entries"
    assert len(detail) == 3, "detail must have 3 lists"
    for lst in detail:
        assert len(lst) == len(demands), "each detail list must match demands length"

    # quantities and holding costs must reconcile with the summary
    assert abs(sum(detail[1]) - sum(demands)) < 1e-9, "production must equal demand"
    assert abs(sum(detail[2]) - summary[3]) < 1e-9, "holding costs must add up"
    assert abs(summary[1] - summary[2] * setup) < 1e-9, "setup cost must add up"
    assert abs(summary[0] - (summary[1] + summary[3])) < 1e-9, "total must add up"
    assert sum(detail[0]) == summary[2], "flag count must match production periods"

    # no run may be split: quantities only where the flag is set
    for flag, qty, hold in zip(*detail):
        if flag == 0:
            assert qty == 0 and hold == 0, "no quantity without a production run"
        else:
            assert qty > 0, "a production run must produce something"

    if expected_summary is not None:
        assert summary == expected_summary, "%r != %r" % (summary, expected_summary)
    if expected_qty is not None:
        assert detail[1] == expected_qty, "%r != %r" % (detail[1], expected_qty)
    return summary, detail


def wagner_whitin(demands, setup, holding):
    """Exact uncapacitated optimum - used only as a benchmark here."""
    n = len(demands)
    best = [0.0] * (n + 1)
    for t in range(1, n + 1):
        # a week with no requirement needs no setup at all
        if demands[t - 1] == 0:
            best[t] = best[t - 1]
            continue
        cheapest = float("inf")
        for i in range(1, t + 1):
            holding_cost = sum(holding * (m - i) * demands[m - 1] for m in range(i + 1, t + 1))
            cost = best[i - 1] + setup + holding_cost
            if cost < cheapest:
                cheapest = cost
        best[t] = cheapest
    return best[n]


def main():
    # textbook Section 9.4 case
    summary, detail = check(
        [500, 300, 210, 660, 450, 300],
        300,
        0.45,
        expected_summary=[1426.5, 900, 3, 526.5],
        expected_qty=[1010, 0, 0, 1110, 0, 300],
    )
    print("textbook case  :", summary)
    print("  flags        :", detail[0])
    print("  quantities   :", detail[1])
    print("  holding      :", detail[2])

    # default holding cost of 1
    print("default h=1    :", silverMeal([10, 20, 30], 100)[0])

    # edge cases
    print("empty demand   :", silverMeal([], 300)[0])
    print("all zeros      :", silverMeal([0, 0, 0], 100)[0])
    print("single period  :", silverMeal([42], 300, 0.45)[0])

    # randomized cross-check against the exact optimum
    random.seed(7)
    worst_gap = 0.0
    for _ in range(200):
        n = random.randint(1, 8)
        demands = [random.randint(0, 120) for _ in range(n)]
        setup = random.choice([50, 100, 300, 500])
        holding = random.choice([0.25, 0.45, 1, 2])
        summary, _detail = check(demands, setup, holding)
        optimum = wagner_whitin(demands, setup, holding)
        gap = summary[0] - optimum
        assert gap > -1e-6, "Silver-Meal beat the optimum - impossible"
        worst_gap = max(worst_gap, gap)

    print("random check   : 200 instances, worst gap vs optimum %.2f" % worst_gap)
    print("all tests passed")


if __name__ == "__main__":
    main()
