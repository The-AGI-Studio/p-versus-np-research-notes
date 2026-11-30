# Cycle 27 · Checking the safe fills by building their circuits

We asked Lean to check a small circuit for every fill labelled safe behind the six-probe bound. In this four-input model, Lean's kernel accepted all 142 safe fills and rejected a deliberately wrong circuit. This checks that those fills can be built, and the general P versus NP question remains open.

**Kernel-checked finite model, computation and failed control · 30 November 2026.**

## What Lean checks

[Cycle 26](cycle-26.md) reproduced all 584 classifications by two circuit enumerations. Here each of the 73 partial tables has one circuit with at most two gates that agrees on every known row. Each of the 142 safe labels has a circuit with at most three gates that matches the entire completed table. The script reads the same labels as [Cycle 25](cycle-25.md) and supplies those circuits to Lean.

[The Lean verifier](SafeFillWitnesses.lean) evaluates all 16 input rows of each circuit. It starts with two constant wires and the four inputs. Each gate can use already available wires and a truth table for any of the 16 binary Boolean operations. A circuit can output any available wire. For a fill code $`f`$, its first, second and third bits go to rows 0, 1 and 6 respectively.

The kernel accepted `tablesAdmissible` and `positiveLabels`, with dependencies exactly `[propext, Quot.sound]`. It accepted the concrete replay `checkedCases` and the count theorem `coverageCounts`, each with exactly `[propext]`. The source adds no axioms and the audited results do not depend on Lean's compiler.

The 442 unsafe labels still come from the two exhaustive computations in Cycle 26. An explicit circuit establishes a positive label. Establishing a negative label in Lean would require checking that every circuit within the budget fails. The symmetry classification also remains a finite computation.

## Reproduce

From the repository root with Lean 4.8.0 on the path, run [the replay script](check_safe_fill_witnesses.py).

~~~text
python -B check_safe_fill_witnesses.py
~~~

The pilot runs with `--first`. For the failing control, run the same command with `--plant`. That flag selects the first table, substitutes the zero-output circuit for its first safe fill, and Lean rejects the resulting case.
