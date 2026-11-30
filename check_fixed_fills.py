"""Enumerate the fixed three-input fills for the Cycle 1 promise."""

import argparse
import csv
import sys
from itertools import product

from check_completions import bitwise_circuits, scalar_circuits


ROWS = 8
FULL_MASK = (1 << ROWS) - 1


def bits(mask):
    return "".join(str((mask >> i) & 1) for i in range(ROWS))


def bitwise_failures(small, within_two):
    completions_by_care = [{} for _ in range(FULL_MASK + 1)]
    small = sorted(small, key=bits)
    for care, choices in enumerate(completions_by_care):
        for completion in small:
            choices.setdefault(completion & care, completion)

    def witness(care, ones, small_completion, filled):
        partial = "".join(bit if specified == "1" else "?"
                          for bit, specified in zip(bits(ones), bits(care)))
        return partial, bits(small_completion), bits(filled)

    results = {}
    for fill in range(FULL_MASK + 1):
        count = 0
        first = None
        for care, choices in enumerate(completions_by_care):
            for ones, completion in choices.items():
                filled = ones | (fill & (FULL_MASK ^ care))
                if filled not in within_two:
                    count += 1
                    current = witness(care, ones, completion, filled)
                    if first is None or current < first:
                        first = current
        results[bits(fill)] = count, first
    return sum(map(len, completions_by_care)), results


def scalar_failures(small, within_two):
    small = sorted(map(bits, small))
    within_two = set(map(bits, within_two))
    yes_tables = []
    for chars in product("01?", repeat=ROWS):
        specified = [(row, bit) for row, bit in enumerate(chars) if bit != "?"]
        for completion in small:
            if all(completion[row] == bit for row, bit in specified):
                yes_tables.append(("".join(chars), completion))
                break

    results = {}
    for pattern in product("01", repeat=ROWS):
        count = 0
        first = None
        for partial, completion in yes_tables:
            filled = "".join(fill if bit == "?" else bit
                             for bit, fill in zip(partial, pattern))
            if filled not in within_two:
                count += 1
                if first is None:
                    first = partial, completion, filled
        results["".join(pattern)] = count, first
    return len(yes_tables), results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-fill-error", action="store_true",
                        help="negative control that replaces one result with a false survivor")
    args = parser.parse_args()

    bitwise = bitwise_circuits(3)
    scalar = scalar_circuits(3)
    if bitwise != scalar:
        raise SystemExit("Gate enumerators disagree")
    yes_count, first = bitwise_failures(bitwise[1], bitwise[2])
    other_yes_count, second = scalar_failures(scalar[1], scalar[2])
    if args.plant_fill_error:
        first["00000000"] = 0, None
    if yes_count != other_yes_count or first != second:
        raise SystemExit("Fill enumerators disagree")
    if yes_count != 4271 or len(first) != 256:
        raise SystemExit("Coverage control failed")
    if any(first[fill][0] != 1032 for fill in ("00000000", "11111111")):
        raise SystemExit("Cycle 1 controls failed")

    output = csv.writer(sys.stdout, lineterminator="\n")
    output.writerow(("fill_pattern", "partial_yes_tables_mapped_to_no", "verdict",
                     "partial_table", "small_completion", "filled_table"))
    for fill, (count, item) in sorted(first.items()):
        verdict = "counterexample" if item else "survives"
        output.writerow((fill, count, verdict, *(item or ("", "", ""))))


if __name__ == "__main__":
    main()
