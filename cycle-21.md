# Cycle 21 · Checking the three-row probe results in Lean

We asked Lean to check the rules for filling three missing entries, and to check why fewer fixed probes cannot work. The lane's run accepted all twelve supplied rules and the table-pair certificates for the six arrangements in this four-input model. These are finite results for the supplied tables, and the general P versus NP question remains open.

**Machine-checked finite model and failed attempt · 30 November 2026.**

The lane reports that Lean 4.8.0 accepted the supplied policies and fixed lower-bound certificates. The Python counts reproduced independently. The independent reviewer replayed `ThreeMissingProbes.lean` unchanged with exit code 0. The replay reported thirteen declarations depending on `[propext, Quot.sound]` and one depending on `[propext]`. The reviewer’s separate replay changed the first decision tree's leaf from fill 0 to fill 6. Lean rejected it with exit code 1.

## What Lean checks

[ThreeMissingProbes.lean](ThreeMissingProbes.lean) checks one fixed lookup and one adaptive decision tree for each representative in [Cycle 20](cycle-20.md). It checks that the rules read known rows, that the counts and tree depths match the table below, and that each rule returns a safe fill on every supplied partial table. The tables carry eight-bit safety masks. Bit number $`f`$ is set when fill code number `f` is allowed.

| Pairwise distances | Supplied tables | Checked fixed probes | Checked adaptive tree depth | Opposing pairs used for fixed lower bound |
| --- | ---: | ---: | ---: | ---: |
| 1, 1, 2 | 438 | 9 | 7 | 12 |
| 1, 2, 3 | 470 | 10 | 7 | 11 |
| 1, 3, 4 | 482 | 10 | 8 | 10 |
| 2, 2, 2 | 494 | 10 | 8 | 16 |
| 2, 2, 4 | 502 | 12 | 8 | 15 |
| 2, 3, 3 | 514 | 10 | 8 | 10 |

For the fixed lower bounds, a pair of supplied partials with disjoint safe-fill sets defeats any fixed rule that sees the same bits on both. Lean checks conflict and membership for all 74 pairs. It also checks that every fixed selection of exactly one fewer row than the reported minimum, in increasing row order, leaves at least one pair indistinguishable. There are 4,225 such selections across the six cases. A fixed rule with even fewer rows could read additional known rows and ignore the extra answers, so the failed budget also rules out every smaller one.

For adaptive rules, Lean checks the general adversary argument. A state blocks a leaf if each of the eight fills fails on some still-compatible table. It blocks another probe if every allowed row has an answer that preserves an obstruction at the smaller budget. The concrete adaptive lower bounds, the circuit classification that supplies the masks, and the classification of all missing triples by symmetry are still the two-implementation computations in Cycle 20.

## Reproduce

From the repository root, run this with Lean 4.8.0.

~~~text
lean ThreeMissingProbes.lean
~~~

The six policy theorems, six fixed lower-bound theorems and the sample theorem `plantedCaseSafe` depend on `[propext, Quot.sound]`. The general `obstructionRulesOut` theorem depends on `[propext]`. The file introduces no axioms.

In a scratch copy, change the sixth token in `d112`'s `tokens` from 0 to 6 and rerun the command. It changes the first leaf to an unsafe fill for packed table 256. Lean rejects `plantedCaseSafe`.

As a separate control, change the conclusion of `d134FixedLower` to `FixedLowerBound {d134 with conflicts := d134.conflicts.drop 1}` and keep the same proof body. Lean rejects the check after removing that opposing pair.
