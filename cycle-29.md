# Cycle 29 · Checking the first circuit exclusion in Lean

We asked Lean to check every possible first- and second-gate output for the first unsafe fill. In this four-input model, Lean's kernel accepted the full exclusion and rejected the proposed exclusion of a fill with an explicit two-gate circuit. This checks one truth table at a fixed gate budget, and the general P versus NP question remains open.

**Kernel-checked finite model, computation and failed control · 30 November 2026.**

## What Lean checks

[Cycle 28](cycle-28.md) gives the completed word `0xa01c` for fill zero and `0xa05f` for fill seven. [The Lean source](ThreeGateExclusion.lean) uses the two constant wires, four input wires and all 16 binary operations. Each gate uses wires already available. It permits a free wire, either of the first two gates or the last gate to be the output. A circuit with fewer gates can put unused zero gates in the spare slots.

The checker groups first-gate choices that have the same output table. For each distinct first table it enumerates the second tables that can be reached with that wire available. A last gate must assign the same output bit to all rows with the same ordered pair of input bits. Lean checks that the target disagrees on at least one such group for every allowed pair of input wires. It also checks that the target already differs from each earlier wire.

The order of the gates matters. A separate numerical check finds two compatible states containing `0xff3c` and two containing `0xa05f`, with no state containing both. Their AND is the target `0xa01c`. Combining arbitrary entries from the two-gate inventory would therefore give a false positive.

Lean accepted `firstUnsafeFill`, the statement that the completed word has no circuit with at most $`3`$ gates in this model. The replay covers all 70 distinct first-gate outputs and checks the corresponding second-gate choices in the kernel. The complete run took 616 seconds on this machine and reached no kernel limit at this size. The two-gate witness for `0xa05f` is accepted as `plantedCircuit`.

The exact dependencies are `[propext, Quot.sound, Classical.choice]` for `firstUnsafeFill` and the general soundness theorem `checkSound`. The concrete checks `exclusionChecked`, `prefixChecked` and `orderedFirstOutputs` each depend on `[propext]`. The witness `plantedCircuit` depends on `[propext, Quot.sound]`. The source adds no axioms, and the audited declarations have no compiler-trust dependency.

The Python count of 6,100 states and the count of 390,400 ordered-pair occurrences remain numerical. So do the other 441 unsafe labels behind [Cycle 25](cycle-25.md) and the symmetry classification. The theorem refers to the stated straight-line circuit model. The correspondence to the earlier list-based circuit evaluator is given by the gate definitions and the padding argument.

## Reproduce

From the repository root with Lean 4.8.0 on the path, run [the replay script](check_three_gate_exclusion.py).

~~~text
python -B check_three_gate_exclusion.py --lean
~~~

Add `--plant` to try excluding the two-gate control. Lean rejects the proposed check for a first output that occurs in that circuit.
