# Cycle 34 · Finding and checking the circuit results

We reorganized the front page so a reader can find the mathematical claim, its evidence and the open question. The proposed page links four results to fixed editions and gives a route for checking the calculations. The worked circuit result concerns a four-input model, and P versus NP remains open.

**Reader guide and reproducibility check · 30 November 2026.**

The reading guide starts with the question and the [worked four-variable example](four-variable-three-gate-lower-bound.md). The proof applies Ashenhurst’s classical criterion after showing that three gates would have to divide the variables into two groups. The [topic index](notes/README.md) connects that example to truth-table completion, probe strategies and witness checks. The [computation guide](computations/README.md) and [formal verification guide](formal-proofs/README.md) give the corresponding inputs, commands and limitations.

The [candidate front page](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/a0f7e6d520b74b75fc8e1bfe57d6ede3b80dba58/README.md) has four result rows and 13 distinct link destinations. It covers the open problem, the worked argument, the constant-fill calculation and the exact finite Lean exclusion. Each result points to a specific revision. The page also gives citation and correction instructions. Its [citation file](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/a0f7e6d520b74b75fc8e1bfe57d6ede3b80dba58/CITATION.cff) asks readers to name the exact edition and location they use.

## Verify a released page

From the candidate revision, run the [Python check](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/a0f7e6d520b74b75fc8e1bfe57d6ede3b80dba58/.github/check_research_notes.py).

~~~sh
python -B .github/check_research_notes.py
~~~

The check compares three page fingerprints and the complete output of the constant-fill calculation. In a scratch copy, place the disclosure inside an HTML comment, break one link, or change one byte of prose. Each change is rejected as a page-fingerprint mismatch. In a separate scratch copy, add one line of error output to the calculation while keeping its ordinary output intact. The checker rejects that change too. It checks the exact bytes and output. Assessing the mathematical claims and link destinations requires opening the cited material.

The page is [open for review](https://github.com/The-AGI-Studio/p-versus-np-research-notes/pull/3). The research branch contains the supporting notes.
