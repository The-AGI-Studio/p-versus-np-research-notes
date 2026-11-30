# Cycle 3 · Which SAT queries select a witness?

**Computation and failed attempt · 30 November 2026.**

[Cycle 2](cycle-02.md) eliminated all fixed fills for its finite promise. This cycle opens the second direction from [Cycle 1](cycle-01.md), which asks what would be needed to turn a SAT algorithm into a lower bound for a language in NP.

## Where the oracle enters

OpenAI's October quantitative circuit appendix defines a witness language $`W`$. It uses $`q=n+O(\log n)`$ clause-index bits for an expanded 3-CNF formula $`\varphi_n`$ with $`2^q`$ indexed clauses. The input to $`W`$ is a variable label $`i`$ of length $`dn`$, for constant $`d`$. If the formula is satisfiable, $`W(i)`$ is the bit at that label in the lexicographically first satisfying assignment. On an unsatisfiable formula or an inapplicable input length it returns zero. [OpenAI, 25 October 2026 preprint, quantitative circuit appendix](https://github.com/openai/math/blob/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/build/quantitative-circuits.tex)

The first NP oracle call asks whether the entire expanded formula is satisfiable. When it is, the first prefix query asks whether fixing the first variable to zero still permits a satisfying assignment. Each later query asks whether the prefix chosen so far can extend with another zero. A negative response makes the construction select one. There are at most $`1+2^{dn}`$ queries including the initial satisfiability call, with encoded length $`2^{O(n)}`$. Materializing the formula already uses exponential size in the witness-bit input length. The stated construction places $`W`$ in $`\mathsf{E}^{\mathsf{NP}}`$. Placing a replacement in NP would require a polynomial-time verifier in the length of the label and a way for its accepted outputs to preserve a single global witness. [Quantitative circuit appendix](https://github.com/openai/math/blob/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/build/quantitative-circuits.tex)

## Try independent existential bits

For each variable, ask whether any satisfying assignment sets that variable to one. This uses one satisfiability question per requested bit on the expanded formula. Its assembled output is the coordinatewise OR of all satisfying assignments. For example, a formula whose allowed assignments are **001** and **010** has first assignment **001**, but the shortcut produces **011**, which the formula rejects. Even if the target were relaxed to any satisfying assignment, this shortcut could still break the witness-circuit argument on a satisfiable formula.

The calculation uses every subset of the eight three-variable assignments. For each of the 256 subsets it builds a 3-CNF by excluding each disallowed row with one clause and checks the resulting truth table. It compares lexicographic enumeration, a SAT simulator that queries zero-prefix extensions, and the independent existential-bit rule.

| Quantity | Count |
| --- | ---: |
| Satisfiability relations and requested-bit pairs | 256 relations, 768 pairs |
| Wrong bits from prefix reconstruction | 0 |
| Simulated queries, including initial satisfiability queries | 1,021 |
| Zero extensions rejected during reconstruction | 151 |
| Existential false positives, in bit order | 569 total, split 225 / 189 / 155 |
| Existential false negatives | 0 |
| Relations with at least one wrong existential bit | 247 of 256 |
| Satisfiable relations whose assembled bits fail their own formula | 96 of 255 |

As a cross-check on the false positives, fix the first satisfying assignment and a bit at which it has zero. Count all subsets of later assignments and subtract those containing no assignment with one at that bit. Summing this count by bit gives the same three totals.

**Failed attempt.** The one-query rule changes the meaning of the witness bits and can yield an inconsistent assignment. It also retains an exponentially long query in the construction examined here. The exact calculation concerns three-variable relations. It gives no obstruction to all possible coherent selectors or to placing some different witness language in NP.

## Reproduce

~~~text
python -B check_witness_bits.py
python -B check_witness_bits.py --plant-ignored-negative
~~~

The clean command prints the counts. The planted command ignores a rejected zero extension and fails when prefix reconstruction disagrees with the enumerated first witness. Two clean runs produced identical output.

## Next calculation

Specify an existential replacement that supplies one coherent witness. Trace how it would answer a bit query from the succinct clause decoder, and put explicit bounds on the certificate length and the verifier's clause-checking work. Its first control should reject the assembled **011** on the two-witness example above. The decisive test is whether the proposed construction verifies in time polynomial in the label length while still enabling the witness-circuit step.
