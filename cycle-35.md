# Cycle 35 · Combining the checks for one first-gate output

We tested whether Lean could combine smaller circuit checks without running one large coverage calculation again. In the four-input model, Lean accepted all 35 groups for a complete first-gate case and rejected a deliberately missing wire pair in the affected group. The check concerns only one possible output of the first gate, and the general P versus NP question remains open.

**Kernel replay experiment · 30 November 2026.**

## One case of circuit coverage

Fix the first gate’s output table to zero. The second gate then has $`70`$ possible output tables. For every such table, we ask whether each available wire is marked and whether every pair of those wires occurs in the saved inventory. These are the same statements used in the first-gate portion of [the preceding experiment](cycle-33.md).

The script checks that the recorded list of second outputs is exactly the list in the circuit model. It checks the wires present before the second gate once. For each possible new wire, a separate check verifies the additional pairs involving it. Together, those facts give coverage for the entire state of available wires.

## How the checks are combined

For a predicate on a list, knowing it holds for every member of the left list and every member of the right list gives the same conclusion for their concatenation. A member of the concatenation belongs to at least one of its two parts. The script uses this fact to join $`35`$ groups in $`34`$ steps. Each join has the two already checked groups as hypotheses. The final general lemma uses the exact list equality to find the state in the recorded list, then applies the checked facts about the earlier and added wires.

The full replay finished in **285.44 seconds** under the same 2,048 MiB Lean memory cap as the last attempt. The earlier replay checked all 35 groups and the list equality, then hit the cap at the final declaration after 563.02 seconds. This time the kernel accepted the assembled `firstCoverage` declaration. The local checks were unchanged. The joins use their proof terms and the final declaration applies the general lemma to those facts.

## A deliberately missing pair

The script deletes $`(22015,22015)`$ in the changed input. The first affected state is the 36th in the recorded order. Lean accepted the unchanged two-state group in 21.19 seconds and rejected the same group with the missing pair in 18.99 seconds. The two generated versions use the same proof declaration and differ in one data declaration. The changed-group command tests that ordinary group, while the full command tests the assembly.

## Exact dependencies

| Accepted declarations | Axioms Lean printed |
| --- | --- |
| `legalFirst`, `allSecondOutputs`, `checked17` | `[propext]` |
| `groupChecked0To35`, `firstCoverage` | `[propext, Quot.sound]` |

The assembly adds no axioms and has no compiler-trust dependency.

The scope is one first-gate output among 70 possible choices and the stated inventory. The full verification of 442 exclusions still uses the compiler for inventory coverage and gate-output marking.

## Reproduce

With Lean 4.8.0 on the path, from the repository root run [the Python driver](check_kernel_inventory_slices.py).

~~~sh
python -B check_kernel_inventory_slices.py first --assemble
python -B check_kernel_inventory_slices.py first --assemble --affected-shard
python -B check_kernel_inventory_slices.py first --assemble --affected-shard --plant
~~~

The last command is expected to fail because a required pair is absent. The commands without `--assemble` retain the preceding experiment.
