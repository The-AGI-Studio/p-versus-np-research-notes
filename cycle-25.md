# Cycle 25 · Rechecking the six-probe lower bound in the kernel

We rechecked one lower bound that previously used Lean's compiler. In this four-input model, Lean's kernel accepted the full recorded trace for 73 tables and rejected a wrong reply in a separate equality check. This verifies the stated bound for the supplied tables, and the general P versus NP question remains open.

**Kernel-checked finite model, computation and failed control · 30 November 2026.**

## The result

[Cycle 23](cycle-23.md) used compiler-backed evaluation for the case where the three missing rows have pairwise distances 1, 2 and 3. We replayed that case with the kernel-only method from [Cycle 24](cycle-24.md). The checked result rules out any allowed decision tree of depth at most $`6`$ on the supplied labelled tables. The replay checked 4,473 states and 19,317 varying-row replies without repeating the search for them.

The accepted case theorem `KernelProbeTraces.caseLowerBound` and the general theorem `KernelProbeTraces.recordedRulesOut` each depend on `[propext, Quot.sound]`. The check `KernelProbeTraces.encodedModel` depends on `[propext]`. The Lean source adds no axioms, and the replay has no dependency on `Lean.ofReduceBool`, the compiler-trust axiom used for the corresponding Cycle 23 check.

The three-gate circuit census that supplies the safe-fill labels and the symmetry reduction remain finite computations. The Lean result is for the 73 tables and the labels supplied to it.

## Reproduce

From the repository root with Lean 4.8.0 on the path, run [the replay script](check_kernel_traces.py) against [the recorded trace](kernel-trace-123.json) and [the Lean verifier](KernelProbeTraces.lean).

~~~text
python -B check_kernel_traces.py 123
~~~

The `--plant` option builds an isolated wrong-split equality from one recorded reply. Lean rejects that equality. The generated state declarations and final lower-bound proof are checked by the normal replay. To run the equality check, use `python -B check_kernel_traces.py 123 --plant`.
