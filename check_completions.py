"""Exact small-instance test of uniform completions in the full binary basis."""

from collections import Counter
from itertools import combinations, product


def input_tables(n):
    rows = tuple(product((0, 1), repeat=n))
    return (0, (1 << len(rows)) - 1, *(
        sum(row[i] << j for j, row in enumerate(rows)) for i in range(n)
    ))


def bitwise_outputs(wires, full):
    for left, right in combinations(wires, 2):
        cells = (full ^ (left | right), (full ^ left) & right,
                 left & (full ^ right), left & right)
        for gate in range(16):
            yield sum(cell for index, cell in enumerate(cells) if gate & (1 << index))


def bitwise_circuits(n):
    wires = input_tables(n)
    zero = set(wires)
    one = zero | set(bitwise_outputs(wires, wires[1]))
    two = one.copy()
    for extra in one - zero:
        two.update(bitwise_outputs((*wires, extra), wires[1]))
    return zero, one, two


def scalar_circuits(n):
    rows = tuple(product((0, 1), repeat=n))
    vectors = [(0,) * len(rows), (1,) * len(rows), *zip(*rows)]

    def gates(wires):
        for left, right in product(wires, repeat=2):
            for gate in product((0, 1), repeat=4):
                yield tuple(gate[2 * a + b] for a, b in zip(left, right))

    def encode(tables):
        return {sum(bit << i for i, bit in enumerate(table)) for table in tables}

    first = set(gates(vectors))
    second = set(first)
    for extra in first:
        second.update(gates([*vectors, extra]))
    return encode(vectors), encode(first), encode(second)


def evaluate(n):
    bounds = bitwise_circuits(n)
    if bounds != scalar_circuits(n):
        raise RuntimeError(f"Two enumerators disagree for n={n}")

    at_most_one, at_most_two = bounds[1], bounds[2]
    rows = 1 << n
    full = (1 << rows) - 1

    def render(value):
        return "".join(str((value >> row) & 1) for row in range(rows))

    counts = Counter()
    witness = None
    for table in product("01?", repeat=rows):
        care = sum(1 << row for row, bit in enumerate(table) if bit != "?")
        ones = sum(1 << row for row, bit in enumerate(table) if bit == "1")
        completions = [value for value in at_most_one if value & care == ones]
        if not completions:
            continue
        counts["partial_yes"] += 1
        zero_fill, one_fill = ones, ones | (full ^ care)
        zero_no, one_no = zero_fill not in at_most_two, one_fill not in at_most_two
        counts["zero_fill_no"] += zero_no
        counts["one_fill_no"] += one_no
        counts["both_fill_no"] += zero_no and one_no
        if zero_no and one_no and witness is None:
            witness = ("".join(table), render(min(completions)),
                       render(zero_fill), render(one_fill))
    print(f"n={n} total_partial_tables={3 ** rows} "
          f"total_tables_at_most_0_1_2={tuple(map(len, bounds))}")
    print(" ".join(f"{key}={value}" for key, value in counts.items()))
    if witness:
        print("partial, small completion, zero fill, one fill:", *witness)
    return counts, witness


if __name__ == "__main__":
    two_inputs, _ = evaluate(2)
    three_inputs, first_witness = evaluate(3)
    if two_inputs["both_fill_no"] or not three_inputs["both_fill_no"] or not first_witness:
        raise SystemExit("Expected two-input control and three-input counterexample")
    rows = tuple(product((0, 1), repeat=3))
    expressions = (
        "".join(str(a ^ b) for a, b, _ in rows),
        "".join(str((a ^ b) & (1 ^ (a & c))) for a, b, c in rows),
        "".join(str((a ^ b) | (a & c)) for a, b, c in rows),
    )
    if first_witness[1:] != expressions:
        raise SystemExit("Worked circuit expressions disagree with the truth tables")
    partial = first_witness[0]
    for value in input_tables(3):
        if all(bit == "?" or int(bit) == ((value >> row) & 1)
               for row, bit in enumerate(partial)):
            raise SystemExit("Worked partial table has a zero-gate completion")
