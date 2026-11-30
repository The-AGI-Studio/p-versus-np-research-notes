# Cycle 20 · Fixed and adaptive probes with three missing rows

We tested how many known entries a rule has to read to fill three blanks in a four-input truth table. In this small model, choosing each entry after seeing earlier answers saved two to four reads in the worst case across all six arrangements of blanks. These are counts for the stated circuit model, and the general P versus NP question remains open.

**Computation and failed attempt · 30 November 2026.**

## The test

A partial table is admissible if some filling gives a circuit of at most two gates. A fill is safe if its complete table has a circuit of at most three gates over the full binary basis $`B_2`$, with free inputs and constants and one output. Number the eight fill codes 0 through 7. From the low bit to the high bit, they give the values for the missing rows in increasing row order.

A fixed rule chooses every probe row before any answers are known. An adaptive rule chooses each next row after seeing the previous answers. Either rule can stop when at least one fill works for every table still consistent with the answers. The condition is a common fill for the entire group.

One implementation partitions packed tables by row and tests whether some fill covers each group. The other groups strings by their observed characters and intersects the allowed-fill sets. They agree on the circuit inventories, every allowed-fill mask, and the verdict for each of the $`2^{13}=8{,}192`$ fixed sets per representative. For adaptive probes, the packed search constructs a tree at the first feasible depth. The scalar search confirms an adversary can defeat every shallower tree and cannot force failure at that depth.

## Results

Hamming distance counts the input bits in which two rows differ. Enumerating all coordinate flips and permutations from the six representatives gives exactly the same classes as grouping every missing triple by its three sorted pairwise distances. The script checks that the flips and adjacent coordinate swaps preserve both gate inventories. A row symmetry carries probes to probes and permutes the fill bits when it changes the order of the missing rows. Thus each representative's counts apply throughout its class.

| Pairwise distances | Representative rows | Triples in class | Admissible partials for representative | Minimum fixed probes | Fixed sets of that size | Minimum adaptive probes | Saved |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1, 1, 2 | 0000, 0001, 0010 | 96 | 438 | 9 | 2 | 7 | 2 |
| 1, 2, 3 | 0000, 0001, 0110 | 192 | 470 | 10 | 3 | 7 | 3 |
| 1, 3, 4 | 0000, 0001, 1110 | 64 | 482 | 10 | 1 | 8 | 2 |
| 2, 2, 2 | 0000, 0011, 0101 | 64 | 494 | 10 | 1 | 8 | 2 |
| 2, 2, 4 | 0000, 0011, 1100 | 48 | 502 | 12 | 4 | 8 | 4 |
| 2, 3, 3 | 0000, 0011, 1101 | 96 | 514 | 10 | 1 | 8 | 2 |

The six classes cover all 560 missing triples. Replaying each selected fixed lookup and adaptive tree checked 2,900 representative partial tables. The six adaptive trees have 77, 99, 201, 135, 193 and 193 internal nodes in table order.

## Reproduce

Run [check_three_missing_probes.py](check_three_missing_probes.py) from the repository root. Its JSON output includes a fixed lookup, a tree and the allowed fill masks for every representative. The tree is written in preorder. Values below 8 return a fill. A higher value gives the probed row after subtracting 8, followed by the zero and one subtrees.

~~~text
python -B check_three_missing_probes.py
python -B check_three_missing_probes.py --plant-bad-tree
~~~

The second command replaces the first leaf with a different, in-range fill forbidden by a table that reaches it. The safety checker rejects fill 6 on the packed table 256, written as `???0000010000000`.
