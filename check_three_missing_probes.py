"""Compare fixed and adaptive probes for three missing rows in the four-input model."""

import argparse
from collections import Counter
from functools import cache
from itertools import combinations, permutations
import json

from check_four_input_fills import bits
from check_three_gate_fills import bitwise_three_gate_tables, scalar_three_gate_tables
from check_two_missing_probes import ALL_ROWS, check_row_symmetries


FILL_COUNT = 8
ALL_FILLS = frozenset(range(FILL_COUNT))
REPRESENTATIVES = ((0, 1, 2), (0, 1, 6), (0, 1, 14), (0, 3, 5), (0, 3, 12), (0, 3, 13))


def distances(triple):
    return tuple(sorted((left ^ right).bit_count() for left, right in combinations(triple, 2)))


def orbit_sizes():
    # Construct each orbit with the full translation/permutation group, and
    # independently classify all triples by their three pairwise distances.
    maps = []
    for order in permutations(range(4)):
        for translation in ALL_ROWS:
            maps.append(tuple(
                translation ^ sum(((row >> old) & 1) << new for new, old in enumerate(order))
                for row in ALL_ROWS
            ))
    grouped = {}
    for triple in combinations(ALL_ROWS, 3):
        grouped.setdefault(distances(triple), set()).add(triple)
    if set(grouped) != {distances(rep) for rep in REPRESENTATIVES}:
        raise SystemExit("Representative distances do not cover every missing triple")
    counts = []
    for representative in REPRESENTATIVES:
        orbit = {tuple(sorted(row_map[row] for row in representative)) for row_map in maps}
        if orbit != grouped[distances(representative)]:
            raise SystemExit(f"Symmetry and distance classifications disagree for {representative}")
        counts.append(len(orbit))
    return counts


def packed_family(two, three, missing):
    extras = [
        sum(1 << row for position, row in enumerate(missing) if fill & (1 << position))
        for fill in range(FILL_COUNT)
    ]
    known_mask = ((1 << len(ALL_ROWS)) - 1) ^ extras[-1]
    return {
        partial: sum(1 << fill for fill, extra in enumerate(extras) if partial | extra in three)
        for partial in sorted({table & known_mask for table in two})
    }


def masked_word(table, missing):
    return "".join("?" if row in missing else bit for row, bit in enumerate(bits(table, 16)))


def scalar_family(two, three, missing, rows):
    # Group complete strings by their known characters. Every group reached by
    # a two-gate string gets the set of three-gate fill codes in that group.
    def signature(word):
        return "".join(word[row] for row in rows)

    def fill(word):
        return int("".join(word[row] for row in reversed(missing)), 2)

    wanted = {signature(bits(table, 16)) for table in two}
    allowed = {key: set() for key in wanted}
    for table in three:
        word = bits(table, 16)
        key = signature(word)
        if key in allowed:
            allowed[key].add(fill(word))
    return {
        "".join("?" if row in missing else next(known) for row in ALL_ROWS): fills
        for key, fills in allowed.items()
        for known in (iter(key),)
    }


def packed_search(data, rows):
    tables = tuple(data)
    root = (1 << len(tables)) - 1
    columns = {
        row: sum(1 << index for index, table in enumerate(tables) if table & (1 << row))
        for row in rows
    }
    safe = tuple(
        sum(1 << index for index, mask in enumerate(data.values()) if mask & (1 << fill))
        for fill in range(FILL_COUNT)
    )

    @cache
    def common(state):
        return next((fill for fill, mask in enumerate(safe) if state & mask == state), None)

    def split(state, row):
        one = state & columns[row]
        return state ^ one, one

    def fixed_works(selection):
        unresolved = [root]
        for row in selection:
            unresolved = [
                child for state in unresolved for child in split(state, row)
                if child and common(child) is None
            ]
            if not unresolved:
                return True
        return common(root) is not None or not unresolved

    @cache
    def feasible(state, budget):
        if common(state) is not None:
            return True
        if budget == 0:
            return False
        for row in rows:
            left, right = split(state, row)
            if left and right and feasible(left, budget - 1) and feasible(right, budget - 1):
                return True
        return False

    def minimum(state, ceiling):
        return next(bound for bound in range(ceiling + 1) if feasible(state, bound))

    def tree(state, budget):
        fill = common(state)
        if fill is not None:
            return [fill]
        for row in rows:
            left, right = split(state, row)
            if left and right and feasible(left, budget - 1) and feasible(right, budget - 1):
                return [FILL_COUNT + row, *tree(left, budget - 1), *tree(right, budget - 1)]
        raise AssertionError("Missing feasible probe")

    sufficient = {
        selection for size in range(len(rows) + 1) for selection in combinations(rows, size)
        if fixed_works(selection)
    }
    depth = minimum(root, len(rows))
    tokens = tree(root, depth)
    feasible.cache_clear()
    common.cache_clear()
    return sufficient, depth, tokens


def scalar_fixed(family, rows):
    def works(selection):
        group_fills = {}
        for word, fills in family.items():
            answer = tuple(word[row] for row in selection)
            common = group_fills.get(answer, ALL_FILLS) & fills
            if not common:
                return False
            group_fills[answer] = common
        return True

    return {
        selection for size in range(len(rows) + 1) for selection in combinations(rows, size)
        if works(selection)
    }


