# Cycle 31 · Checking all unsafe fills against one inventory

We asked Lean to check whether one circuit inventory covers every way to build a table with three gates or fewer. In this four-input model, compiler-backed checks accepted the full coverage, and the kernel checked that all 442 unsafe fills are absent from the inventory. The result applies to these tables and this gate budget, and the general P versus NP question remains open.

**Machine-checked finite model and failed controls · 30 November 2026.**

## Why a missing entry rules out a circuit

The [Cycle 30 inventory](shared-inventory-30.json) contains 6,877 pairs of wires that can be available together and 3,000 marked output tables. The Lean replay first checks pair coverage in every compatible first- and second-gate state. It also checks that all available earlier wires are marked. The replay then checks that applying any of the 16 operations to either orientation of a listed pair always gives a marked output. These two checks use compiler-backed evaluation.

The general Lean theorem `circuitOutputMarked` turns those checks into an implication for any legal circuit in the padded straight-line model from [Cycle 29](cycle-29.md). The shared inventory only needs to contain every possible output for this implication. The reverse statement that every marked word is reachable remains the numerical census. The correspondence of the padded model to the earlier variable-length evaluator and the symmetry classification also remain outside this check.

## Reuse the inventory for the recorded labels

[Cycle 26](cycle-26.md) compared all 584 recorded labels for 73 partial tables. The Lean replay extracts the 442 unsafe labels from those same records. If its input table has packed word `w` and the fill code is $`f`$, the replay completes rows 0, 1 and 6 using those three bits of the code. The kernel checks that every resulting word is unmarked, and Lean combines this with the coverage implication to rule out a legal three-gate circuit for each recorded label.

The negative control asks Lean to exclude fill seven of the first table. The kernel rejects that assertion because the inventory contains the output of the explicit two-gate circuit from Cycle 29.

## Axiom audit

The full replay completed in 58.3 seconds on this machine. Lean printed these exact dependencies:

| Declarations | Dependencies |
| --- | --- |
| `circuitOutputMarked`, `excludeLabels` | `[propext, Quot.sound, Classical.choice]` |
| `reachabilityCheck`, `imageCheck` | `[propext, Lean.ofReduceBool]` |
| `everyOutputMarked`, `recordedExclusions` | `[propext, Quot.sound, Classical.choice, Lean.ofReduceBool]` |
| `negativeCount`, `recordedAbsences` | `[propext]` |

The source adds no axioms. The final exclusion theorem depends on Lean's compiler as well as its kernel through `Lean.ofReduceBool`. Cycle 29 remains a kernel-only check for the first unsafe fill.

## Reproduce

With Lean 4.8.0 on the path, run [the replay script](check_shared_circuit_inventory.py) from the repository root.

~~~text
python -B check_shared_circuit_inventory.py --lean
~~~

Add `--bad-label` to run the false-label control. Add `--pilot --missing-pair` to replay the Cycle 30 missing-pair control.
