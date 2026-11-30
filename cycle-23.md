# Cycle 23 · Checking the adaptive lower bounds in Lean

We asked Lean to check the argument that rules out adaptive rules with too few probes. Lean accepted the general argument and checked two complete lower-bound certificates from the four-input model, then rejected a planted false claim. These results concern the supplied truth tables, and the general P versus NP question remains open.

**Machine-checked finite model and failed attempts · 30 November 2026.**

## What Lean checked

[AdaptiveObstructions.lean](AdaptiveObstructions.lean) describes a rule as a binary tree. At a stopping point it must choose a fill safe on every table still possible. The checker tries all permitted varying rows and looks for an answer that preserves an obstruction at a smaller budget. The theorem `rejectsWithinBudget` shows that every tree of depth at most $`d`$ fails if the checker accepts that budget. It also covers trees that repeat a probe or query a row whose answer is already known.

The replay stores earlier Boolean results along with Lean proofs of their values for the simple checker. It matches the full table list and the remaining depth before borrowing a stored result. Lean checks that the faster version has the same result as the simple version.

| Distances between missing rows | Supplied tables in the certificate | Depth ruled out |
| --- | ---: | ---: |
| 1, 2, 3 | 73 | 6 |
| 2, 2, 4 | 82 | 7 |

The checked lower-bound statements also apply to any larger family containing the displayed tables with the same safe-fill masks. [Cycle 22](cycle-22.md) verifies the six bounds numerically on the circuit inventory. The other four concrete checks, the circuit enumeration that assigns the safe-fill masks and the symmetry reduction all remain computational.

The direct six-case Lean run repeated the same states and was stopped. The six-case replay that stored earlier results was also stopped after several minutes. The two full lower bounds and both versions of the deletion control completed in isolation. The published file replays the accepted statements together.

## Reproduce

Run this from the repository root with Lean 4.8.0.

~~~text
lean AdaptiveObstructions.lean
~~~

The file prints `[propext, Quot.sound]` for `rejectsWithinBudget` and `rulesOutSupersets`, `[propext, Quot.sound, Classical.choice]` for `cachedBlocksCorrect`, and `[propext, Quot.sound, Classical.choice, Lean.ofReduceBool]` for `d123LowerBound`, `d224LowerBound` and `firstDeletionRejected`. The two concrete lower bounds trust Lean's compiler as well as its kernel because `native_decide` runs compiled code. This extra dependency appears as `Lean.ofReduceBool` and makes these results weaker evidence than kernel-only checks. The source declares no axioms.

The negative control removes the first table from the certificate for distances 2, 3, 3. Lean verifies that the checker then returns false. In a scratch copy, change the right-hand side of `firstDeletionRejected` from `false` to `true` and rerun the command. Lean rejects that variant.
