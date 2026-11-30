
# Cycle 15 · Checking the exact eight-row minimum

We asked Lean to check how many fixed rows suffice to tell apart the tables that require different fills. For the two enumerated classes from this four-input model, Lean accepted that eight rows suffice and seven or fewer always leave a conflict. The check settles that question for the supplied finite tables and leaves the general P versus NP question open.

**Machine-checked finite result · 30 November 2026.**

## The statements

[FixedProbeSets.lean](FixedProbeSets.lean) includes the two 188-table classes from [Cycle 14](cycle-14.md). One class requires a zero fill and the other a one fill. Each class contains packed partial tables, with the missing low bit cleared. If a rule is correct on those classes, it is safe on the other admissible tables as well, since those tables allow either fill.

The file represents every fixed set of the fifteen known rows with four individual flags for rows 1, 2, 4 and 8 and eleven other bits. A rule may use any function of the observed bits. Lean checks that rows 1 through 8, together with a lookup rule on those bits, satisfy both classes. The lookup uses the 79 observation patterns from the one-fill class identified by the Python enumeration, and Lean checks its decisions on both full lists.

For the lower bound, each of the four individually flagged rows has a pair of tables that differs only there. Omitting one of those rows leaves an unavoidable conflict. If all four are read and the total budget is at most seven, at most three of the other eleven rows can be read. Lean checks that for every such choice a pair from the 19-pair certificate still agrees at all the chosen rows while demanding opposite fills. Thus the minimum for these lists is $`8`$.

The circuit census remains the independent Python computation. Lean does not classify a table by its circuit size or check that these lists exhaust the tables requiring a particular fill. The totals of 32,768 candidate sets, 996 sufficient sets and eight minimum sets also come from Cycle 14's numerical sweep.

## Reproduce

From a clean checkout, run this with Lean 4.8.0.

~~~text
lean FixedProbeSets.lean
~~~

The file prints the exact axiom lists. `rowsOneThroughEightResolve` and `noAtMostSevenResolve` depend on `[propext, Quot.sound]`. `firstEightDistinguishesRowEightPair` depends on `[propext]`. The file introduces no axioms.

The planted control removes row 8 from the first-eight set. The two tables that differ only there then give the same observation, and Lean rejects the claim that those observations differ. To reproduce it, change `allFour ⟨15, by decide⟩` in `firstEight` to `⟨true, true, true, false, ⟨15, by decide⟩⟩` and run the same command.
