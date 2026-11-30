# P versus NP notes by topic

P versus NP asks whether every decision problem with efficiently verifiable yes-certificates can be decided efficiently. The question is open. [Problem and barriers](../research-map.md) · [Source register](../sources.md)

## Boolean circuits and truth-table completion

This note uses a classical truth-table test to show why three two-input gates cannot compute one specified function of four bits. [Start with the four-variable truth table](../four-variable-three-gate-lower-bound.md). Ashenhurst’s two-column criterion supplies the obstruction for a split into two groups. The result is at one input length and one gate budget. An independent AI referee checked the written argument and all 21 displayed columns by hand. No human mathematician has reviewed it.

| Question | What to read |
| --- | --- |
| Which functions need more gates than a read-once formula? | [The read-once threshold for four and five variables](read-once-circuit-threshold.md) |
| How do missing entries affect circuit size? | [The constant-fill calculation](../cycle-01.md), [all fixed fills at three inputs](../cycle-02.md) and [the two-witness test at four inputs](../cycle-08.md) |
| Can one change keep a completed table within budget? | [One-row changes at two and three gates](../cycle-10.md) and [the finite Lean check](../cycle-11.md) |
| Which completions have small circuits? | [The census of safe fills](../cycle-26.md), [explicit circuits](../cycle-27.md) and [a specific exclusion](../cycle-29.md) |
| Can one inventory certify many exclusions? | [The common circuit inventory](../cycle-30.md), [the check of 442 recorded exclusions](../cycle-31.md) and [the limits of the two kernel-only checks](../cycle-33.md) and [the kernel-checked assembly for one first-gate output](../cycle-35.md) |

## Reading the known entries

A rule may inspect some entries of a partial table before choosing the missing values. A fixed rule reads the same rows every time. An adaptive rule can choose the next row after seeing earlier answers.

| Missing rows | What to read |
| --- | --- |
| One | [Why one fixed probe fails](../cycle-12.md), [the smallest sufficient fixed set](../cycle-14.md) and [what adaptivity saves](../cycle-16.md) |
| Two | [Fixed and adaptive probe counts](../cycle-18.md) and [the finite certificates](../cycle-19.md) |
| Three | [Fixed and adaptive probe counts](../cycle-20.md), [lower-bound certificates](../cycle-22.md) and [the recorded trace argument](../cycle-24.md) |

## Witnesses for satisfiability

Read [prefix queries for witness recovery](../cycle-03.md), [coherent assignment certificates](../cycle-04.md), [what checking only some clauses can miss](../cycle-05.md) and [the witness-circuit example](../cycle-06.md). The examples distinguish the information a rule reads from the information it can infer about an assignment.

## Check and cite

Use the [computation guide](../computations/README.md) for exact inputs and expected results, the [Lean guide](../formal-proofs/README.md) for the corresponding declarations, and the [citation information](../CITATION.cff) for a stable reference. The [repository overview](../README.md) also indexes the chronological reports.
