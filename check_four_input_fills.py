"""Check every one-row change to an at-most-one-gate truth table."""

import argparse
import json

from check_completions import bitwise_circuits, scalar_circuits


def bits(table, width):
    return "".join(str((table >> row) & 1) for row in range(width))


def bitwise_changes(small, within_two, width):
    return {
        (row, (changed >> row) & 1, easy, changed): changed not in within_two
        for row in range(width)
        for easy in small
        for changed in (easy ^ (1 << row),)
    }


def scalar_changes(small, within_two, width):
    cheap_strings = {bits(table, width) for table in within_two}
    results = {}
    for easy in small:
        original = bits(easy, width)
        for row, bit in enumerate(original):
            replacement = "1" if bit == "0" else "0"
            filled = original[:row] + replacement + original[row + 1:]
            changed = int(filled[::-1], 2)
            results[row, int(replacement), easy, changed] = filled not in cheap_strings
    return results


def compute(inputs, plant_wrong_size=False):
    width = 1 << inputs
    bitwise = bitwise_circuits(inputs)
    scalar = scalar_circuits(inputs)
    if bitwise != scalar:
        raise SystemExit(f"Circuit inventories disagree at {inputs} inputs")
    fast = bitwise_changes(bitwise[1], bitwise[2], width)
    slow = scalar_changes(scalar[1], scalar[2], width)
    if plant_wrong_size:
        point = (width - 1, 1, 0, 1 << (width - 1))
        fast[point] = False
    for key in sorted(fast.keys() | slow.keys()):
        if fast.get(key) != slow.get(key):
            row, fill, easy, changed = key
            raise SystemExit(
                f"One-row verdict mismatch at row {row}, fill {fill}, "
                f"completion {bits(easy, width)}, filled {bits(changed, width)}"
            )
    counts = [[0, 0] for _ in range(width)]
    for (row, fill, _, _), hard in fast.items():
        counts[row][fill] += hard
    return bitwise, fast, counts


def paired_witnesses(checks, completions, width):
    row = width - 1
    witnesses = []
    for fill, easy in enumerate(completions):
        changed = easy ^ (1 << row)
        if not checks.get((row, fill, easy, changed), False):
            raise SystemExit(f"Expected paired witness missing for fill {fill}")
        text = bits(easy, width)
        witnesses.append({
            "fill": fill, "partial": text[:-1] + "?",
            "completion": text, "filled": bits(changed, width),
        })
    return witnesses


def run(plant_wrong_size):
    _, small_checks, _ = compute(3)
    baseline = paired_witnesses(small_checks, (252, 60), 8)
    bounds, checks, counts = compute(4, plant_wrong_size)
    lifted = paired_witnesses(checks, (252 | (252 << 8), 60 | (60 << 8)), 16)
    if not all(all(row) for row in counts):
        raise SystemExit("A row is missing a witness for at least one fill bit")
    return {
        "three_input_control": baseline,
        "bounds_0_1_2": list(map(len, bounds)),
        "one_bit_changes": len(checks),
        "one_bit_changes_above_two": sum(checks.values()),
        "hard_changes_by_row_and_fill_bit": counts,
        "lifted_witnesses": lifted,
        "fixed_fill_patterns_covered": 1 << 16,
        "patterns_per_last_fill_bit": 1 << 15,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-wrong-size", action="store_true")
    print(json.dumps(run(parser.parse_args().plant_wrong_size), indent=2))
