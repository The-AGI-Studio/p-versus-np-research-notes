# Reproduce the finite calculations

Start in the repository root with Python 3. These commands use the standard library. The reports give the gate model, data and expected errors for changed examples.

| Calculation | Command | Expected result |
| --- | --- | --- |
| A four-variable lower bound by input splits | `python -B check_four_variable_gate_bound.py` | Four essential variables and seven splits with three distinct columns. Add `--three-gate-example` to see the same test reject a table that has a three-gate formula. [Argument and table](../four-variable-three-gate-lower-bound.md) |
| Constant fills at three inputs | `python -B check_completions.py` | 4,271 partial tables with a one-gate completion, including 204 whose two constant fills both exceed the two-gate bound. [Calculation](../cycle-01.md) |
| A shared three-gate inventory | `python -B check_shared_circuit_inventory.py` | 70 first outputs, 6,100 compatible states, 6,877 canonical pairs and 3,000 marked words. [Inventory and comparison](../cycle-30.md) |

For checks of exact Lean statements, see the [formal verification guide](../formal-proofs/README.md). When reporting a discrepancy, give the exact Git revision, the numbered statement or table row, and the expected and observed values.
