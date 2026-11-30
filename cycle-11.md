# Cycle 11 · Checking the first surviving change and the fixed-fill pair

We asked Lean to check the smallest surviving one-row change and the two partial tables that defeat every fixed fill. In this four-input model, the first change needs exactly three gates and the two filled witness tables each need more than three. The machine check settles these questions for the model and leaves P versus NP open.

**Machine-checked finite result · 30 November 2026.**

## The finite statement

[ThreeGateFills.lean](ThreeGateFills.lean) uses a 16-bit number for a truth table, with the row for input `0000` in its low bit. All 16 binary operations are available, and inputs and constants are free. A potential output gate can produce a target precisely when the target gives the same answer on any two rows where both gate inputs agree.

The checker covers a circuit that stops early, two independent earlier gates feeding gate three, and a second gate that uses the first gate. In the last case the output can still use the first gate or a free wire along with the second gate. When a gate takes the same wire twice, it acts as a unary operation. In this basis that operation can be absorbed into an earlier gate or obtained by ignoring a free wire. This accounts for repeated inputs and both input orders.

Lean checks that changing the first row of the zero table produces a table outside the two-gate budget and within the three-gate budget. It also checks the explicit two-NOR-then-AND circuit. For each fill bit it checks that the corresponding [Cycle 10](cycle-10.md) completion is within two gates and the filled table is outside three. All $`2^{16}`$ fixed patterns are covered because the first row is the only one missing. The inventory and the 8,416-case census remain the separate exact Python calculations.

## Why the size limit matters

P versus NP asks whether every efficiently checkable decision problem has an algorithm whose running time stays within a polynomial bound as input size grows without limit. This experiment fixes both the number of inputs and the circuit budgets. It also restricts the filling rule to a pattern chosen in advance. A rule that reads the specified entries can choose different completions for different tables. To connect a result of this kind to the asymptotic question, one would need an argument for growing input sizes and gate budgets and a link to arbitrary efficient algorithms. The small example supplies neither link by itself.

## Reproduce

With Lean 4.8.0 on your path, run from the repository root.

~~~text
lean ThreeGateFills.lean
~~~

Both reported declarations depend only on Lean's built-in `propext`. The file uses kernel `decide` and adds no axioms.

For the negative control, replace the definition of `changeFirstFromZero` with `0` in a disposable copy. This substitutes a free table for one claimed to require three gates. Lean rejects the altered statement.
