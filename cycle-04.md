# Cycle 4 · Certifying one coherent witness

**Computation and failed attempt · 30 November 2026.**

[Cycle 3](cycle-03.md) found that treating witness bits as independent choices can assemble an assignment that violates the formula. This cycle gives the verifier one circuit whose outputs define the whole assignment. It tests short certificates on all 256 of the same three-variable satisfiability relations.

## Certificate and check

Label the three variables `00`, `01` and `10`, in that order. The unused label `11` is padding. A three-bit certificate consists of a `0` tag and a two-bit selector for a free wire: constant zero, constant one, the first label bit or the second label bit. A five-bit certificate consists of a `1` tag and the four truth-table entries of a single gate on the two label bits. Each certificate defines one assignment across all three variables.

The first verifier simulates that circuit at the three labels, then evaluates the 3-CNF formed by excluding each disallowed row with its own clause. The second verifier decodes the certificate as a three-bit row number and tests membership in the original relation. The comparison checks both the assignment and the verdict for every pair of relation and certificate.

| Quantity | Count |
| --- | ---: |
| Relations and certificate descriptors | 256 relations, 20 descriptors |
| Pairs checked by both implementations | 5,120 |
| Accepted and rejected pairs | 2,560 each |
| Satisfiable relations with a smallest certificate of three bits | 240 |
| Satisfiable relations with a smallest certificate of five bits | 15 |
| Unsatisfiable relations | 1 |
| Maximum clauses tested before acceptance or rejection | 7 for acceptance, 8 for rejection |

The free wires cover four different assignments. Each assignment has two gate descriptors because either value at the unused fourth label gives the same three-bit assignment. This gives a direct cross-check on the count. For a relation with $`k`$ allowed assignments, of which $`f`$ are free-wire assignments, exactly $`2k+f`$ of the tested descriptors are accepted.

The clean control rejects assignment **011** when the only allowed assignments are **001** and **010**. Deleting the clause that excludes **011** makes the clause verifier accept it and the relation verifier still reject it. The script reports that disagreement and exits with an error.

## Where the approach runs out

**Failed attempt.** Compact descriptors worked on every satisfiable relation in this finite family. Scaling either of the two concrete mechanisms by straightforward enumeration loses the required polynomial bound. A single gate given as an arbitrary truth table over $`m`$ label bits requires $`2^m`$ entries. A genuinely small circuit over a fixed finite gate basis avoids that encoding cost, but the verifier used here still visits all clauses on an accepting witness. The motivating succinct construction has $`q=n+O(\log n)`$ clause-index bits and variable-label length $`m=dn`$ for fixed positive $`d`$. Scanning its $`2^q`$ clauses is exponential in the label length. The finite experiment leaves open whether some other verifier can check an appropriately structured witness and preserve the circuit consequence of the original reduction. [OpenAI, 25 October 2026 preprint, quantitative circuit appendix](https://github.com/openai/math/blob/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/build/quantitative-circuits.tex)

## Reproduce

~~~text
python -B check_coherent_witness.py
python -B check_coherent_witness.py --plant-skip-clause
~~~

The clean command prints the counts. Two clean runs produced identical output. The planted command exits with an error on assignment **011**.
