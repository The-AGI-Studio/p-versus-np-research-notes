
"""Find and check an optimal adaptive safe-fill tree in the four-input model."""

import argparse
from collections import Counter
from functools import cache
import json

from check_four_input_fills import bits
from check_three_gate_fills import bitwise_three_gate_tables, scalar_three_gate_tables

ROWS = tuple(range(1, 16))
ZERO_LEAF, ONE_LEAF = -1, -2


def packed_search(only_zero, only_one):
    def column_masks(tables):
        return {
            row: sum(1 << i for i, table in enumerate(tables) if table & (1 << row))
            for row in ROWS
        }

    zero_columns = column_masks(only_zero)
    one_columns = column_masks(only_one)
    root = (1 << len(only_zero)) - 1, (1 << len(only_one)) - 1

    def children(zero, one, row):
        yes = zero & zero_columns[row], one & one_columns[row]
        return (zero ^ yes[0], one ^ yes[1]), yes

    @cache
    def can_solve(zero, one, budget):
        if not (zero and one):
            return True
        if not budget:
            return False
        for row in ROWS:
            left, right = children(zero, one, row)
            if left == (0, 0) or right == (0, 0):
                continue
            if can_solve(*left, budget - 1) and can_solve(*right, budget - 1):
                return True
        return False

    def minimum(state, ceiling):
        return next(budget for budget in range(ceiling + 1) if can_solve(*state, budget))

    optimum = minimum(root, len(ROWS))
    tree = []

    def build(state, ceiling):
        zero, one = state
        if not one:
            return ZERO_LEAF
        if not zero:
            return ONE_LEAF
        budget = minimum(state, ceiling) - 1
        for row in ROWS:
            left, right = children(zero, one, row)
            if left == (0, 0) or right == (0, 0):
                continue
            if can_solve(*left, budget) and can_solve(*right, budget):
                index = len(tree)
                tree.append(None)
                tree[index] = row, build(left, budget), build(right, budget)
                return index
        raise AssertionError("No branch realizes the calculated depth")

    if build(root, optimum) != 0:
        raise AssertionError("Expected a nonempty tree")
    return optimum, tree, can_solve.cache_info().currsize


def scalar_losing(only_zero, only_one, depth):
    """At each row, ask whether an adversary can keep both labels possible."""
    @cache
    def losing(zero, one, budget):
        if not zero or not one:
            return False
        if budget == 0:
            return True
        for index in range(len(ROWS)):
            # A row constant over both classes cannot help.
            values = {word[index] for word in zero}
            values.update(word[index] for word in one)
            if len(values) < 2:
                continue
            for bit in "01":
                left = tuple(word for word in zero if word[index] == bit)
                right = tuple(word for word in one if word[index] == bit)
                if losing(left, right, budget - 1):
                    break
            else:
                return False
        return True

    verdict = losing(tuple(sorted(only_zero)), tuple(sorted(only_one)), depth)
    return verdict, losing.cache_info().currsize


def traverse(tree, partial):
    index = 0
    visited = set()
    rows = set()
    while index not in (ZERO_LEAF, ONE_LEAF):
        if not 0 <= index < len(tree) or index in visited:
            raise SystemExit("Malformed adaptive tree")
        visited.add(index)
        row, left, right = tree[index]
        if row not in ROWS or row in rows:
            raise SystemExit(f"Invalid or repeated probe row {row} on partial ?{bits(partial, 16)[1:]}")
        rows.add(row)
        index = right if partial & (1 << row) else left
    return int(index == ONE_LEAF), len(rows)


def scalar_tree_outcomes(tree, partials):
    result = {}

    def group(index, tables, depth, seen):
        if index in (ZERO_LEAF, ONE_LEAF):
            result.update((table, (int(index == ONE_LEAF), depth)) for table in tables)
            return
        if not 0 <= index < len(tree):
            raise SystemExit("Malformed scalar adaptive tree")
        row, left, right = tree[index]
        if row not in ROWS or row in seen:
            raise SystemExit(f"Invalid or repeated scalar probe row {row}")
        group(left, [table for table in tables if table[row - 1] == "0"], depth + 1, seen | {row})
        group(right, [table for table in tables if table[row - 1] == "1"], depth + 1, seen | {row})

    group(0, partials, 0, frozenset())
    return result


def run(plant_bad_tree):
    packed = bitwise_three_gate_tables()
    scalar = scalar_three_gate_tables()
    if packed != scalar:
        raise SystemExit("Circuit inventories disagree")

    _, two, three = packed
    partials = {table & 65534 for table in two}
    zero = sorted(table for table in partials if (table | 1) not in three)
    one = sorted(table for table in partials if table not in three)

    _, scalar_two, scalar_three = scalar
    scalar_partials = {bits(table, 16)[1:] for table in scalar_two}
    scalar_complete = {bits(table, 16) for table in scalar_three}
    scalar_zero = {table for table in scalar_partials if "1" + table not in scalar_complete}
    scalar_one = {table for table in scalar_partials if "0" + table not in scalar_complete}
    if (set(bits(table, 16)[1:] for table in zero),
            set(bits(table, 16)[1:] for table in one)) != (scalar_zero, scalar_one):
        raise SystemExit("Opposite-fill classes disagree")

    optimum, tree, packed_states = packed_search(zero, one)
    below, below_states = scalar_losing(scalar_zero, scalar_one, optimum - 1)
    at, at_states = scalar_losing(scalar_zero, scalar_one, optimum)
    if not below or at:
        raise SystemExit("Packed and scalar searches disagree on the optimum")

    if plant_bad_tree:
        row, left, right = tree[0]
        tree[0] = row, right, left
    expected = scalar_tree_outcomes(tree, scalar_partials)
    depths, choices = Counter(), Counter()
    for table in sorted(partials):
        known = bits(table, 16)[1:]
        fill, depth = traverse(tree, table)
        if (fill, depth) != expected[known]:
            raise SystemExit(f"Adaptive tree evaluators disagree for ?{known}")
        if (table | fill) not in three or str(fill) + known not in scalar_complete:
            raise SystemExit(f"Adaptive tree returned unsafe fill {fill} on ?{known}")
        depths[depth] += 1
        choices[fill] += 1
    if max(depths) != optimum:
        raise SystemExit("The checked worst-case depth differs from the optimum")

    return {
        "optimum_worst_case_probes": optimum,
        "root_row": tree[0][0],
        "internal_nodes": len(tree),
        "leaves": len(tree) + 1,
        "admissible_partials_checked": len(partials),
        "partial_depth_counts": dict(sorted(depths.items())),
        "fill_counts": dict(sorted(choices.items())),
        "packed_states": packed_states,
        "scalar_losing_states_below_and_at_optimum": [below_states, at_states],
        "tree": tree,
        "leaf_encoding": {"zero": ZERO_LEAF, "one": ONE_LEAF},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-bad-tree", action="store_true")
    print(json.dumps(run(parser.parse_args().plant_bad_tree), indent=2))
