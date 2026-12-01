"""Compare the threshold census with two published tables and Zubkov's formula."""
import argparse
from collections import Counter
from math import comb, prod

from check_read_once_threshold import EXPECTED, formula_tables


# Table II, p. 315, AOEN column: (all-essential, including inessential).
KODANDAPANI_SETH = {4: (2154, 2680), 5: (56946, 68968)}
# Couceiro, Lehtonen and Waldhauser, Table 1, k = l = 2.
ALL_ESSENTIAL = {4: 64_594, 5: 4_294_642_034}


def partition_prices(total):
    prices = {(1,): 1}
    for degree in range(1, total):
        next_prices = Counter()
        for parts, price in prices.items():
            for size, multiplicity in Counter(parts).items():
                raised = list(parts)
                raised[raised.index(size)] += 1
                dest = tuple(sorted(raised, reverse=True))
                next_prices[dest] += price * (size + 1) * multiplicity
            next_prices[(*parts, 1)] += price * (degree - len(parts) + 1)
        prices = next_prices
    return prices


def fibonacci(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def zubkov(n):
    return sum(price * 2 ** (n - len(parts)) * prod(fibonacci(q + 4) for q in parts)
               for parts, price in partition_prices(n - 1).items())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-inessential", action="store_true",
                        help="plant an error by reading the adjacent total column")
    args = parser.parse_args()
    mismatches = False
    for n, expected in zip((4, 5), EXPECTED):
        all_essential = ALL_ESSENTIAL[n]
        recomputed = sum((-1) ** j * comb(n, j) * 2 ** (2 ** (n - j)) for j in range(n + 1))
        computed = len(formula_tables(n))
        published = KODANDAPANI_SETH[n][args.include_inessential]
        formula = zubkov(n)
        observed = (all_essential, computed, all_essential - published)
        if observed != expected or all_essential != recomputed or published != computed or formula != computed:
            mismatches = True
        print(f"n={n} all-essential={all_essential} enumeration={computed} "
              f"table={published} Zubkov={formula} difference={observed[2]}")
    if mismatches:
        raise SystemExit("The selected literature counts do not match the stated census.")


if __name__ == "__main__":
    main()