def scalar_adaptive(family, rows, depth):
    def has_common(words):
        candidates = set(ALL_FILLS)
        for word in words:
            candidates.intersection_update(family[word])
            if not candidates:
                return False
        return True

    @cache
    def loses(words, budget):
        if has_common(words):
            return False
        if budget == 0:
            return True
        for row in rows:
            branches = tuple(tuple(word for word in words if word[row] == bit) for bit in "01")
            if all(branches) and not any(loses(branch, budget - 1) for branch in branches):
                return False
        return True

    root = tuple(sorted(family))
    result = loses(root, depth - 1), loses(root, depth)
    loses.cache_clear()
    return result


def parse_tree(tokens, rows):
    stream = iter(tokens)

    def parse(previous):
        token = next(stream)
        if 0 <= token < FILL_COUNT:
            return token
        row = token - FILL_COUNT
        if row not in rows or row in previous:
            raise SystemExit("Invalid row in adaptive tree")
        path = previous | {row}
        return row, parse(path), parse(path)

    tree = parse(set())
    if next(stream, None) is not None:
        raise SystemExit("Extra adaptive tree tokens")
    return tree


def evaluate(tree, table):
    depth = 0
    while isinstance(tree, tuple):
        row, left, right = tree
        tree = right if table & (1 << row) else left
        depth += 1
    return tree, depth


def fixed_lookup(family, rows):
    compatible = {}
    for table, mask in family.items():
        key = sum(bool(table & (1 << row)) << index for index, row in enumerate(rows))
        compatible[key] = compatible.get(key, (1 << FILL_COUNT) - 1) & mask
    if any(not mask for mask in compatible.values()):
        raise SystemExit("An explicit fixed lookup has an unsafe cell")
    return {key: (mask & -mask).bit_length() - 1 for key, mask in sorted(compatible.items())}


def run_case(packed, scalar, missing, orbit_size, planted):
    rows = tuple(row for row in ALL_ROWS if row not in missing)
    data = packed_family(*packed[1:], missing)
    text = scalar_family(*scalar[1:], missing, rows)
    translated = {
        masked_word(table, missing): {fill for fill in ALL_FILLS if mask & (1 << fill)}
        for table, mask in data.items()
    }
    if translated != text or any(not fills for fills in text.values()):
        raise SystemExit(f"Fill classifications disagree for {missing}")
    fixed, depth, tokens = packed_search(data, rows)
    if fixed != scalar_fixed(text, rows):
        raise SystemExit(f"Fixed-set verdicts disagree for {missing}")
    if scalar_adaptive(text, rows, depth) != (True, False):
        raise SystemExit(f"Adaptive minima disagree for {missing}")

    minimum = min(map(len, fixed))
    smallest = sorted(selection for selection in fixed if len(selection) == minimum)
    example = smallest[0]
    lookup = fixed_lookup(data, example)
    if planted:
        # Replace the first preorder leaf with another legitimate fill code
        # that the first table reaching it forbids.
        leaf = next(index for index, token in enumerate(tokens) if token < FILL_COUNT)
        tree = parse_tree(tokens, rows)
        for table, mask in data.items():
            path = tree
            position = 0
            while isinstance(path, tuple) and not table & (1 << path[0]):
                path = path[1]
                position += 1
            if position == leaf and isinstance(path, int) and mask != (1 << FILL_COUNT) - 1:
                tokens[leaf] = next(fill for fill in ALL_FILLS if not mask & (1 << fill))
                break
        else:
            raise SystemExit("Could not find a table to corrupt the first leaf")

    tree = parse_tree(tokens, rows)
    depths = Counter()
    for table, mask in data.items():
        fill, used = evaluate(tree, table)
        word = masked_word(table, missing)
        key = sum(bool(table & (1 << row)) << index for index, row in enumerate(example))
        if lookup[key] not in text[word]:
            raise SystemExit(f"Unsafe fixed fill {lookup[key]} on {word} (packed table {table})")
        if not mask & (1 << fill) or fill not in text[word]:
            raise SystemExit(f"Unsafe adaptive fill {fill} on {word} (packed table {table})")
        depths[used] += 1
    if max(depths) != depth:
        raise SystemExit(f"Verified probe depth disagrees for {missing}")
    return {
        "missing_rows": missing,
        "distances": distances(missing),
        "orbit_size": orbit_size,
        "admissible_partials": len(data),
        "safe_fill_count_histogram": dict(sorted(Counter(map(len, text.values())).items())),
        "minimum_fixed_probes": minimum,
        "minimum_fixed_sets": len(smallest),
        "all_sufficient_fixed_sets": len(fixed),
        "example_fixed_rows": example,
        "fixed_lookup": list(lookup.items()),
        "minimum_adaptive_probes": depth,
        "adaptive_internal_nodes": sum(token >= FILL_COUNT for token in tokens),
        "adaptive_path_depths": dict(sorted(depths.items())),
        "adaptive_tokens": tokens,
        "examples": list(data.items()),
    }


def run(planted=False):
    packed = bitwise_three_gate_tables()
    scalar = scalar_three_gate_tables()
    if packed != scalar:
        raise SystemExit("Circuit inventories disagree")
    check_row_symmetries(packed[1:])
    return [
        run_case(packed, scalar, rep, count, planted and index == 0)
        for index, (rep, count) in enumerate(zip(REPRESENTATIVES, orbit_sizes()))
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-bad-tree", action="store_true")
    options = parser.parse_args()
    report = run(options.plant_bad_tree)
    print(json.dumps(report, separators=(",", ":")))
