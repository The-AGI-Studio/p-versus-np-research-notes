
# Cycle 17 · Checking the seven-probe adaptive tree in Lean

We asked Lean to check the decision tree that reads up to seven rows in the four-input model. Lean verified that it chooses the required fill on every table in the two supplied classes and that one of those tables actually takes seven probes. This checks a working rule for those finite tables and leaves the general P versus NP question open.

**Machine-checked finite result · 30 November 2026.**

## What Lean checks

[AdaptiveProbes.lean](AdaptiveProbes.lean) contains the exact tree from [Cycle 16](cycle-16.md) and both 188-table classes. A node reads one of the fifteen known rows and goes to one of two children. A leaf returns the missing bit. The file represents each row as a finite index and computes the maximum path length from the tree itself.

The theorem `sevenProbeTreeWorks` says that this tree has depth $`7`$ and returns zero on the entire class requiring zero and one on the entire class requiring one. The theorem `sevenProbesOccur` checks a specific table in the second class whose path reaches that depth. The other 150 admissible tables permit either fill according to the numerical circuit classification.

The file also checks the general reasoning used by the lower-bound search. If, whatever row is offered, an adversary can respond with a bit that leaves an obstruction within the smaller budget, then every tree within the original budget fails. This is a general implication. Applying it to rule out six probes for these exact lists remains the exhaustive two-implementation Python calculation from Cycle 16. The original circuit classifications, the count of 526 admissible tables and the probe-count distribution also remain Python results.

## Reproduce

From the repository root, run this with Lean 4.8.0.

~~~text
lean AdaptiveProbes.lean
~~~

Lean prints `[propext, Quot.sound]` for `sevenProbeTreeWorks` and `sevenProbesOccur`. It prints `[propext]` for `firstLabelKeepsZero` and `obstructionRulesOut`. The file introduces no axioms.

For the failing control, swap `zeroChild` and `oneChild` in `sevenProbeTree` and rerun the same command. The changed tree chooses one on a table that requires zero, so Lean rejects `firstLabelKeepsZero`.
