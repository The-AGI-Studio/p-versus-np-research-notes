"""Check four-input one-row changes against the three-gate budget."""

import argparse
import json
from itertools import product

from check_completions import bitwise_circuits, bitwise_outputs, input_tables, scalar_circuits
from check_four_input_fills import bits, bitwise_changes, scalar_changes


def bitwise_three_gate_tables():
    wires = input_tables(4)
    _, small, two = bitwise_circuits(4)
    three = set(two)
    for first in small:
        with_first = (*wires, first)
        for second in set(bitwise_outputs(with_first, wires[1])):
            three.update(bitwise_outputs((*with_first, second), wires[1]))
    return small, two, three


def scalar_three_gate_tables():
    rows = tuple(product((0, 1), repeat=4))
    wires = ((0,) * len(rows), (1,) * len(rows), *zip(*rows))
    operations = tuple(product((0, 1), repeat=4))

    def outputs(pairs):
        return {
            tuple(gate[cell] for cell in cells)
            for left, right in pairs
            for cells in (tuple(2 * a + b for a, b in zip(left, right)),)
            for gate in operations
        }

    def encode(tables):
        return {sum(bit << row for row, bit in enumerate(table)) for table in tables}

    one = set(wires) | outputs(product(wires, repeat=2))
    two = set(one)
    last_inputs = set()
    for first in one:
        available = (*wires, first)
        seconds = outputs(product(available, repeat=2))
        two.update(seconds)
        for second in seconds:
            last_inputs.update(product((*available, second), repeat=2))
    return encode(one), encode(two), encode(two | outputs(last_inputs))


def describe(row, fill, completion, changed):
    table = bits(completion, 16)
    return {
        "row": row, "input": f"{row:04b}", "fill": fill,
        "partial": table[:row] + "?" + table[row + 1:],
        "completion": table, "changed": bits(changed, 16),
    }


def run(plant_wrong_size):
    small, two, three = bitwise_three_gate_tables()
    scalar_small, scalar_two, scalar_three = scalar_three_gate_tables()
    if (small, two, three) != (scalar_small, scalar_two, scalar_three):
        raise SystemExit("Circuit inventories disagree")
    if (scalar_small, scalar_two) != scalar_circuits(4)[1:]:
        raise SystemExit("The Cycle 8 circuit inventories changed")

    fast = bitwise_changes(two, three, 16)
    slow = scalar_changes(scalar_two, scalar_three, 16)
    smallest = (0, 1, 0, 1)
    if plant_wrong_size:
        fast[smallest] = True
    if fast != slow:
        row, fill, completion, changed = min(k for k in fast.keys() | slow.keys() if fast.get(k) != slow.get(k))
        raise SystemExit(
            f"One-row verdict mismatch at row {row}, fill {fill}, "
            f"completion {bits(completion, 16)}, filled {bits(changed, 16)}"
        )

    survivors = [case for case, hard in fast.items() if not hard]
    smallest_survivor = min(survivors, key=lambda case: (case[0], bits(case[2], 16)))
    if smallest_survivor != smallest or smallest_survivor[3] in two:
        raise SystemExit("The smallest surviving change did not have minimum size three")
    witness_cases = [(0, 0, 63, 62), (0, 1, 60, 61)]
    if not all(fast.get(case, False) for case in witness_cases):
        raise SystemExit("A fixed-fill witness was missing")
    hard_per_row = [[0, 0] for _ in range(16)]
    for (row, fill, _, _), hard in fast.items():
        hard_per_row[row][fill] += hard
    if not all(all(counts) for counts in hard_per_row):
        raise SystemExit("A row is missing a witness for a fill bit")
    return {
        "bounds_0_1_2_3": [len(input_tables(4)), len(small), len(two), len(three)],
        "one_row_changes": len(fast),
        "changes_within_three": len(survivors),
        "changes_above_three": sum(fast.values()),
        "hard_changes_by_row_and_fill_bit": hard_per_row,
        "smallest_survivor": describe(*smallest_survivor),
        "paired_witnesses": [describe(*case) for case in witness_cases],
        "fixed_fill_patterns_covered": 1 << 16,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-wrong-size", action="store_true")
    print(json.dumps(run(parser.parse_args().plant_wrong_size), indent=2))
