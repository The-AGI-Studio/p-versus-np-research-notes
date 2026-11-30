"""Count the all-essential tables excluded by the read-once gate threshold."""

import argparse
from functools import cache
from itertools import combinations
from math import comb


FOUR = 0xA01C
FIVE = 0x66AAA95A
EXPECTED = ((64594, 2154, 62440), (4294642034, 56946, 4294585088))


@cache
def splits(n):
    coordinates = tuple(range(n))
    return tuple((left, tuple(i for i in coordinates if i not in left))
                 for size in range(1, n)
                 for other in combinations(coordinates[1:], size - 1)
                 for left in ((0, *other),))


@cache
def assignments(n, coordinates):
    return tuple(sum(((value >> (len(coordinates) - j - 1)) & 1) << (n - i - 1)
                     for j, i in enumerate(coordinates))
                 for value in range(1 << len(coordinates)))


def lift(word, n, own, other):
    return sum(1 << (partial | extra)
               for i, partial in enumerate(assignments(n, own)) if word >> i & 1
               for extra in assignments(n, other))


@cache
def formula_tables(n):
    if n == 1:
        return {0b01, 0b10}
    full = (1 << (1 << n)) - 1
    tables = set()
    for left, right in splits(n):
        left_tables = [lift(word, n, left, right) for word in formula_tables(len(left))]
        right_tables = [lift(word, n, right, left) for word in formula_tables(len(right))]
        for a in left_tables:
            for b in right_tables:
                parity = a ^ b
                # Both parities and the eight signed two-input conjunctions.
                tables.update((parity, full ^ parity))
                for first in (a, full ^ a):
                    for second in (b, full ^ b):
                        meet = first & second
                        tables.update((meet, full ^ meet))
    return tables


def essential(word, n):
    return all(any(((word >> row) ^ (word >> (row | delta))) & 1
                   for row in range(1 << n) if not row & delta)
               for delta in (1 << i for i in range(n)))


def class_bits(patterns):
    first = patterns[0]
    return sum(1 << index for index, pattern in enumerate(patterns) if pattern != first)


def class_indicators(word, n, left, right):
    a, b = assignments(n, left), assignments(n, right)
    rows = tuple(sum((word >> (x | y) & 1) << j for j, y in enumerate(b)) for x in a)
    if len(set(rows)) != 2:
        return None
    columns = tuple(sum((row >> j & 1) << i for i, row in enumerate(rows)) for j in range(len(b)))
    if len(set(columns)) != 2:
        return None
    return class_bits(rows), class_bits(columns)


def read_once_by_splits(word, n, top_only=False):
    if n == 1:
        return word in (0b01, 0b10)
    for left, right in splits(n):
        classes = class_indicators(word, n, left, right)
        if classes is None:
            continue
        a, b = classes
        if top_only or (read_once_by_splits(a, len(left)) and read_once_by_splits(b, len(right))):
            return True
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--top-only", action="store_true", help="deliberately skip the recursive check")
    args = parser.parse_args()
    if not (essential(FOUR, 4) and essential(FIVE, 5)):
        raise SystemExit("Both example words must depend on every input")
    if FIVE != sum((int(row & 1) ^ (FOUR >> (row >> 1) & 1)) << row for row in range(32)):
        raise SystemExit("The five-input example differs from the four-input example XOR the last bit")
    if not read_once_by_splits(FIVE, 5, top_only=True):
        raise SystemExit("The five-input example must have a feasible top split")
    if read_once_by_splits(FIVE, 5, top_only=args.top_only):
        raise SystemExit("The five-input example was incorrectly accepted after the top split")
    if read_once_by_splits(FOUR, 4):
        raise SystemExit("The four-input obstruction was incorrectly accepted")

    observed = []
    for n in (4, 5):
        candidates = formula_tables(n)
        essential_total = sum((-1) ** i * comb(n, i) * 2 ** (2 ** (n - i)) for i in range(n + 1))
        if not all(essential(table, n) for table in candidates):
            raise SystemExit("The formula enumeration generated an inessential function")
        if n == 4:
            recursive = {word for word in range(1 << 16)
                         if essential(word, n) and read_once_by_splits(word, n)}
            if recursive != candidates:
                raise SystemExit("Recursive recognition and formula enumeration differ at four inputs")
        if (FOUR if n == 4 else FIVE) in candidates:
            raise SystemExit("A worked obstruction has a read-once formula")
        observed.append((essential_total, len(candidates), essential_total - len(candidates)))
    if tuple(observed) != EXPECTED:
        raise SystemExit(f"The recorded totals differ: {observed}")
    for n, (all_essential, read_once, lower_bound) in zip((4, 5), observed):
        print(f"n={n} all-essential={all_essential} read-once={read_once} at-least-{n}={lower_bound}")
    print("Four-input agreement is exhaustive. The five-input top split passes and recursion rejects it.")


if __name__ == "__main__":
    main()
