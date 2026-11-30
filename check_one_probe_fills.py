
"""Test all fixed one-row probes with the four-input two/three-gate promise."""

import argparse
from collections import Counter
from itertools import product
import json

from check_four_input_fills import bits
from check_three_gate_fills import bitwise_three_gate_tables, scalar_three_gate_tables

PROBES = range(1, 16)
RULES = tuple(product((0, 1), repeat=2))
# Pairs of partial masks. In each pair, only 0 is safe on the left and
# only 1 on the right. Their missing first row is stored as zero.
PAIRS = ((60, 62), (90, 62))


def bitwise_verdicts(two, three):
    safe = {
        partial: tuple(fill for fill in (0, 1) if (partial | fill) in three)
        for partial in {mask & 65534 for mask in two}
    }
    failures = {
        (row, rule): {
            partial for partial, fills in safe.items()
            if rule[(partial >> row) & 1] not in fills
        }
        for row, rule in product(PROBES, RULES)
    }
    return safe, failures


def scalar_verdicts(two, three):
    partials = {bits(mask, 16)[1:] for mask in two}
    totals = {bits(mask, 16) for mask in three}

    def encode(known):
        return sum(1 << row for row, value in enumerate(known, start=1) if value == "1")

    safe = {
        encode(known): tuple(int(fill) for fill in "01" if fill + known in totals)
        for known in partials
    }
    failures = {}
    for row, rule in product(PROBES, RULES):
        replacement = {"0": str(rule[0]), "1": str(rule[1])}
        failures[row, rule] = {
            encode(known) for known in partials
            if replacement[known[row - 1]] + known not in totals
        }
    return safe, failures


def run(plant_bad_verdict):
    fast_inventory = bitwise_three_gate_tables()
    scalar_inventory = scalar_three_gate_tables()
    if fast_inventory != scalar_inventory:
        raise SystemExit("Circuit inventories disagree")
    safe, fast = bitwise_verdicts(*fast_inventory[1:])
    scalar_safe, slow = scalar_verdicts(*scalar_inventory[1:])
    if safe != scalar_safe:
        raise SystemExit("Safe-fill classifications disagree")
    if plant_bad_verdict:
        fast[1, (0, 0)].remove(62)
    for (row, rule), failures in fast.items():
        if failures != slow[row, rule]:
            mismatch = min(failures ^ slow[row, rule])
            raise SystemExit(f"Probe verdict mismatch at row {row}, rule {rule}, partial ?{bits(mismatch, 16)[1:]}")

    covered = set()
    pairs = []
    for left, right in PAIRS:
        if safe[left] != (0,) or safe[right] != (1,):
            raise SystemExit("A collision pair lacks opposite required fills")
        agreement = [row for row in PROBES if not ((left ^ right) & (1 << row))]
        covered.update(agreement)
        pairs.append({
            "only_zero_safe": "?" + bits(left, 16)[1:],
            "only_one_safe": "?" + bits(right, 16)[1:],
            "agree_at_probe_rows": agreement,
        })
    if covered != set(PROBES) or not all(fast.values()):
        raise SystemExit("A fixed one-row rule survived")

    counts = Counter(safe.values())
    return {
        "tables_within_2_and_3_gates": [len(group) for group in fast_inventory[1:]],
        "admissible_partials": len(safe),
        "safe_fill_counts": {
            "both": counts[0, 1], "only_zero": counts[0,], "only_one": counts[1,], "neither": counts[()],
        },
        "rules_checked": len(fast),
        "rules_failed": sum(bool(failures) for failures in fast.values()),
        "failure_counts_by_probe": [
            {"row": row, **{
                name: len(fast[row, rule])
                for name, rule in zip(("constant_zero", "identity", "negation", "constant_one"), RULES)
            }}
            for row in PROBES
        ],
        "collision_pairs": pairs,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-bad-verdict", action="store_true")
    print(json.dumps(run(parser.parse_args().plant_bad_verdict), indent=2))
