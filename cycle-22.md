# Cycle 22 · Smaller certificates for adaptive lower bounds

We tested whether a much smaller set of partial truth tables could still expose every rule that reads too few entries. One verifier accepted a smaller set for each of the six arrangements in this four-input model, and rejected a planted deletion in each. The certificates address the reported probe limits for this model, and the general P versus NP question remains open.

**Computation and failed controls · 30 November 2026.**

## What the verifier tests

[Cycle 20](cycle-20.md) reported the minimum number of adaptive probes for each arrangement. Here we use one fewer probe than that minimum. A certificate lists partial tables from the same family, each with its safe-fill mask. A rule that worked on the full family would have to work on every listed table as well.

The generator tries to remove every example, keeping a removal only if the remaining set still defeats the given budget. The verifier checks every listed label against the original circuit inventory, then redoes the search on strings of known bits and their labels. At a state, a step can stop only if a fill is safe for every compatible table. Otherwise an adversary can keep the state blocked at budget $`d+1`$ if every varying row has an answer that keeps it blocked at budget $`d`$. Probing a row on which all remaining tables agree cannot supply information.

| Distances between missing rows | Losing budget | Full family | Certificate examples | Cached states in the positive replay |
| --- | ---: | ---: | ---: | ---: |
| 1, 1, 2 | 6 | 438 | 102 | 18,899 |
| 1, 2, 3 | 6 | 470 | 73 | 5,257 |
| 1, 3, 4 | 7 | 482 | 143 | 17,574 |
| 2, 2, 2 | 7 | 494 | 84 | 9,147 |
| 2, 2, 4 | 7 | 502 | 82 | 5,354 |
| 2, 3, 3 | 7 | 514 | 64 | 6,296 |

The certificates use 548 of the 2,900 representative tables across the six arrangements. They are smaller inputs for verification. The verifier still searches the reachable states. The greedy search checks every candidate deletion. If removing a table makes a set solvable, any later subset without that table is solvable too. This makes each retained table necessary for the selected certificate. The independent replay rejected the first-table deletion for every arrangement and six separate changes to a safe-fill label. A smaller certificate with different tables may still exist.

## Reproduce

Run [check_adaptive_obstructions.py](check_adaptive_obstructions.py) from the repository root. The first command checks the shipped [certificates](adaptive-obstructions.json) and reruns the planted deletions and false labels. The second regenerates the certificates from the circuits. The third also replays every one-table deletion.

~~~text
python -B check_adaptive_obstructions.py
python -B check_adaptive_obstructions.py --generate
python -B check_adaptive_obstructions.py --check-minimal
~~~
