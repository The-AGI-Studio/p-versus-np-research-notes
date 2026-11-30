
"""Compare fixed and adaptive probes for two missing rows in the four-input model."""

import argparse
from collections import Counter
from functools import cache
from itertools import combinations
import json
from operator import itemgetter

from check_four_input_fills import bits
from check_three_gate_fills import bitwise_three_gate_tables, scalar_three_gate_tables

ALL_ROWS = tuple(range(16))
ALL_FILLS = frozenset(range(4))


def choices_for_rows(missing):
    first, second = missing
    return (0, 1 << first, 1 << second, (1 << first) | (1 << second))


def packed_family(two, three, missing):
    fills = choices_for_rows(missing)
    known = 65535 ^ fills[3]
    partials = sorted({table & known for table in two})
    return {
        partial: sum(1 << fill for fill, extra in enumerate(fills) if (partial | extra) in three)
        for partial in partials
    }


def scalar_family(two, three, missing):
    first, second = missing
    strings = {bits(table, 16) for table in three}

    def partial(table):
        return table[:first] + "?" + table[first + 1:second] + "?" + table[second + 1:]

    def filled(table, fill):
        return (table[:first] + str(fill % 2) + table[first + 1:second]
                + str(fill // 2) + table[second + 1:])

    return {
        word: frozenset(fill for fill in ALL_FILLS if filled(word, fill) in strings)
        for word in {partial(bits(table, 16)) for table in two}
    }


def packed_word(table, missing):
    text = list(bits(table, 16))
    for row in missing:
        text[row] = "?"
    return "".join(text)


def packed_partitions(family, rows):
    tables = tuple(family)
    root = (1 << len(tables)) - 1
    columns = {
        row: sum(1 << i for i, table in enumerate(tables) if table & (1 << row))
        for row in rows
    }
    allowed = tuple(
        sum(1 << i for i, table in enumerate(tables) if family[table] & (1 << fill))
        for fill in range(4)
    )

    def common_fill(state):
        return next((fill for fill, safe in enumerate(allowed) if state & safe == state), None)

    def split(state, row):
        yes = state & columns[row]
        return state ^ yes, yes

    return root, split, common_fill


def packed_fixed(rows, root, split, common_fill):
    def resolves(query_rows):
        unresolved = [root]
        for row in query_rows:
            unresolved = [
                child for state in unresolved for child in split(state, row)
                if child and common_fill(child) is None
            ]
            if not unresolved:
                return True
        return not unresolved or common_fill(root) is not None

    return {
        queries for size in range(len(rows) + 1) for queries in combinations(rows, size)
        if resolves(queries)
    }


def scalar_fixed(family, rows):
    def resolves(query_rows):
        if not query_rows:
            return bool(set.intersection(set(ALL_FILLS), *family.values()))
        observe = itemgetter(*query_rows)
        assigned = {}
        for word, fills in family.items():
            signature = observe(word)
            available = assigned.get(signature, ALL_FILLS) & fills
            if not available:
                return False
            assigned[signature] = available
        return True

    return {
        queries for size in range(len(rows) + 1) for queries in combinations(rows, size)
        if resolves(queries)
    }


def packed_adaptive(rows, root, split, common_fill):
    @cache
    def can_solve(state, budget):
        if common_fill(state) is not None:
            return True
        if not budget:
            return False
        for row in rows:
            left, right = split(state, row)
            if left and right and can_solve(left, budget - 1) and can_solve(right, budget - 1):
                return True
        return False

    def minimum(state, ceiling):
        return next(budget for budget in range(ceiling + 1) if can_solve(state, budget))

    optimum = minimum(root, len(rows))
    tree = []

    def build(state, budget):
        fill = common_fill(state)
        if fill is not None:
            return -1 - fill
        budget = minimum(state, budget) - 1
        for row in rows:
            left, right = split(state, row)
            if left and right and can_solve(left, budget) and can_solve(right, budget):
                index = len(tree)
                tree.append(None)
                tree[index] = row, build(left, budget), build(right, budget)
                return index
        raise AssertionError("No probe realizes the calculated budget")

    if build(root, optimum) != 0:
        raise AssertionError("Expected a nonconstant decision tree")
    states = can_solve.cache_info().currsize
    can_solve.cache_clear()
    return optimum, tree, states


def scalar_adaptive_loses(family, rows, budget):
    @cache
    def loses(words, remaining):
        common = set(ALL_FILLS)
        for word in words:
            common.intersection_update(family[word])
            if not common:
                break
        if common:
            return False
        if remaining == 0:
            return True
        for row in rows:
            zero, one = [], []
            for word in words:
                (one if word[row] == "1" else zero).append(word)
            if not zero or not one:
                continue
            if not loses(tuple(zero), remaining - 1) and not loses(tuple(one), remaining - 1):
                return False
        return True

    answer = loses(tuple(sorted(family)), budget)
    states = loses.cache_info().currsize
    loses.cache_clear()
    return answer, states


def evaluate(tree, table, rows):
    index = 0
    path = []
    while index >= 0:
        if index >= len(tree) or len(path) >= len(rows):
            raise SystemExit("Malformed probe tree")
        row, left, right = tree[index]
        if row not in rows or row in path:
            raise SystemExit("Probe tree queries a missing or repeated row")
        path.append(row)
        index = right if table & (1 << row) else left
    fill = -index - 1
    if fill not in ALL_FILLS:
        raise SystemExit("Probe tree returned an invalid fill code")
    return fill, len(path)


def run_case(packed, scalar, missing, plant):
    rows = tuple(row for row in ALL_ROWS if row not in missing)
    data = packed_family(*packed[1:], missing)
    text = scalar_family(*scalar[1:], missing)
    translated = {
        packed_word(table, missing): frozenset(fill for fill in ALL_FILLS if mask & (1 << fill))
        for table, mask in data.items()
    }
    if translated != text or any(not fills for fills in text.values()):
        raise SystemExit(f"Fill classifications disagree for missing rows {missing}")

    root, split, common = packed_partitions(data, rows)
    fixed = packed_fixed(rows, root, split, common)
    if fixed != scalar_fixed(text, rows):
        raise SystemExit(f"Fixed-set verdicts disagree for missing rows {missing}")
    minimum_fixed = min(map(len, fixed))
    smallest_fixed = sorted(q for q in fixed if len(q) == minimum_fixed)

    depth, tree, packed_states = packed_adaptive(rows, root, split, common)
    below, below_states = scalar_adaptive_loses(text, rows, depth - 1)
    at, at_states = scalar_adaptive_loses(text, rows, depth)
    if not below or at:
        raise SystemExit(f"Adaptive searches disagree for missing rows {missing}")

    if plant:
        row, left, right = tree[0]
        tree[0] = row, right, left
    depth_counts = Counter()
    for table, allowed in data.items():
        fill, used = evaluate(tree, table, rows)
        word = packed_word(table, missing)
        if not (allowed & (1 << fill)) or fill not in text[word]:
            raise SystemExit(f"Unsafe adaptive fill {fill} on {word} with missing rows {missing}")
        depth_counts[used] += 1
    if max(depth_counts) != depth:
        raise SystemExit(f"Verified probe depth disagrees for missing rows {missing}")
    return {
        "missing_rows": missing,
        "hamming_distance": (missing[0] ^ missing[1]).bit_count(),
        "admissible_partials": len(data),
        "allowed_fill_count_histogram": dict(sorted(Counter(map(len, text.values())).items())),
        "minimum_fixed_probes": minimum_fixed,
        "minimum_fixed_sets": len(smallest_fixed),
        "all_sufficient_fixed_sets": len(fixed),
        "example_fixed_rows": smallest_fixed[0],
        "minimum_adaptive_probes": depth,
        "adaptive_internal_nodes": len(tree),
        "adaptive_path_depths": dict(sorted(depth_counts.items())),
        "adaptive_search_states": [packed_states, below_states, at_states],
        "adaptive_tree": tree,
    }



def check_row_symmetries(inventories):
    # Coordinate flips translate rows. Adjacent coordinate swaps generate
    # all input permutations. Check that both cumulative budgets survive.
    def swap(row, left, right):
        different = bool(row & left) != bool(row & right)
        return row ^ (left | right) if different else row

    row_maps = [tuple(row ^ bit for row in ALL_ROWS) for bit in (1, 2, 4, 8)]
    row_maps.extend(
        tuple(swap(row, left, right) for row in ALL_ROWS)
        for left, right in ((1, 2), (2, 4), (4, 8))
    )
    for table_set in inventories:
        for row_map in row_maps:
            mapped = {
                sum(1 << new_row for old_row, new_row in enumerate(row_map) if table & (1 << old_row))
                for table in table_set
            }
            if mapped != table_set:
                raise SystemExit("A row symmetry changed a circuit inventory")


def run(plant_bad_tree):
    packed, scalar = bitwise_three_gate_tables(), scalar_three_gate_tables()
    if packed != scalar:
        raise SystemExit("Circuit inventories disagree")
    check_row_symmetries(packed[1:])
    return [
        run_case(packed, scalar, (0, (1 << distance) - 1), plant_bad_tree and distance == 1)
        for distance in range(1, 5)
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-bad-tree", action="store_true")
    print(json.dumps(run(parser.parse_args().plant_bad_tree), indent=2))
