# Cycle 9 · Machine-checking every one-row change at four inputs

We asked Lean to check what happens when one entry in an easy four-input truth table is changed. In this model, the checker confirmed that every such change takes a table computable with at most one gate beyond the two-gate budget, so two partial tables can defeat every fixed fill at any missing entry. This is a machine-checked result about a finite model and leaves the real P versus NP problem open.

**Machine-checked finite result · 30 November 2026.**

## What Lean checked

[FourInputFills.lean](FourInputFills.lean) uses four Boolean inputs and free input and constant wires. A gate is any function of two Boolean inputs. The circuit model includes every way the second gate can use the first gate or free wires. Lean checks that the normal form preserves the output for every wiring choice, including using the first gate twice.

The declaration `oneRowChangeExceedsTwo` applies to every small completion and every choice of the changed row. It covers all 1,120 changed-row cases tested in [Cycle 8](cycle-08.md). The declaration `everyFixedFillFailsAtEveryRow` uses the all-zero or all-one completion opposite the fill bit at the missing row. This checks the two-witness strategy for all 65,536 fills at each of the 16 possible missing rows. The separate inventory of 6, 70 and 526 reachable tables in Cycle 8 comes from the two Python enumerators.

## Why the check works

At most two gates can use at most three different input bits. Suppose such a circuit could compute the changed table. Let $`x`$ be a bit it ignores. The original circuit uses at most two input bits, so it ignores some bit $`y`$ distinct from $`x`$.

Start at the edited row $`r`$. Following the three other vertices of the square formed by flipping $`x`$ and $`y`$ forces the original circuit to give the same answer at $`r`$ and at the row obtained by flipping $`x`$. The proposed circuit also gives the same answer at those two rows. Since the circuits must agree at the unedited row and disagree at the edited one, this is impossible. Lean checks the square argument symbolically, with no imported circuit tables or census data.

## Reproduce

With Lean 4.8.0 on your path, run from the repository root.

~~~text
lean FourInputFills.lean
~~~

Lean's axiom audit reports no dependencies for the normalization check and both finite-model statements. To reproduce the negative control, make a disposable copy and remove the negation from `!base row` in `flipOnly`. A no-op leaves the original small circuit usable. Lean rejects the altered version.
