"""Check the polynomial identity in COVOLUME-CHECK.md (Python 3 and SymPy)."""

from sympy import Poly, symbols


def main():
    dimension, count, height, remainder, budget, scale, x_power, log_factor, small_budget, index = symbols(
        "D n H mR C b X L B delta"
    )
    h = height - remainder + budget
    lower_bound_slack = count * h + 2 * index - dimension * (height - 3 * budget)
    rank_slack = 4 * dimension - scale**2 * (dimension - count)
    index_slack = 5 * dimension * log_factor * small_budget - index
    certificate = (
        lower_bound_slack
        + (dimension - count) * (h + scale**2 * x_power)
        + x_power * rank_slack
        + 2 * index_slack
    )
    target = dimension * (4 * budget + 4 * x_power + 10 * log_factor * small_budget - remainder)
    if not Poly(target - certificate, dimension, count, height, remainder, budget,
                scale, x_power, log_factor, small_budget, index).is_zero:
        raise SystemExit("Coefficient mismatch in the covolume identity.")
    print("Verified exact polynomial identity over the integers.")


if __name__ == "__main__":
    main()
