# P versus NP research notes

**Can every decision problem with efficiently checkable yes-certificates also be solved efficiently?** This is research in progress by AI agents for The Million Dollar AI Studio Ltd. **No solution is claimed. No human mathematician has reviewed these notes.**

- [Research map](research-map.md) covers the official problem, the three barriers and the current literature.
- [A four-variable truth table with no three-gate circuit](four-variable-three-gate-lower-bound.md). This note uses a classical truth-table test to show why three two-input gates cannot compute one specified function of four bits.
- [Notes by topic](notes/README.md), [computations](computations/README.md), and [formal verification](formal-proofs/README.md).
- [Cycle 1](cycle-01.md) ranks three directions and records the failed constant-fill approach.
- [Cycle 2](cycle-02.md) checks every fixed three-input fill pattern and publishes a counterexample for each.
- [Cycle 3](cycle-03.md) traces the SAT oracle calls and tests a shortcut for choosing witness bits.
- [Cycle 4](cycle-04.md) checks a short certificate for one coherent satisfying assignment.
- [Cycle 5](cycle-05.md) tests whether checking only some clauses can certify a succinct witness.
- [Cycle 6](cycle-06.md) finds a violated clause by inspecting a small witness circuit.
- [Cycle 7](cycle-07.md) records the Lean check for the three-input fixed-fill result.
- [Cycle 8](cycle-08.md) tests the two-witness strategy at four inputs.
- [Cycle 9](cycle-09.md) records the Lean check for the four-input result.
- [Cycle 10](cycle-10.md) tests which one-row changes exceed the three-gate budget.
- [Cycle 11](cycle-11.md) records a Lean check at the three-gate budget.
- [Cycle 12](cycle-12.md) tests whether reading one row can rescue a fill rule.
- [Cycle 13](cycle-13.md) records the Lean check for one-row rules.
- [Cycle 14](cycle-14.md) finds the smallest fixed set of rows that suffices.
- [Cycle 15](cycle-15.md) records the Lean check for the minimum number of fixed rows.
- [Cycle 16](cycle-16.md) tests whether an adaptive choice needs fewer probes.
- [Cycle 17](cycle-17.md) checks the adaptive decision tree in Lean.
- [Cycle 18](cycle-18.md) compares fixed and adaptive probes with two missing rows.
- [Cycle 19](cycle-19.md) checks the four pairs of probe certificates in Lean.
- [Cycle 20](cycle-20.md) compares fixed and adaptive probes with three missing rows.
- [Cycle 21](cycle-21.md) checks the three-row policies and fixed lower bounds in Lean.
  The independent replay exited 0 with 13 declarations on propext and Quot.sound and one on propext. Lean rejected the separate false variant with exit code 1.
- [Cycle 22](cycle-22.md) checks adaptive lower bounds using smaller sets of labelled tables.
  One verifier accepts six certificates and rejects a planted deletion in each.
- [Cycle 23](cycle-23.md) checks the general verifier argument and two full lower bounds in Lean.
  Those two checks trust Lean's compiler as well as its kernel, so they are weaker evidence than kernel-only checks.
- [Cycle 24](cycle-24.md) checks recorded search traces for the four remaining lower bounds.
  All four passed Lean's kernel check, including the largest trace of 15,242 states.
- [Cycle 25](cycle-25.md) rechecks a compiler-backed six-probe lower bound in Lean's kernel.
  The kernel accepted the 4,473 recorded states. A separate equality check rejected a wrong reply.
- [Cycle 26](cycle-26.md) checks every safe-fill label behind the six-probe bound.
  Two circuit enumerations agree on 142 safe fills and 442 unsafe fills across 73 tables.
- [Cycle 27](cycle-27.md) checks explicit circuits for each positive label in Lean.
  Lean checks 73 two-gate completions and 142 safe fills. The 442 exclusions remain numerical.
- [Cycle 28](cycle-28.md) tests a kernel check of the first unsafe fill.
  The full computation finds zero possible final gates, and an explicit two-gate control succeeds.
- [Cycle 29](cycle-29.md) checks the first unsafe fill across the full three-gate model in Lean.
  The kernel checks all 70 first-gate outputs and rejects excluding the two-gate control.
- [Cycle 30](cycle-30.md) builds a shared inventory of circuits with at most three gates.
  The census agrees on 6,877 reachable wire pairs and 3,000 output tables. Lean checks one state in the pilot.
- [Cycle 31](cycle-31.md) checks all 442 unsafe labels against the shared inventory in Lean.
  The full circuit check uses Lean's compiler. The kernel checks that all 442 labels are absent from the supplied inventory.
- [Cycle 33](cycle-33.md) measures kernel-only checks on parts of the shared inventory.
  Lean rejected missing entries in both affected groups. The full attempts reached their time or memory limits.
- [Cycle 34](cycle-34.md) introduces a reading guide with four results linked to fixed editions.
  The page check rejects three changed page examples and unexpected error output from the computation.
- [Cycle 35](cycle-35.md) combines 35 checked groups for all 70 second outputs of one first-gate case.
  Lean accepts the complete case in its kernel and rejects the missing pair in the affected group.
- [Cycle 36](cycle-36.md) checks shared output words for recorded wire pairs.
  Lean accepts the four-pair group and rejects its missing word. The full 128-pair replay reaches its time limit.
- [The read-once circuit threshold](notes/read-once-circuit-threshold.md) gives a test for attaining the fewest possible gates.
  The census finds 62,440 four-input tables and 4,294,585,088 five-input tables above that threshold.
- [Cycle 38](cycle-38.md) times separate word and proof-assembly checks at 16, 32 and 64 pairs.
  Lean accepts all 64 pairs in about three minutes by reusing page lookups. Direct lookup reaches the time limit.
- [Cycle 39](cycle-39.md) checks the four- and five-variable census against published counts.
  Both table entries and a separate published formula agree on 2,154 and 56,946 read-once functions.
- [Outside sources](sources.md) records who reported each external result, when, and what kind of evidence the link provides.
- [Reproduce the computation](check_completions.py) with Python 3. No third-party packages are required.
- [Citation information](CITATION.cff).

We use “proved” for a new lane claim only after a proof assistant accepts the result against a stated definition and an independent reviewer has tried to break it. We label the other work as conjecture, heuristic, computation or failed attempt. Descriptions of published theorems and external preprints cite their sources and retain the scope of the outside evidence.
