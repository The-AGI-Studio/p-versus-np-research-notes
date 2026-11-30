"""Generate and verify adaptive-depth obstructions in the four-input model."""

import argparse
from functools import lru_cache
import json
from pathlib import Path

from check_three_gate_fills import bitwise_three_gate_tables
from check_three_missing_probes import ALL_ROWS, REPRESENTATIVES, packed_family


FILL_COUNT = 8
LOSING_BUDGETS = (6, 6, 7, 7, 7, 7)
CERTIFICATES = Path(__file__).with_name("adaptive-obstructions.json")


def rows_for(missing):
    return tuple(row for row in ALL_ROWS if row not in missing)


def generate_core(family, rows, budget):
    # Use one bit per complete entry of the partial-table family. Keep the
    # circuit labels fixed while trying to discard examples.
    items = tuple(family.items())
    state = (1 << len(items)) - 1
    ones = tuple(
        sum(1 << i for i, (table, _) in enumerate(items) if table & (1 << row))
        for row in rows
    )
    safe = tuple(
        sum(1 << i for i, (_, mask) in enumerate(items) if mask & (1 << fill))
        for fill in range(FILL_COUNT)
    )

    @lru_cache(maxsize=120_000)
    def loses(active, remaining):
        if any(active & candidates == active for candidates in safe):
            return False
        if not remaining:
            return True
        for column in ones:
            right = active & column
            left = active ^ right
            if left and right and not (loses(left, remaining - 1) or loses(right, remaining - 1)):
                return False
        return True

    if not loses(state, budget):
        raise SystemExit("The supplied budget has no obstruction")
    for i in range(len(items)):
        smaller = state ^ (1 << i)
        if loses(smaller, budget):
            state = smaller
    loses.cache_clear()
    return [[table, mask] for i, (table, mask) in enumerate(items) if state & (1 << i)]


def reachability_check(examples, rows, budget, check_deletions):
    # Independently implement the verifier on tuples of row strings and
    # literal label intersections. Constant queries can only waste a probe.
    words = tuple("".join(str((table >> row) & 1) for row in rows) for table, _ in examples)
    labels = tuple(mask for _, mask in examples)

    @lru_cache(maxsize=120_000)
    def losing(indices, remaining):
        common = (1 << FILL_COUNT) - 1
        for i in indices:
            common &= labels[i]
            if not common:
                break
        if common:
            return False
        if not remaining:
            return True
        for position in range(len(rows)):
            zero, one = [], []
            for i in indices:
                (one if words[i][position] == "1" else zero).append(i)
            if zero and one and not (losing(tuple(one), remaining - 1) or
                                     losing(tuple(zero), remaining - 1)):
                return False
        return True

    indices = tuple(range(len(examples)))
    verdict = losing(indices, budget)
    checked_states = losing.cache_info().currsize
    rejected_deletions = sum(
        not losing(indices[:i] + indices[i + 1:], budget) for i in indices
    ) if verdict and check_deletions else 0
    losing.cache_clear()
    return verdict, checked_states, rejected_deletions


def verify_certificate(family, rows, budget, examples, *, check_deletions=False):
    if not examples:
        return False, 0, 0
    seen = set()
    for entry in examples:
        if (not isinstance(entry, list) or len(entry) != 2 or
                any(type(value) is not int for value in entry)):
            return False, 0, 0
        table, mask = entry
        if table in seen or family.get(table) != mask:
            return False, 0, 0
        seen.add(table)
    return reachability_check(examples, rows, budget, check_deletions)


def run(generate=False, check_minimal=False):
    inventory = bitwise_three_gate_tables()
    if generate:
        certificates = []
        for missing, budget in zip(REPRESENTATIVES, LOSING_BUDGETS):
            family = packed_family(*inventory[1:], missing)
            certificates.append({
                "missing_rows": list(missing),
                "budget": budget,
                "examples": generate_core(family, rows_for(missing), budget),
            })
        return certificates
    certificates = json.loads(CERTIFICATES.read_text(encoding="utf-8"))
    if len(certificates) != len(REPRESENTATIVES):
        raise SystemExit("Unexpected certificate count")
    results = []
    for missing, budget, data in zip(REPRESENTATIVES, LOSING_BUDGETS, certificates):
        if data["missing_rows"] != list(missing) or data["budget"] != budget:
            raise SystemExit(f"Wrong certificate header for missing rows {missing}")
        family = packed_family(*inventory[1:], missing)
        rows = rows_for(missing)
        examples = data["examples"]
        good, states, deletions = verify_certificate(
            family, rows, budget, examples, check_deletions=check_minimal
        )
        if not good:
            raise SystemExit(f"Rejected certificate for missing rows {missing}")
        # A genuine certificate is inclusion-minimal if every single deletion
        # allows a solution. Then a planted deletion must be rejected.
        if check_minimal and deletions != len(examples):
            raise SystemExit(f"A single deletion still certifies failure for {missing}")
        bad, bad_states, _ = verify_certificate(family, rows, budget, examples[1:])
        if bad or not bad_states:
            raise SystemExit(f"The planted deletion did not fail in the search for {missing}")
        # Reject a false label before running the game.
        first, label = examples[0]
        altered = [[first, label ^ 1], *examples[1:]]
        if verify_certificate(family, rows, budget, altered) != (False, 0, 0):
            raise SystemExit(f"Accepted a false label for missing rows {missing}")
        results.append({
            "missing_rows": missing,
            "losing_budget": budget,
            "full_family": len(family),
            "certificate_examples": len(examples),
            "checked_states": states,
            "planted_deletion_rejected": True,
            "first_deleted_table": first,
            "false_label_rejected": True,
            **({"single_deletions_rejected": deletions} if check_minimal else {}),
        })
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--generate", action="store_true", help="print newly generated certificates")
    mode.add_argument("--check-minimal", action="store_true", help="also check every one-table deletion")
    options = parser.parse_args()
    results = run(options.generate, options.check_minimal)
    if results and "examples" in results[0]:
        print("[\n" + ",\n".join("  " + json.dumps(case, separators=(",", ":")) for case in results) + "\n]")
    else:
        print(json.dumps(results, indent=2))
