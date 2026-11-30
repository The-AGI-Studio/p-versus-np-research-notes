"""Check the small matrices in the four-variable circuit note."""

import argparse
from itertools import product


TARGET = 0xA01C
ESSENTIAL = ((2, 10), (0, 4), (0, 2), (4, 5))
SPLITS = (
    ((1,), ("000", "010", "101"), ("00", "10", "01")),
    ((2,), ("000", "001", "010"), ("01", "00", "10")),
    ((3,), ("000", "010", "011"), ("01", "10", "00")),
    ((4,), ("000", "001", "010"), ("00", "11", "10")),
    ((1, 2), ("00", "01", "10"), ("0100", "0001", "1000")),
    ((1, 3), ("00", "10", "11"), ("0100", "1000", "0011")),
    ((1, 4), ("00", "01", "10"), ("0000", "1100", "1001")),
)


def column(word, left, right_bits):
    right = tuple(i for i in range(1, 5) if i not in left)
    right_row = sum(int(bit) << (4 - coordinate) for coordinate, bit in zip(right, right_bits))
    return "".join(
        str((word >> (right_row + sum(bit << (4 - coordinate)
                                    for coordinate, bit in zip(left, left_bits)))) & 1)
        for left_bits in product((0, 1), repeat=len(left))
    )


def check_obstruction(word):
    actual = []
    for left, assignments, _ in SPLITS:
        columns = tuple(column(word, left, assignment) for assignment in assignments)
        if len(set(columns)) < 3:
            raise SystemExit(f"Split {left} has only {len(set(columns))} selected columns")
        actual.append(columns)
    return tuple(actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--three-gate-example", action="store_true")
    args = parser.parse_args()
    example = sum((a ^ (b & (c ^ d))) << row
                  for row, (a, b, c, d) in enumerate(product((0, 1), repeat=4)))
    if args.three_gate_example:
        check_obstruction(example)
        raise SystemExit("The example unexpectedly passed the obstruction")

    if any((left ^ right) != 1 << (4 - coordinate)
           or (TARGET >> left & 1) == (TARGET >> right & 1)
           for coordinate, (left, right) in enumerate(ESSENTIAL, 1)):
        raise SystemExit("An essential-variable witness is wrong")
    if check_obstruction(TARGET) != tuple(expected for _, _, expected in SPLITS):
        raise SystemExit("The printed columns differ from the truth table")
    if {column(example, (1,), f"{row:03b}") for row in range(8)} != {"01", "10"}:
        raise SystemExit("The three-gate example has unexpected columns")
    print("Verified four essential variables, seven three-column obstructions, "
          "and the two-column three-gate example.")


if __name__ == "__main__":
    main()
