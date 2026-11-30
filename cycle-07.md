# Cycle 7 · Machine-checking the three-input fixed-fill result

We asked Lean to check a model of three-input circuits in which missing table entries are filled using a pattern chosen in advance. Lean confirmed that all 256 patterns have a counterexample, where a table that could be completed with at most one gate instead needs more than two after the fill. This is a machine-checked result about a finite model and leaves the real P versus NP problem open.

**Machine-checked finite computation · 30 November 2026.**

## The statement Lean checked

The file [FixedFills.lean](FixedFills.lean) models a truth table as an eight-bit number. A gate can use any of the 16 binary Boolean functions and take either available wire in either input slot, including the same wire twice. The free wires are the three inputs and the two constants.

For every eight-bit fill $`f`$, Lean checks that there is a partial table with a completion using at most one gate, while filling its missing entries with the corresponding bits of $`f`$ yields a complete table that no circuit of at most two gates computes. This is the existence claim from [Cycle 2](cycle-02.md). Cycle 2's counts of all failing partial tables per pattern are outside this statement.

Two partial tables from the Cycle 2 results suffice. Both leave only the last row unspecified, so the fill pattern's last bit selects the counterexample.

| Last fill bit | Partial table | Completion using at most one gate | Filled table needing more than two gates |
| ---: | --- | --- | --- |
| 0 | `0011111?` | `00111111` | `00111110` |
| 1 | `0011110?` | `00111100` | `00111101` |

Lean checks both small completions and all 256 choices of the fill pattern. It checks that the two filled tables are absent from an exhaustive circuit enumeration generated inside Lean. The output can be a free wire, come from a gate with only free inputs, or come from a second gate that uses the first gate. The check requires no CSV or external library.

## Reproduce

With Lean 4.8.0 on your path, run from the repository root.

~~~text
lean FixedFills.lean
~~~

The file uses kernel reduction with `decide`. The axiom report for `FixedFills.everyFixedFillFails` lists only Lean's built-in `propext`. It uses no added axioms.

For the negative control, add `0` to `hardTables` in a disposable copy and run the same Lean command on that copy. Zero is a free constant, and Lean rejects the assertion that every table on the list needs more than two gates.
