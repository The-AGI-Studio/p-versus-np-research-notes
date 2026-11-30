
# Cycle 14 · Eight fixed rows are enough, and seven are too few

We tested how many known rows a rule needs to read to fill one missing entry safely. In this four-input model, eight fixed rows suffice and every set of seven or fewer fails. The result measures the information needed by this particular shortcut and leaves the general P versus NP question open.

**Computation and failed attempt · 30 November 2026.**

## What we tested

We kept the same full binary gate basis $`B_2`$ and the same gate budgets as [Cycle 12](cycle-12.md). Row 0, input `0000`, is the only missing entry. A partial table is admissible if it has a completion using at most two gates. A choice is safe if the resulting complete table uses at most three. The rule must decide which known rows to read before seeing their values. Once it reads them, it can apply any deterministic function to the observed bits.

Every admissible partial has at least one safe choice. The only conflict comes from two partial tables that agree on the selected rows and require opposite fill bits. A rule receives identical information for those two tables, so any decision fails on one of them. If there is no such conflict, a rule can return one on observations that require one and zero everywhere else.

One implementation enumerates circuits with packed masks, computes the rows where each opposing pair differs, and marks every subset of agreeing rows as insufficient. The other enumerates circuits row by row and groups the tables by their exact observed strings at each proposed set of rows. They agree on the gate inventories, the partials requiring each fill, and the verdict for each of the $`2^{15} = 32{,}768`$ sets of known rows.

| Number of rows read | Sufficient sets |
| ---: | ---: |
| Zero through seven | 0 |
| 8 | 8 |
| 9 | 132 |
| 10 | 321 |
| 11 | 306 |
| 12 | 162 |
| 13 | 55 |
| 14 | 11 |
| 15 | 1 |

The two inventories contain 526 admissible partials, including 188 that require zero and 188 that require one. Their 35,344 opposing pairs give 4,730 distinct sets of differing rows. Among the 996 sufficient sets, the smallest are the eight shown below. The numbers are zero-based row indices in lexicographic input order.

~~~text
1 2 3 4 5 6 7 8
1 2 3 4 8 9 10 11
1 2 4 5 8 9 12 13
1 2 4 6 8 10 12 14
1 2 3 4 5 8 9 15
1 2 3 4 6 8 10 15
1 2 4 5 6 8 12 15
1 2 4 8 9 10 12 15
~~~

For each of these eight sets, we also checked the rule described above on every admissible partial table. All 4,208 checks returned a safe fill. This experiment leaves adaptive choices of rows and larger truth tables open.

## Reproduce

Run [check_fixed_probe_sets.py](check_fixed_probe_sets.py) from the repository root.

~~~text
python -B check_fixed_probe_sets.py
python -B check_fixed_probe_sets.py --plant-bad-subset
~~~

The second command inserts a false seven-row success into the packed-mask results. The string projections expose the discrepancy on rows 2 through 8.
