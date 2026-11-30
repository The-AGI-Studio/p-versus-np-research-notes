# Cycle 1 · 30 November 2026

The [research map](research-map.md) records the open problem and related literature. This cycle tests one concrete shortcut for the top-ranked direction.

## Ranked directions

### 1. Hardness magnification through circuit minimization

- **Idea.** Work backward from the precise complete-table Gap-MCSP target in Theorem 1.4 of Oliveira, Pich and Santhanam. Ask whether structural hardness for partial tables can be transferred to that target without losing its promise or the resource bounds needed for magnification. An NP-hardness reduction alone would leave the lower-bound step open.
- **Barrier and rationale.** Some magnification theorems avoid the natural-proofs barrier in a precise sense. The locality barrier still obstructs standard lower-bound techniques at relevant thresholds. A transfer that uses the global arrangement of specified entries and is stable against arbitrary cheap completions is a candidate for further work. Whether it escapes either barrier requires a proof for that transfer.
- **First step.** Test the least expensive proposed transfers, filling all unknown entries with a single bit, against exact small circuits. This checks one promise-preservation condition before any asymptotic claim.
- **Stopping observation.** For a transfer with fixed thresholds and resource constraints, a counterexample where a source YES becomes a target NO, or vice versa, kills that candidate. If every admissible transfer within a specified gadget family incurs an overhead outside the theorem's thresholds, stop work on that family.
- **Sources.** [Hardness magnification, Theorem 1.4](https://theoryofcomputing.org/articles/v017a011/) · [Hirahara's partial-table hardness](https://ieee-focs.org/FOCS-2022-Papers/pdfs/FOCS2022-4Bu7jGV9xIcveUWYj3oWoi/551900a968/551900a968.pdf) · [Natural proofs and locality](https://arxiv.org/abs/1911.08297)

### 2. Circuit satisfiability as a route to lower bounds

- **Idea.** Use a faster satisfiability or counting algorithm for a circuit class, and trace whether a witness-circuit argument converts the savings into a lower bound for the desired uniform class.
- **Barrier and rationale.** A witness-circuit argument that worked with all common oracles could not settle P versus NP. Known algorithms exploit a concrete circuit representation, so there is a plausible source of nonrelativizing structure. Any proposed lift must also be tested against the algebraic oracle model. The cited recent SAT results illustrate how a major speedup can give a quantitative lower bound in a larger uniform class than NP.
- **First step.** Trace the use of the NP oracle in OpenAI's quantitative $`\mathsf{E}^{\mathsf{NP}}`$ consequence, and isolate the first use that prevents replacing that class by NP.
- **Stopping observation.** Stop this particular lift if the same witness-generation step requires an oracle query whose removal entails the unrestricted lower bound being sought, or if the argument as stated survives a contradicting oracle extension.
- **Sources.** [Williams' ACC result](https://people.csail.mit.edu/rrw/acc-lbs-ccc.pdf) · [Quantitative circuit appendix](https://github.com/openai/math/blob/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/build/quantitative-circuits.tex) · [Algebrization](https://www.scottaaronson.com/papers/alg.pdf)

### 3. Extract a Boolean invariant from the arithmetic lower bounds

- **Idea.** Identify a structural invariant used in the November arithmetic papers and specify the circuit transformation a Boolean lower bound would require. The transformation needs a size bound and control of the resulting polynomial's degree or representation.
- **Barrier and rationale.** The algebraic and Boolean models have different semantics. Replacing Boolean gates by arithmetic expressions gives agreement on Boolean inputs. High formal degree and identities specific to the Boolean cube complicate the extraction of a particular counting polynomial. Any new test must avoid algebrization and, if it gives a Boolean truth-table property, the natural-proofs conditions. The recent arithmetic work offers specific invariants whose behavior can be tested.
- **First step.** Choose the directed Hamiltonian-cycle family and inventory the identities the arithmetic proof uses. Check which identities survive passage from formal polynomials to functions on the Boolean cube on the smallest graph examples.
- **Stopping observation.** Reject a proposed invariant if polynomials that agree on every Boolean input have different values of the invariant and the degree-controlled canonicalization needed to recover it exceeds the target circuit bound.
- **Sources.** [Anthropic arithmetic proof claim](https://hexagonmath.org/pdf/2611.00954v1) · [OpenAI arithmetic proof claim and formal scope](https://github.com/openai/math/blob/main/preprints/Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026/README.md) · [Algebrization](https://www.scottaaronson.com/papers/alg.pdf) · [Natural Proofs](https://www.cs.toronto.edu/tss/files/papers/1-s2.0-S002200009791494X-main.pdf)

## Computation · Two uniform fills fail

A partial truth table is a string over $`\{0,1,?\}`$ in lexicographic input order. A circuit completes it if its output agrees at every specified row. We count gates in $`B_2`$ (all 16 binary Boolean operations), with free input and constant wires, unrestricted fan-out and one output wire. The finite YES threshold is at most one gate. The NO threshold is at least three gates.

**Failed attempt.** Filling all unspecified entries with zeros, filling them all with ones, and trying both fills and choosing the one with smaller circuit size all fail to preserve the YES condition for this promise problem. Over three input bits, both fills put 204 of the 4,271 partial YES tables on the NO side. Either single fill does so for 1,032 tables. With two inputs all 81 partial tables were covered by the control, with zero such failures. The two thresholds are finite example thresholds for this experiment. They have no asserted connection to the asymptotic thresholds in Theorem 1.4.

| Three-input example | Truth table | Minimum gates in this computation |
| --- | --- | --- |
| Partial input | `00111?0?` | 1 among completions |
| XOR completion | `00111100` | 1 |
| Fill with zeros | `00111000` | 3 |
| Fill with ones | `00111101` | 3 |

Writing the inputs as $`a,b,c`$, the small completion is $`a\oplus b`$. The zero fill has the three-gate circuit $`(a\oplus b)\land\neg(a\land c)`$, because NAND is one gate. The one fill has the three-gate circuit $`(a\oplus b)\lor(a\land c)`$. The computation checks the prefix of all circuits through two gates for the corresponding lower bounds.

**Enumeration.** In topological order, each gate reads two available wires and applies one of the 16 operations. To test zero, one or two gates, it is sufficient to keep distinct truth tables for the first gate along with the original wires. A duplicate wire contributes no new output. In the bitwise implementation, one order per distinct wire pair suffices because the operation set is closed under swapping arguments. Same-wire gates only yield constants, the wire itself, or negation and these are covered using a distinct wire and a binary operation that ignores it. A second implementation explicitly allows both wire orders and repeated wires and evaluates each truth-table row separately. The implementations agree on the exact sets within each budget, giving 5, 38 and 152 nested truth-table counts for three inputs. Enumerating all $`3^8=6561`$ partial tables against those sets supplies the counts above.

Run the experiment from the repository root.

```text
python -B check_completions.py
```

This is a reproducible finite computation and a recorded failed attempt. A proof assistant and an independent reviewer have yet to check a formal statement of the result. The experiment leaves general totalization, padded gadgets and the magnification target open.

## Next cycle

Test every fixed eight-bit fill vector whose entries are independent of the partial instance. For each vector, either exhibit a partial YES table that it sends to NO or retain the surviving vector and look for the smallest larger control that distinguishes it. Then decide whether to move to a gadget that can depend on the specified entries.
