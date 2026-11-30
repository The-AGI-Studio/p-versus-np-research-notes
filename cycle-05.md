# Cycle 5 · Can a partial clause check certify a witness?

**Computation and failed attempt · 30 November 2026.**

The SAT-to-circuit direction remains the strongest of the three directions for an immediate test. [Cycle 2](cycle-02.md) eliminated every fixed fill in its finite promise. [Cycle 4](cycle-04.md) found short coherent witnesses on its finite family, but its checker still scanned every clause before accepting. This cycle tests the shortcut that a verifier could certify a particular compact witness by asking only whether selected clauses are satisfied.

## The smallest test

Use $`q`$ address bits. At address $`a`$, put the three positive literals with distinct variable labels `00a`, `01a` and `10a` in one clause. The decoder prefixes two fixed bits and copies the address. Every output bit depends on at most one input bit.

The good witness returns one at every label. The comparison witness returns zero on all three labels at a selected address $`h`$ and one elsewhere. It can be represented by a circuit that compares the address bits with $`h`$ and ignores the prefix. At one address bit there are two clauses. Checking either clause alone sees the same answer under both witnesses when the zero address is chosen at the other clause.

## Exact results

For one, two and three address bits, the script evaluates all clauses for the good witness and for each of the 14 witnesses with one selected address. It checks the resulting violation masks against the single expected violated address. It then compares the complete answer patterns on every proper subset of clauses.

| Address bits | Clauses | Proper query sets, including empty | Query set and hidden witness pairs with the same answers |
| ---: | ---: | ---: | ---: |
| 1 | 2 | 3 | 4 |
| 2 | 4 | 15 | 32 |
| 3 | 8 | 255 | 1,024 |
| Total | | 273 | 1,060 |

Every proper query set missed at least one bad witness, including all 270 nonempty query sets. A complete scan caught all 14 bad witnesses. As a count check for $`N`$ clauses, each hidden address contributes the subsets of the other $`N-1`$ addresses, giving $`N2^{N-1}`$ indistinguishable pairs at that size.

**Failed attempt.** Clause answers alone cannot certify the supplied witness when the checker accepts after seeing only a proper subset in these examples. The same ambiguity occurs when a deterministic checker chooses its next query from the previous clause answers: a bad witness whose violation lies outside the all-true transcript gives the same answers throughout. This family always has a good witness, so the experiment concerns validation of a supplied assignment, rather than deciding satisfiability. A verifier that inspects the witness circuit can see the address comparison used here. The experiment leaves open symbolic counterexample search on more general decoder and witness circuits.

## Reproduce

~~~text
python -B check_partial_clause_checks.py
python -B check_partial_clause_checks.py --plant-ignore-address
~~~

Two clean runs produced identical results. The planted run replaces the first bad witness with the constant-one witness. Its violation mask becomes empty, which the script detects before counting query sets.
