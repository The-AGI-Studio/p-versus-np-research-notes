"""Compare the two circuit enumerations with the labels behind Cycle 25."""
import argparse
import json

from check_kernel_traces import inputs, MISSING, CASES
from check_three_gate_fills import bitwise_three_gate_tables, scalar_three_gate_tables
from check_three_missing_probes import masked_word, packed_family, scalar_family


def run(first=False, plant=False):
    rows, examples, _, _, _ = inputs("123")
    missing = MISSING[CASES.index("123")]
    if len(examples) != 73 or len({word for word, _ in examples}) != 73:
        raise SystemExit("Expected the 73 distinct Cycle 25 tables")
    bitwise = bitwise_three_gate_tables()
    scalar = scalar_three_gate_tables()
    if bitwise != scalar:
        raise SystemExit("The bitwise and scalar circuit inventories disagree")
    packed = packed_family(bitwise[1], bitwise[2], missing)
    signatures = scalar_family(scalar[1], scalar[2], missing, rows)

    safe = 0
    selected = examples[:1] if first else examples
    for index, (word, supplied_mask) in enumerate(selected):
        if any(word & (1 << row) for row in missing) or not 0 < supplied_mask < 256:
            raise SystemExit(f"Invalid partial table or mask at index {index}")
        if plant and index == 0:
            supplied_mask ^= 1
        signature = masked_word(word, missing)
        first_mask = packed.get(word)
        second_fills = signatures.get(signature)
        if first_mask is None or second_fills is None:
            raise SystemExit(f"Table {word:#06x} lacks a two-gate completion")
        for fill in range(8):
            reported = bool(supplied_mask & (1 << fill))
            actual = bool(first_mask & (1 << fill))
            if actual != (fill in second_fills) or reported != actual:
                raise SystemExit(
                    f"Label mismatch for {signature}, fill {fill}: "
                    f"recorded={reported}, bitwise={actual}, scalar={fill in second_fills}"
                )
            safe += actual

    return {
        "missing_rows": missing,
        "gate_inventory_sizes_1_2_3": [len(tables) for tables in bitwise],
        "tables_checked": len(selected),
        "fill_labels_checked": len(selected) * 8,
        "safe": safe,
        "unsafe": len(selected) * 8 - safe,
        "first_table": masked_word(selected[0][0], missing),
        "first_safe_fill_codes": [fill for fill in range(8) if selected[0][1] & (1 << fill)],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", action="store_true", help="check the first table only")
    parser.add_argument("--plant", action="store_true", help="flip the first table's fill-zero label")
    args = parser.parse_args()
    print(json.dumps(run(args.first, args.plant), indent=2))
