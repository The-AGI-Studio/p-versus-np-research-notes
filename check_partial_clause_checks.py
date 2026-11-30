"""Check whether a proper subset of clauses can miss one hidden violation."""

import argparse
import json


def violations(address_bits, hidden, plant_ignore_address):
    """Evaluate local clauses against a constant or address-exclusion witness."""
    def witness(label):
        return hidden is None or plant_ignore_address or label[2:] != hidden

    result = 0
    for index in range(1 << address_bits):
        address = f"{index:0{address_bits}b}"
        labels = (f"00{address}", f"01{address}", f"10{address}")
        if not any(witness(label) for label in labels):
            result |= 1 << index
    return result


def run(plant_ignore_address):
    results = []
    for address_bits in (1, 2, 3):
        clause_count = 1 << address_bits
        all_clauses = (1 << clause_count) - 1
        good = violations(address_bits, None, False)
        if good:
            raise SystemExit("The constant witness must satisfy every clause")
        bad = []
        for index in range(clause_count):
            address = f"{index:0{address_bits}b}"
            planted = plant_ignore_address and address_bits == 1 and index == 0
            observed = violations(address_bits, address, planted)
            expected = 1 << index
            if observed != expected:
                raise SystemExit(
                    f"Violation mask mismatch for address {address}: "
                    f"expected {expected:0{clause_count}b}, "
                    f"observed {observed:0{clause_count}b}"
                )
            bad.append(observed)

        pairs = 0
        for queried in range(all_clauses):
            good_transcript = good & queried
            equal_transcripts = sum((mask & queried) == good_transcript for mask in bad)
            expected_equal = clause_count - queried.bit_count()
            if equal_transcripts != expected_equal or not equal_transcripts:
                raise SystemExit(f"Unexpected transcript count for query mask {queried:b}")
            pairs += equal_transcripts
        if pairs != clause_count * (1 << (clause_count - 1)):
            raise SystemExit("Unexpected aggregate count")

        results.append({
            "address_bits": address_bits,
            "clauses": clause_count,
            "proper_query_sets": all_clauses,
            "nonempty_proper_query_sets": all_clauses - 1,
            "bad_witnesses_caught_by_full_scan": len(bad),
            "indistinguishable_query_witness_pairs": pairs,
        })
    return {
        "by_address_length": results,
        "proper_query_sets": sum(row["proper_query_sets"] for row in results),
        "nonempty_proper_query_sets": sum(row["nonempty_proper_query_sets"] for row in results),
        "indistinguishable_query_witness_pairs": sum(
            row["indistinguishable_query_witness_pairs"] for row in results
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-ignore-address", action="store_true")
    print(json.dumps(run(parser.parse_args().plant_ignore_address), indent=2))
