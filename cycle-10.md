# Cycle 10 · Which one-row changes still need more than three gates?

We tested whether changing one entry in an easy four-input truth table still makes it hard when circuits get one more gate. In this model, some changes stayed within three gates, but two partial tables at the same missing entry still defeated all 65,536 fixed fill patterns. These results describe the small model and leave P versus NP open.

**Computation and failed attempt · 30 November 2026.**

## The larger gate budgets

We keep four inputs, free constant and input wires, one output, and all 16 binary Boolean gates in the basis $`B_2`$. This time a small completion uses at most two gates. A filled table must require more than three gates to count as a failed fill.

The bitwise implementation enumerates circuit histories and retains both earlier outputs as available wires when evaluating gate three. The scalar implementation collects the ordered wire pairs available after two gates and evaluates every Boolean gate on each pair row by row. Both include the circuits that output a free wire or stop early. They agreed on the complete truth-table sets and on each one-row change.

| Quantity | Count |
| --- | ---: |
| Complete tables at gate budgets zero, one, two, three | 6, 70, 526, 3,000 |
| Single-row changes to the 526 small completions | 8,416 |
| Changes that stay within three gates | 2,400 |
| Changes that require more than three gates | 6,016 |
| Hard changes for each fill bit at each row | 188 |

## Smallest change that stays within budget

Order cases by the input row and then by the original truth table in lexicographic order, with zero before one. The first case changes the all-zero table at input `0000` to `1000000000000000`. The result is a point indicator. It uses exactly three gates in the checked tables and has the explicit circuit $`\neg(a\lor b)\land\neg(c\lor d)`$. Cycle 8 found that every one-row change of a completion with at most one gate requires more than two gates. This point indicator is the first counterexample in the stated ordering to the stronger claim that every one-row change of a completion with at most two gates requires more than three gates.

## Why fixed fills still fail here

Both of these partial tables omit the first row. Their small completions are $`\neg a\land\neg(b\land c)`$ and $`\neg a\land(b\oplus c)`$, respectively. Each uses two gates because an arbitrary binary gate can incorporate a negation on an input or on its output.

| Fill bit at input `0000` | Partial table | Small completion | Filled table requiring more than three gates |
| ---: | --- | --- | --- |
| 0 | `?111110000000000` | `1111110000000000` | `0111110000000000` |
| 1 | `?011110000000000` | `0011110000000000` | `1011110000000000` |

Each witness defeats the $`2^{15}`$ patterns with its fill bit in the first row. Together the two defeat every pattern. At other rows the exact census also has witnesses for both fill bits.

## Reproduce

~~~text
python -B check_three_gate_fills.py
python -B check_three_gate_fills.py --plant-wrong-size
~~~

Two clean runs agreed. The planted control makes the bitwise implementation report the point indicator as requiring more than three gates. The scalar implementation still finds it within budget, so the script rejects the planted verdict.
