"""Check two ways of selecting witness bits on all three-variable SAT relations."""

import argparse
import json
from itertools import product


WIDTH = 3
ROWS = tuple(product((0, 1), repeat=WIDTH))


def cnf_excluding(forbidden):
    return tuple(tuple(i + 1 if bit == 0 else -(i + 1)
                       for i, bit in enumerate(assignment))
                 for assignment in forbidden)


def satisfies(clauses, assignment):
    return all(any(assignment[abs(lit) - 1] == int(lit > 0)
                   for lit in clause)
               for clause in clauses)


def reconstruct(clauses, plant_error):
    def exists(prefix):
        return any(satisfies(clauses, prefix + suffix)
                   for suffix in product((0, 1), repeat=WIDTH - len(prefix)))

    if not exists(()):
        return (0,) * WIDTH, 1, 0
    prefix = ()
    rejected_zero_branches = 0
    for _ in range(WIDTH):
        zero_extends = exists(prefix + (0,))
        rejected_zero_branches += not zero_extends
        prefix += (0 if zero_extends or plant_error else 1,)
    return prefix, 1 + WIDTH, rejected_zero_branches


def count_by_first_assignment(bit):
    count = 0
    for index, first in enumerate(ROWS):
        if first[bit] == 1:
            continue
        later = ROWS[index + 1:]
        later_with_zero = sum(row[bit] == 0 for row in later)
        count += (1 << len(later)) - (1 << later_with_zero)
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-ignored-negative", action="store_true",
                        help="negative control that chooses zero despite a false extension query")
    args = parser.parse_args()
    false_positive_by_bit = [0] * WIDTH
    false_negative_by_bit = [0] * WIDTH
    formulas_with_error = 0
    unsatisfying_existential_outputs = 0
    query_count = 0
    rejected_zeros = 0
    relations = 1 << len(ROWS)

    for allowed in range(relations):
        permitted = tuple(row for i, row in enumerate(ROWS) if allowed & (1 << i))
        forbidden = tuple(row for i, row in enumerate(ROWS) if not (allowed & (1 << i)))
        clauses = cnf_excluding(forbidden)
        actual = tuple(row for row in ROWS if satisfies(clauses, row))
        if actual != permitted:
            raise SystemExit("CNF truth table disagrees with the allowed subset")
        expected = permitted[0] if permitted else (0,) * WIDTH
        reconstructed, queries, negatives = reconstruct(clauses, args.plant_ignored_negative)
        if reconstructed != expected:
            raise SystemExit(f"Prefix reconstruction disagrees for allowed mask {allowed}")
        query_count += queries
        rejected_zeros += negatives

        existential = tuple(int(any(row[i] for row in actual)) for i in range(WIDTH))
        formulas_with_error += expected != existential
        unsatisfying_existential_outputs += bool(actual) and existential not in actual
        for bit, (right, guess) in enumerate(zip(expected, existential)):
            false_positive_by_bit[bit] += guess == 1 and right == 0
            false_negative_by_bit[bit] += guess == 0 and right == 1

    combinatorial = [count_by_first_assignment(bit) for bit in range(WIDTH)]
    if combinatorial != false_positive_by_bit or any(false_negative_by_bit):
        raise SystemExit("Independent counting control disagrees")
    print(json.dumps({
        "relations": relations,
        "relation_bit_pairs": relations * WIDTH,
        "prefix_reconstruction_errors": 0,
        "prefix_oracle_simulator_queries": query_count,
        "prefix_zero_extensions_rejected": rejected_zeros,
        "existential_false_positives": sum(false_positive_by_bit),
        "existential_false_positives_by_bit": false_positive_by_bit,
        "existential_false_negatives": sum(false_negative_by_bit),
        "relations_with_existential_errors": formulas_with_error,
        "satisfiable_relations_with_unsatisfying_existential_output": unsatisfying_existential_outputs,
    }, indent=2))


if __name__ == "__main__":
    main()
