# Cycle 2 · Every fixed fill fails at three inputs

**Computation and failed attempt · 30 November 2026.**

[Cycle 1](cycle-01.md) tested two ways to fill the unknown rows of a partial Boolean truth table. This cycle tests every possible fixed fill. A fixed fill may assign different bits to different rows. Its bits are chosen independently of the partial table. On a known row the original bit takes precedence.

## Method

We use three inputs, eight rows in lexicographic input order, one output, free input and constant wires and the full fan-in-two basis $`B_2`$. For a partial table, YES means some completion has a circuit with at most one gate. A fixed fill gives a complete table. That table is NO if no circuit with at most two gates computes it. A complete table whose minimum is exactly two gates lies in the promise gap.

Two implementations independently enumerate the circuits. For the fill check, the first implementation projects each small completion onto every specified-row mask, deduplicates these projections and fills with bit operations. The second enumerates all $`3^8=6561`$ strings over $`\{0,1,?\}`$, tests specified rows directly and fills the strings row by row. The resulting counts and first witnesses match for every pattern.

## Result

All $`2^8=256`$ fixed patterns have a counterexample. There are 4,271 partial YES tables. Depending on the pattern, 1,032 to 1,808 of those tables become NO. Across patterns there are 375,656 pattern/table pairs with that failure. The constant fills each fail on 1,032 tables, matching Cycle 1.

For example, the fixed pattern **00111100** turns partial table **0001?001** into **00011001**. The same partial table admits the completion **00010001**, which is the AND of its second and third inputs. Neither enumerator finds a circuit of at most two gates for **00011001**. The [results table](fixed-fill-results.csv) records the count, a partial YES witness, a small completion and the induced NO table for every pattern.

These finite calculations rule out the entire family of fixed patterns at this input size and promise. A completion rule that works for this promise at every size must either respond to the partial instance or change how it encodes the table. The result gives no asymptotic circuit lower bound. The magnification theorem uses size thresholds that grow with the number of inputs, and this computation leaves their behavior open.

## Reproduce

Run from the repository root with Python 3.

~~~text
python -B check_fixed_fills.py
python -B check_fixed_fills.py --plant-fill-error
~~~

The first command writes the complete CSV to standard output. The second substitutes a false survivor for **00000000** in one implementation. The comparison detects it and exits with an error before writing the CSV. Two clean runs produced identical output.

No fixed fill survived to carry to four inputs. The next cycle takes the second direction from [Cycle 1](cycle-01.md).
