
# Cycle 12 · Can reading one row save the fill rule?

We tested whether reading one known row lets a rule fill the missing entry in a small truth table without making the table too hard for its circuit budget. In this four-input model, two independent implementations agreed that all 60 one-row rules fail. This rules out the one-row shortcut for these tables and leaves the general P versus NP question open.

**Computation and failed attempt · 30 November 2026.**

## The test

Use the full binary gate basis $`B_2`$ with free input and constant wires and one output, as in [Cycle 10](cycle-10.md). The only missing row is 0000. A partial table is admissible if it has some completion using at most two gates. A chosen fill is safe if its complete table uses at most three gates. The rule chooses a known row in advance and decides what to fill using the bit it reads there. There are fifteen known rows and four possible functions of one bit, for $`15 \times 4 = 60`$ rules.

One implementation uses packed bit masks both to enumerate circuits and to test the rules. The other evaluates ordered gate inputs row by row, then tests the rules by looking up completed strings. They compared exact circuit inventories, safe-fill classifications and failing tables for every rule.

| What was counted | Count |
| --- | ---: |
| Complete tables within two gates | 526 |
| Complete tables within three gates | 3,000 |
| Distinct admissible partial tables | 526 |
| Admissible partials where either fill is safe | 150 |
| Admissible partials where only zero is safe | 188 |
| Admissible partials where only one is safe | 188 |
| Admissible partials where neither fill is safe | 0 |
| Rules with a failing table | 60 of 60 |

## Why no fixed row works

The table shows rows in lexicographic input order, with the missing row first. In each pair, both partials give the same answer at the indicated probes and require opposite fills. Every listed partial has a completion within two gates.

| Only zero is safe | Only one is safe | Probe rows where this pair suffices |
| --- | --- | --- |
| `?011110000000000` | `?111110000000000` | 2 through 15 |
| `?101101000000000` | `?111110000000000` | 1 |

For any fixed probe, the rule sees the same bit on one of these pairs. It must choose the same fill for both, so at least one fill exceeds three gates. This argument covers any deterministic function of the observed bit. A rule that can see more of the table falls outside this test.

## Reproduce

Run [check_one_probe_fills.py](check_one_probe_fills.py) from the repository root.

~~~text
python -B check_one_probe_fills.py
python -B check_one_probe_fills.py --plant-bad-verdict
~~~

The second command deliberately deletes a true failure from one implementation's results. The comparison rejects it at probe row 1 for the constant-zero rule.
