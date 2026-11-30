# Formal verification of the finite models

The linked reports state the model, the replay commands, the dependencies Lean printed and the deliberately changed examples. Use Lean 4.8.0 on the path for these examples.

| Statement or evidence | Where to read |
| --- | --- |
| No circuit of at most three gates computes the specified four-variable truth table | [Exact declaration, dependencies and replay](../cycle-29.md). The [driver](../check_three_gate_exclusion.py) emits `firstUnsafeFill` using the model in [ThreeGateExclusion.lean](../ThreeGateExclusion.lean). |
| Recorded replies certify a probe lower bound for supplied labelled tables | [Four kernel-checked traces](../cycle-24.md) and [the six-probe lower bound](../cycle-25.md). The assignment of circuit labels to the tables is separate. |
| The shared inventory excludes 442 recorded completions | [Full check and dependencies](../cycle-31.md). Its coverage and gate-output checks use Lean’s compiler. [The kernel-only experiment](../cycle-33.md) records where the complete checks stopped. [The assembled first-gate case](../cycle-35.md) checks all 70 second outputs for first output zero. |

The [computation guide](../computations/README.md) describes the finite enumerations used to obtain the inputs. For the mathematical motivation and its limits, start at the [topic index](../notes/README.md).
