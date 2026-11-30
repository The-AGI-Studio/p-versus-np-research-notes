# Cycle 30 · Building a shared circuit inventory

We tested whether the same list of possible circuit outputs could be used for every fill. In this four-input model, the shared calculation gave 3,000 output tables from 6,877 reachable wire pairs, and the Lean pilot rejected a missing pair. The inventory concerns this small gate budget, and the general P versus NP question remains open.

**Finite computation, kernel pilot and failed control · 30 November 2026.**

## Share the work across fills

[Cycle 29](cycle-29.md) checked a single unsafe fill by following every pair of available wires. The same pair can occur in many states. We followed all 70 distinct first-gate outputs and 6,100 compatible first- and second-gate states, and recorded every unordered pair of wires available together, including pairs that use one wire twice. Grouping the $`390{,}400`$ ordered pair occurrences this way gives 6,877 distinct pairs.

For each pair we applied all 16 binary operations to produce an output table. The set of 3,000 outputs agrees exactly with both the packed-bit and the scalar-row enumerations in [Cycle 10](cycle-10.md). [The saved inventory](shared-inventory-30.json) lists the pairs and the output words once. The two wires in every pair come from a common state, so a second gate always has access to the first wire it actually used.

## Test what Lean can check

[The verifier](SharedCircuitInventory.lean) checks that every pair in a given state is present in a balanced search tree and that the gate outputs from a listed pair are marked in the shared inventory. The pilot checks the state in which both earlier gates output zero. It also checks all gate outputs from the pair of zero wires. The clean pilot took 29.4 seconds on this machine and each declaration printed exactly `[propext]`. Deleting that pair makes the state check fail with the same available wires and output inventory.

The counts and agreement of the full inventory are numerical here. The Lean pilot covers one state and one pair's outputs. The next cycle checks full coverage and uses the shared inventory to classify the recorded unsafe fills.

## Reproduce

Run [the checker](check_shared_circuit_inventory.py) from the repository root. The first command compares the saved inventory with the regenerated circuits. With Lean 4.8.0 on the path, the next commands run the kernel pilot and its failing control.

~~~text
python -B check_shared_circuit_inventory.py
python -B check_shared_circuit_inventory.py --lean --pilot
python -B check_shared_circuit_inventory.py --lean --pilot --missing-pair
~~~
