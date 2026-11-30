
"""Find fixed known rows that suffice in the four-input safe-fill model."""

import argparse
from collections import Counter
from itertools import combinations
import json
from operator import itemgetter

from check_four_input_fills import bits
from check_three_gate_fills import bitwise_three_gate_tables, scalar_three_gate_tables

ROWS = tuple(range(1, 16))
KNOWN = (1 << 16) - 2


def bitwise_resolving(two, three):
    # A two-gate completion whose flipped first bit exceeds three gates
    # forces the first bit of that completion.
    only_zero = {table for table in two if not table & 1 and (table ^ 1) not in three}
    only_one = {table ^ 1 for table in two if table & 1 and (table ^ 1) not in three}
    differences = {left ^ right for left in only_zero for right in only_one}

    # Any subset of a pair's agreeing rows admits that collision.
    bad = set()
    for difference in differences:
        agreeing = KNOWN ^ difference
        subset = agreeing
        while subset:
            bad.add(subset)
            subset = (subset - 1) & agreeing
        bad.add(0)
    return only_zero, only_one, differences, set(range(0, KNOWN + 1, 2)) - bad


def scalar_resolving(two, three):
    partials = {bits(table, 16)[1:] for table in two}
    complete = {bits(table, 16) for table in three}
    forced_zero = {known for known in partials if "1" + known not in complete}
    forced_one = {known for known in partials if "0" + known not in complete}
    resolving = set()
    for size in range(1, len(ROWS) + 1):
        for rows in combinations(ROWS, size):
            observe = itemgetter(*(row - 1 for row in rows))
            zero_signatures = set(map(observe, forced_zero))
            if zero_signatures.isdisjoint(map(observe, forced_one)):
                resolving.add(sum(1 << row for row in rows))
    if not (forced_zero and forced_one):
        resolving.add(0)
    return forced_zero, forced_one, resolving


def selected_rows(mask):
    return [row for row in ROWS if mask & (1 << row)]


def run(plant_bad_subset):
    fast_inventory = bitwise_three_gate_tables()
    scalar_inventory = scalar_three_gate_tables()
    if fast_inventory != scalar_inventory:
        raise SystemExit("Circuit inventories disagree")
    only_zero, only_one, differences, fast = bitwise_resolving(*fast_inventory[1:])
    scalar_zero, scalar_one, slow = scalar_resolving(*scalar_inventory[1:])
    if ({bits(table, 16)[1:] for table in only_zero},
            {bits(table, 16)[1:] for table in only_one}) != (scalar_zero, scalar_one):
        raise SystemExit("Opposite-fill classes disagree")

    if plant_bad_subset:
        smallest = min(fast, key=lambda mask: (mask.bit_count(), mask))
        fast.add(smallest & (smallest - 1))
    if fast != slow:
        mask = min(fast ^ slow)
        raise SystemExit(
            f"Resolution mismatch for rows {selected_rows(mask)}: "
            f"bitmask={mask in fast}, projections={mask in slow}"
        )
    by_size = Counter(mask.bit_count() for mask in fast)
    minimum = min(by_size)
    best = sorted(mask for mask in fast if mask.bit_count() == minimum)

    # Check a concrete rule using each minimum set: output one on exactly
    # the observed signatures requiring one, and output zero otherwise.
    two, three = fast_inventory[1:]
    choices_checked = 0
    for mask in best:
        choose_one = {partial & mask for partial in only_one}
        for partial in {table & KNOWN for table in two}:
            choice = int((partial & mask) in choose_one)
            if (partial | choice) not in three:
                raise SystemExit(f"An explicit rule failed for row mask {mask}, partial {partial}")
            choices_checked += 1

    return {
        "required_zero_and_one": [len(only_zero), len(only_one)],
        "opposite_pairs": len(only_zero) * len(only_one),
        "distinct_difference_masks": len(differences),
        "row_sets_tested": 1 << len(ROWS),
        "resolving_sets": len(fast),
        "resolving_sets_by_size": [by_size[size] for size in range(len(ROWS) + 1)],
        "minimum_size": minimum,
        "minimum_masks": best,
        "minimum_sets": [selected_rows(mask) for mask in best],
        "explicit_rule_checks": choices_checked,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-bad-subset", action="store_true")
    print(json.dumps(run(parser.parse_args().plant_bad_subset), indent=2))
