"""Check short descriptors against all three-variable satisfiability relations."""

import argparse
import json
from collections import Counter
from itertools import product


ASSIGNMENTS = tuple(product((0, 1), repeat=3))
DESCRIPTORS = tuple(f"0{wire:02b}" for wire in range(4)) + tuple(
    f"1{table:04b}" for table in range(16)
)
CONTROL_RELATION = (1 << 1) | (1 << 2)
CONTROL_DESCRIPTOR = "10110"


def verify_cnf(allowed, descriptor, skip_clause):
    """Evaluate a single address circuit, then check the explicit clauses."""
    output = []
    for first, second in ((0, 0), (0, 1), (1, 0)):
        if descriptor[0] == "0":
            bit = (0, 1, first, second)[int(descriptor[1:], 2)]
        else:
            bit = int(descriptor[1 + 2 * first + second])
        output.append(bit)

    checks = 0
    for index, excluded in enumerate(ASSIGNMENTS):
        if (allowed >> index) & 1 or index == skip_clause:
            continue
        checks += 1
        if not any(bit != forbidden for bit, forbidden in zip(output, excluded)):
            return tuple(output), False, checks
    return tuple(output), True, checks


def verify_relation(allowed, descriptor):
    """Decode the assignment as a row number and look it up directly."""
    if len(descriptor) == 3:
        row = (0, 7, 1, 2)[int(descriptor, 2)]
    else:
        row = (int(descriptor, 2) & 0b1111) >> 1
    return ASSIGNMENTS[row], bool(allowed & (1 << row))


def run(plant_skip_clause):
    smallest = Counter()
    accepting = 0
    max_accepting_checks = 0
    max_rejecting_checks = 0
    control_rejected = False
    for allowed in range(1 << len(ASSIGNMENTS)):
        sizes = []
        for descriptor in DESCRIPTORS:
            control = (allowed, descriptor) == (CONTROL_RELATION, CONTROL_DESCRIPTOR)
            skip_clause = 3 if plant_skip_clause and control else None
            assignment, accepted, checks = verify_cnf(allowed, descriptor, skip_clause)
            expected_assignment, expected = verify_relation(allowed, descriptor)
            if (assignment, accepted) != (expected_assignment, expected):
                bits = "".join(map(str, assignment))
                raise SystemExit(
                    f"Verifier disagreement at relation {allowed:08b}, "
                    f"descriptor {descriptor}, assignment {bits}: "
                    f"clause verifier={accepted}, relation verifier={expected}"
                )
            if accepted:
                sizes.append(len(descriptor))
                max_accepting_checks = max(max_accepting_checks, checks)
            else:
                max_rejecting_checks = max(max_rejecting_checks, checks)
            if control:
                control_rejected = assignment == (0, 1, 1) and not accepted
        accepting += len(sizes)
        smallest[min(sizes) if sizes else "none"] += 1

    if not control_rejected:
        raise SystemExit("Control assignment 011 was not rejected")
    return {
        "relations": 1 << len(ASSIGNMENTS),
        "descriptors": len(DESCRIPTORS),
        "pairs_checked": (1 << len(ASSIGNMENTS)) * len(DESCRIPTORS),
        "accepted_pairs": accepting,
        "rejected_pairs": (1 << len(ASSIGNMENTS)) * len(DESCRIPTORS) - accepting,
        "unsatisfiable": smallest["none"],
        "smallest_3_bits": smallest[3],
        "smallest_5_bits": smallest[5],
        "max_clauses_checked_for_accept": max_accepting_checks,
        "max_clauses_checked_for_reject": max_rejecting_checks,
        "control_011_rejected": control_rejected,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-skip-clause", action="store_true")
    print(json.dumps(run(parser.parse_args().plant_skip_clause), indent=2))
