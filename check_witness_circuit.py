"""Recover a violated clause from a circuit and compare with a full scan."""

import argparse
import json


def witness_circuit(width, hidden):
    if hidden is None:
        return ("constant", True)
    literals = tuple(("literal", bit, bool(hidden & (1 << bit))) for bit in range(width))
    return ("not", ("and", *literals))


def evaluate(circuit, label):
    operator, *inputs = circuit
    if operator == "constant":
        return inputs[0]
    if operator == "literal":
        bit, value = inputs
        return bool(label & (1 << bit)) == value
    if operator == "and":
        return all(evaluate(child, label) for child in inputs)
    if operator == "not":
        return not evaluate(inputs[0], label)
    raise ValueError(f"Unknown gate {operator}")


def clause_violated(circuit, width, address):
    return not any(evaluate(circuit, (prefix << width) | address) for prefix in (0, 1, 2))


def structural_address(circuit, width):
    """An address making every literal in the negated conjunction true."""
    if circuit == ("constant", True):
        return None, 1
    if circuit[0] != "not" or len(circuit) != 2 or circuit[1][0] != "and":
        raise ValueError("Expected a constant or a negated conjunction of address literals")
    required = {}
    for operator, bit, value in circuit[1][1:]:
        if operator != "literal" or not 0 <= bit < width:
            raise ValueError("Expected a literal on an address bit")
        if bit in required:
            raise ValueError("Expected one literal per address bit")
        required[bit] = value
    if len(required) != width:
        raise ValueError("Expected one literal per address bit")
    address = sum((1 << bit) for bit, value in required.items() if value)
    return address, len(circuit[1]) + 1


def run(plant_wrong_address):
    counts = {
        "good_witnesses": 0,
        "bad_witnesses": 0,
        "agreements": 0,
        "full_scan_clause_checks": 0,
        "structural_method_clause_checks": 0,
        "max_structure_nodes_inspected": 0,
    }
    for width in (1, 2, 3):
        addresses = range(1 << width)
        for hidden in (None, *addresses):
            circuit = witness_circuit(width, hidden)
            expected = [address for address in addresses if clause_violated(circuit, width, address)]
            actual, inspected = structural_address(circuit, width)
            if plant_wrong_address and width == 1 and hidden == 0:
                actual = 1
            actual_addresses = [] if actual is None else [actual]
            if actual_addresses != expected:
                raise SystemExit(
                    f"Address disagreement at width {width}, hidden {hidden}: "
                    f"circuit inspection {actual_addresses}, scan {expected}"
                )
            if actual is not None and not clause_violated(circuit, width, actual):
                raise SystemExit(f"Recovered address {actual} does not violate its clause")
            counts["good_witnesses" if hidden is None else "bad_witnesses"] += 1
            counts["agreements"] += 1
            counts["full_scan_clause_checks"] += len(addresses)
            counts["structural_method_clause_checks"] += int(actual is not None)
            counts["max_structure_nodes_inspected"] = max(
                counts["max_structure_nodes_inspected"], inspected
            )
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant-wrong-address", action="store_true")
    print(json.dumps(run(parser.parse_args().plant_wrong_address), indent=2))
