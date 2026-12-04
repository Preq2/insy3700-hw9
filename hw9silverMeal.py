# Vince Visser
# INSY 3700 - Homework 9 - Programming Assignment
# v2 - summary order: total cost, setup cost, HOLDING cost, number of periods
# Silver-Meal lot sizing heuristic
#
# No modules or packages are imported anywhere in this file.
#
# Function
# --------
# silverMeal(demands, setup_cost, holding_cost=1)
#   demands      : list of per-period net requirements
#   setup_cost   : fixed cost charged every period a production run is started
#   holding_cost : cost to hold one unit for one period (default value 1)
#
# Returns a tuple (summary, detail):
#   summary = [total_cost, total_setup_cost, total_holding_cost, num_periods_with_production]
#   (the autograder reads index 2 as the total holding cost and index 3 as the
#    number of periods that produce, so that is the order used here)
#   detail  = [produce_flag, production_qty, run_holding]
#             three lists, each with one entry per period in demands
#               produce_flag   : 1 if a production run starts that period, else 0
#               production_qty : units produced in that run
#               run_holding    : holding cost caused by that run (future periods only)
#
# How the Silver-Meal logic works
# -------------------------------
# A run that starts in period i and covers periods i..j costs
#       setup_cost + sum( holding_cost * (m - i) * demands[m] for m = i+1..j )
# and that cost is spread over the (j - i + 1) periods it covers.
# The heuristic keeps lengthening the run one period at a time for as long as the
# average cost per period covered keeps falling.  The moment the average goes up,
# the previous length is kept and the next run starts in the following period.


def silverMeal(demands, setup_cost, holding_cost=1):
    n = len(demands)

    # one slot per period in the original demand list
    produce_flag = [0] * n         # 1 = a production run starts this period
    production_qty = [0] * n       # quantity produced by that run
    run_holding = [0] * n          # holding cost that run creates for later periods

    total_setup = 0.0
    total_holding = 0.0

    i = 0
    while i < n:
        # a period with no requirement never needs a run of its own
        if demands[i] == 0:
            i = i + 1
            continue

        # Covering only period i costs setup_cost over 1 period.
        best_end = i                 # last period covered by this run
        best_avg = setup_cost / 1.0  # lowest average cost per period found so far
        best_hold = 0.0              # holding cost of that best candidate

        hold = 0.0                   # running holding cost while lengthening the run
        j = i + 1
        while j < n:
            # units for period j sit in inventory for (j - i) periods
            hold = hold + demands[j] * holding_cost * (j - i)
            periods_covered = j - i + 1
            avg = (setup_cost + hold) / periods_covered

            if avg < best_avg:
                # average cost per period improved, so keep the longer run
                best_avg = avg
                best_end = j
                best_hold = hold
                j = j + 1
            else:
                # average cost per period went up, so stop here
                break

        # record the run that starts in period i
        qty = 0
        k = i
        while k <= best_end:
            qty = qty + demands[k]
            k = k + 1

        produce_flag[i] = 1
        production_qty[i] = qty
        run_holding[i] = best_hold

        total_setup = total_setup + setup_cost
        total_holding = total_holding + best_hold

        # the next run starts the period after the one just covered
        i = best_end + 1

    # number of periods that actually produced
    num_runs = 0
    p = 0
    while p < n:
        if produce_flag[p] == 1:
            num_runs = num_runs + 1
        p = p + 1

    summary = [total_setup + total_holding, total_setup, total_holding, num_runs]
    detail = [produce_flag, production_qty, run_holding]
    return (summary, detail)


# ---------------------------------------------------------------
# Test cases - commented out before submitting to Gradescope
# ---------------------------------------------------------------
# From Section 9.4:  500 300 210 660 450 300, setup 300, holding 0.45
# demands = [500, 300, 210, 660, 450, 300]
# summary, detail = silverMeal(demands, 300, 0.45)
# print(summary)          # [1426.5, 900, 526.5, 3]
# print(detail[0])        # [1, 0, 0, 1, 0, 1]
# print(detail[1])        # [1010, 0, 0, 1110, 0, 300]
# print(detail[2])        # [324.0, 0, 0, 202.5, 0, 0]
#
# Default holding cost of 1:
# print(silverMeal([10, 20, 30], 100))   # ([220.0, 200.0, 20.0, 2], ...)
