
# Cycle 16 · Choosing the next row from earlier answers

We tested whether the next row could be chosen after seeing the answers to earlier probes. In this four-input model, seven probes suffice in the worst case and six do not. The result shows a one-probe advantage over fixed rows in this model and leaves the general P versus NP question open.

**Computation and failed attempt · 30 November 2026.**

## The test

The only missing row is `0000`. As in [Cycle 14](cycle-14.md), admissible partial tables have a completion within two gates. A safe fill gives a complete table within three gates over the full binary basis $`B_2`$. The algorithm may choose any known row at each step using the answers so far. We count the most probes it might need on any admissible table.

A state consists of the two classes of compatible partial tables that require opposite fills. If only one class remains, choose the corresponding fill. If both remain, try each known row and split the state by the two possible answers. A budget works if some row leaves both resulting states solvable with one fewer probe. A row whose answer is constant over both classes can be skipped, since asking it gives the same state with a smaller probe budget.

One implementation computes which states can be solved, with sets packed into integers. The other stores the tables as strings and asks the inverse question: for every useful row, can an adversary supply an answer that leaves an unsolved state? They agree that six probes fail and seven suffice. Since a rule allowed fewer probes could also run within a six-probe budget, this covers every smaller budget.

| Exact count | Result |
| --- | ---: |
| Admissible partial tables | 526 |
| Tables requiring zero or requiring one | 188 in each class |
| Minimum worst-case fixed probes | 8 |
| Minimum worst-case adaptive probes | 7 |
| Internal nodes and leaves of one optimal tree | 59 and 60 |
| Tables using 5 probes in that tree | 208 |
| Tables using 6 probes in that tree | 274 |
| Tables using 7 probes in that tree | 44 |

The tree first reads row 1. Both evaluators reproduced its choices and probe counts on all 526 tables, with zero unsafe fills. The two possible fills were chosen 263 times each. The tree and the census together describe this small model. They leave larger tables and different circuit budgets open.

## Reproduce

Run [check_adaptive_probes.py](check_adaptive_probes.py) from the repository root. The clean command prints the tree and the verdicts. In the tree, each node gives the row, then the zero and one children. Leaf values −1 and −2 return zero and one respectively.

~~~text
python -B check_adaptive_probes.py
python -B check_adaptive_probes.py --plant-bad-tree
~~~

The second command swaps the root's two children. The checker detects an unsafe fill.
