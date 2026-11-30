
# Cycle 19 · Checking the two-row policies in Lean

We asked Lean to check the fixed and adaptive rules from the four two-row experiments. Lean verified that each rule uses only known rows and gives a safe fill on every supplied partial table in this model. This checks the working rules for the finite families and leaves the general P versus NP question open.

**Machine-checked finite result · 30 November 2026.**

## What the file checks

[TwoMissingProbes.lean](TwoMissingProbes.lean) contains the four representative missing-row pairs from [Cycle 18](cycle-18.md), their packed partial tables and their four-bit masks of safe fill codes. Each representative comes with a fixed set of probe rows and a lookup on the observed bits, plus a separate adaptive tree.

| Distance between the missing rows | Supplied tables | Checked fixed probes | Checked adaptive tree depth |
| ---: | ---: | ---: | ---: |
| 1 | 482 | 9 | 7 |
| 2 | 514 | 10 | 7 |
| 3 | 526 | 9 | 8 |
| 4 | 526 | 11 | 8 |

The four certificate theorems verify the fixed set's size and the adaptive tree's exact structural depth, then verify every decision on the supplied examples. This checks both policies on each of the $`2{,}048`$ supplied tables across the four families. The adaptive tree is encoded in preorder. Tokens 0 through 3 return a fill. Higher tokens identify a probe row by subtracting four, followed by its zero and one subtrees. Lean checks that each tree decodes completely.

Lean also checks the general adversary implication for four fills. If no fill is common to all still-compatible tables, and every permitted probe has an answer that leaves a smaller obstruction, every tree in the budget fails. The actual obstructions at one probe below the optima, the fixed-set minimum counts, the classification of safe fills from the circuit inventories, and the symmetry reduction to all distances remain the two-implementation numerical results from Cycle 18.

## Reproduce

From the repository root, run this with Lean 4.8.0.

~~~text
lean TwoMissingProbes.lean
~~~

The file prints the exact axioms. The four certificate theorems and `firstExampleSafe` depend on `[propext, Quot.sound]`. The general theorem `obstructionRulesOut` depends on `[propext]`. The file introduces no axioms.

To reproduce the rejected variant, change the first token of `distanceOne` from 6 to 7 and rerun the same command. The first tree then reads row 3 instead of row 2 and returns an unsafe fill on the supplied partial with packed mask 88. Lean rejects `firstExampleSafe`.
