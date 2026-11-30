
# Cycle 13 · Checking why one row is insufficient

We asked Lean whether a rule can read one known row and always choose a safe fill for the missing row. Lean checked that, in this four-input model, every such rule has a counterexample within the tested gate budgets. The result rules out this shortcut for the model and leaves the general P versus NP question open.

**Machine-checked finite result · 30 November 2026.**

## What Lean checks

[OneProbeFills.lean](OneProbeFills.lean) uses the full binary gate basis $`B_2`$ with free inputs and constants. A four-input truth table is encoded with row 0000 in its lowest bit. The theorem `noFixedOneRowRule` takes any one of the 15 known rows and any function from a single observed bit to a fill bit. It gives a table with a completion within two gates whose chosen fill lies outside three gates. The observed bit is taken from a row other than the missing row, so taking it from a completion gives the same answer as reading the partial table.

| Partial table, lowest row first | Completion within two gates | Opposite fill exceeds three gates |
| --- | --- | --- |
| `?111110000000000` | `1111110000000000` | `0111110000000000` |
| `?011110000000000` | `0011110000000000` | `1011110000000000` |
| `?101101000000000` | `0101101000000000` | `1101101000000000` |

Lean checks the circuit facts for those three pairs separately. It then checks that at each possible probe row the first partial and one of the other two display the same bit. The last step considers either output of the proposed rule. One of the matching pair has the opposite safe fill, giving the counterexample. The circuit predicates use the same model as [Cycle 11](cycle-11.md), with earlier gates allowed to feed more than one later gate. The counts of admissible tables and failures for each of the 60 rules come from the separate [Cycle 12](cycle-12.md) computation.

## Reproduce

From a clean checkout, run this with Lean 4.8.0.

~~~text
lean OneProbeFills.lean
~~~

The file prints the axiom dependencies. Both `observedBitsAgree` and `noFixedOneRowRule` depend only on Lean's built-in `propext`. The file introduces no axioms.

For the failing control, change `then 90 else 60` to `then 60 else 60` in `zeroWitness`. The first probe then reads different bits from the proposed pair, and Lean rejects the row-agreement check. The circuit computations are unnecessary for this control, which can stop after the agreement declaration.

There are 16 rows in these tables and only one missing entry. The checked rules see at most one bit and are required to preserve a small circuit budget after filling that entry. The asymptotic question allows arbitrary input sizes and algorithms for choosing a completion. A finite counterexample to a local fill rule leaves that broader question open.
