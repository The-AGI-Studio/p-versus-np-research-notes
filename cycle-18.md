
# Cycle 18 · Fixed and adaptive probes with two missing rows

We tested how many known rows a rule needs to read when it must fill two missing entries instead of one. In this four-input model, choosing rows as it goes saved between one and three probes in the worst case, depending on the distance between the missing rows. These counts establish what works in this model and leave the general P versus NP question open.

**Computation and failed attempt · 30 November 2026.**

## The test

A partial table is admissible if it can be completed using at most two gates. A fill is safe if the resulting complete table uses at most three gates over the full binary basis $`B_2`$, with free input and constant wires and one output. There are four fill codes, numbered 0 through 3. The low bit gives the value at the first missing row and the high bit gives the value at the second.

A fixed rule chooses all observed rows before it sees their values. An adaptive rule can use earlier answers to decide which row to read next. Either kind of rule may stop and fill once every still-possible table shares at least one safe fill. Pairwise overlap of safe fills is insufficient in general, since a fill must work for the whole set.

The packed implementation tracks compatible tables as bit sets and asks whether any fill is safe for the entire group. The scalar implementation groups the truth-table strings by observed bits and intersects their safe-fill sets. Both exhaust all $`2^{14}=16{,}384`$ fixed row sets per representative. For adaptive probes they check whether there is a row whose two responses are solvable with a smaller budget, or equivalently whether an adversary can keep the state unsolved. Both get the same fixed-set verdicts and adaptive optima.

## Results

Hamming distance is the number of input bits in which the two missing rows differ. There are four possible distances. Input-coordinate swaps and flips preserve each of the two gate-budget inventories, as checked directly in the script. These operations move any pair to the representative for its distance. When the two missing entries exchange order, the fill codes exchange their low and high bits and the probe counts carry over.

| Distance | Missing rows | Admissible partials | Minimum fixed probes | Sets of that size | Minimum adaptive probes | Saved |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 0000, 0001 | 482 | 9 | 2 | 7 | 2 |
| 2 | 0000, 0011 | 514 | 10 | 20 | 7 | 3 |
| 3 | 0000, 0111 | 526 | 9 | 6 | 8 | 1 |
| 4 | 0000, 1111 | 526 | 11 | 8 | 8 | 3 |

The four printed adaptive trees have 83, 97, 103 and 153 internal nodes. Replaying them returned a safe fill on all 2,048 admissible partial tables across the four representatives. The searches also checked that a budget one below each optimum fails. A smaller budget would fit into that failed budget as well.

## Reproduce

Run [check_two_missing_probes.py](check_two_missing_probes.py) from the repository root. Each printed tree node gives its row, the child for zero and the child for one. A leaf of value −1, −2, −3 or −4 returns fill code 0, 1, 2 or 3 respectively.

~~~text
python -B check_two_missing_probes.py
python -B check_two_missing_probes.py --plant-bad-tree
~~~

The second command swaps the two children of the first tree's root. The safety checker catches the resulting unsafe fill.
