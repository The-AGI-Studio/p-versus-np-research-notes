# Cycle 8 · Two partial tables still defeat every fixed fill

We tested whether two four-input tables with the same missing entry could defeat any rule that fills it with a bit chosen in advance. In this model, the two tables defeat all 65,536 fixed fill patterns, and both methods found such a pair at every possible missing entry. This rules out a shortcut in the small model and leaves the real P versus NP problem open.

**Computation · 30 November 2026.**

## What was checked

Use the same full binary gate basis $`B_2`$, free input and constant wires, and one output as in [Cycle 2](cycle-02.md). The four-input table has 16 rows in lexicographic order. A partial table is YES if it has a completion using at most one gate. A complete filled table is NO if it takes more than two gates.

The bitwise implementation builds circuits from masks representing all rows at once, and toggles a row by exclusive OR. The scalar implementation uses ordered wire pairs, evaluates each row separately and reconstructs the filled string. They agreed on the exact sets of tables reachable with zero, at most one, and at most two gates and on every changed-row verdict. At three inputs the same code recovered the two witnesses from [Cycle 7](cycle-07.md).

| Four-input quantity | Count |
| --- | ---: |
| Complete tables with at most 0, 1, or 2 gates | 6, 70, 526 |
| One-row changes to the at-most-one-gate tables | 1,120 |
| Changes that require more than two gates | 1,120 |
| Witnesses for fill zero at each row | 35 |
| Witnesses for fill one at each row | 35 |

## Two explicit witnesses

To carry the three-input pair to four inputs, first duplicate each easy completion so it ignores the new first input. Retain the known value at the end of the first half and remove only the last entry of the second half.

| Last fill bit | Partial table | Small completion | Filled table requiring more than two gates |
| ---: | --- | --- | --- |
| 0 | `001111110011111?` | `0011111100111111` | `0011111100111110` |
| 1 | `001111000011110?` | `0011110000111100` | `0011110000111101` |

Only the last bit in the fixed pattern is used. Each of the two partial tables defeats $`2^{15}`$ patterns, so the pair covers all $`2^{16}`$. The larger census checks every possible missing row. It also checks every way to change one row of a table computable with at most one gate.

## Reproduce

~~~text
python -B check_four_input_fills.py
python -B check_four_input_fills.py --plant-wrong-size
~~~

Two clean runs agreed. The planted control marks the table with a single one at the last row as computable with at most two gates. The two implementations disagree in that case, and the script exits with an error.
