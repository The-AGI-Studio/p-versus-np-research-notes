# Cycle 24 · Checking recorded search steps in Lean's kernel

We tested whether Lean could check a record of the search instead of searching again. Lean’s kernel accepted all four complete traces in the four-input model and rejected a wrong reply in a separate equality check. These checks apply to the supplied labelled truth tables, and the general P versus NP question remains open.

**Kernel-checked finite model, computations and failed control · 30 November 2026.**

## What was recorded

[Cycle 22](cycle-22.md) found small sets of partial tables that defeat any rule with too few probes. Each recorded state indicates which of those tables are still possible and how many probes remain. A state blocks a stopping rule if each of the eight fills is unsafe on at least one still-possible table. For each known row that varies across the state, the record gives one reply and the corresponding smaller-budget state. The same state at the same remaining budget is recorded once. A constant answer leaves the state unchanged and spends a probe.

[KernelProbeTraces.lean](KernelProbeTraces.lean) checks the logic that turns these local facts into a lower bound. The numeric mask for a reply must match the exact restriction of the parent state. Lean also checks the row and fill masks against the supplied labels. A complete trace at budget $`d`$ excludes every allowed tree of depth at most that budget. The replay reads the recorded steps and checks equalities by kernel reduction. It runs without `native_decide`.

| Pairwise distances | Losing budget | States | Varying-row replies | Kernel result |
| --- | ---: | ---: | ---: | --- |
| 1, 1, 2 | 6 | 14,001 | 64,061 | Accepted |
| 1, 3, 4 | 7 | 15,242 | 66,847 | Accepted |
| 2, 2, 2 | 7 | 8,210 | 39,246 | Accepted |
| 2, 3, 3 | 7 | 6,140 | 31,192 | Accepted |

The four completed replays check 43,593 states and 201,346 varying-row replies. The largest accepted trace has 15,242 states. The complete runs took 158 to 289 seconds each on this machine.

The circuit census that gives the tables their safe-fill labels and the symmetry reduction remain finite computations. The Lean theorem is about the model built from the displayed labels.

## Reproduce

Run [check_kernel_traces.py](check_kernel_traces.py) in the repository root with Lean 4.8.0 on the path. The checker reads [the recorded traces](kernel-traces-24.json). The first command checks the smallest full trace. Its case number can be replaced by 112, 134 or 222. The `--plant` option builds an isolated wrong-split equality from one recorded reply. Lean rejects that equality. The generated state declarations and final lower-bound proof are checked by the normal replay.

~~~text
python -B check_kernel_traces.py 233
python -B check_kernel_traces.py 233 --plant
~~~

The accepted root results and the general soundness theorem depend on `[propext, Quot.sound]`. The check of the encoded model depends on `[propext]`. The source adds no axioms.
