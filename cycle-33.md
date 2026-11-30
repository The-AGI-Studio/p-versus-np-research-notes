# Cycle 33 · Checking two slices of the circuit inventory in Lean's kernel

We tested whether Lean could check two parts of the shared circuit inventory without relying on its compiler. In the four-input model, Lean caught a deliberately missing entry in each affected part of the check, and neither full replay finished within its resource limits. The experiment concerns a fixed gate budget and leaves the general P versus NP question open.

**Kernel replay experiment · 30 November 2026.**

## The two checks

[The shared inventory](shared-inventory-30.json) records 6,877 pairs of wires that can occur together and marks 3,000 truth tables. The [full check](cycle-31.md) asks whether every available pair is recorded and whether applying any of the 16 binary gates to a recorded pair gives a marked output. It uses Lean's compiler for both checks.

The first slice is the first 128 recorded pairs in order. It covers $`128\cdot16\cdot2=4{,}096`$ combinations of a pair, an operation and a wire order. The script lists the distinct gate outputs for each pair. Lean checks that every combination gives one of those outputs and that every listed output is marked. Erasing word 62,960 first affects the 65th pair, $`(0,2575)`$, in the ordinary group of four pairs that contains it.

The second slice fixes the first gate's output to zero, which a legal gate can produce. The supplied second-output list has $`70`$ entries. The complete check asks Lean to match that list to the circuit model and verify all the resulting states against the full inventory. It checks the wires available before the second gate once, then checks what each new wire adds. There are 469 distinct canonical pairs in these states by a separate Python count. Removing $`(22015,22015)`$ first affects the 36th state, in the ordinary group of two states that contains it.

## What finished

| Sample | Full clean replay | Clean affected group | Changed affected group |
| --- | --- | --- | --- |
| 128 wire pairs | 360-second limit reached | 4 pairs accepted in 17.99 s | Rejected in 16.21 s |
| All second outputs for first output zero | List of 70 and all 35 groups checked. Final assembly reached the memory cap after 563.02 s | 2 states accepted in 21.06 s | Rejected in 33.05 s |

The initial single assertion for all 128 pairs reached about 10 GB of working memory and was stopped. A second implementation, which groups checks in fours and deduplicates each pair's output words, stayed under its memory cap and reached the six-minute time limit. The 128-pair run with the missing word also reached that limit. For the first-output case, direct checking in groups of two reached the six-minute limit. Reusing the checks of the earlier wires reached a 1,536 MiB Lean allocation limit in one prototype. With a 2,048 MiB cap and a revised assembly, Lean accepted the 35 two-state declarations and the equality identifying all 70 second outputs. The kernel exhausted that cap at the final declaration that combines them, `firstCoverage`.

The changed-group commands use the same assertions and definitions as the corresponding groups in the full check. Each changes exactly one data declaration. In the first sample Lean found that the changed inventory no longer marks every listed output of a pair. In the second, Lean found that one state's required pair is absent. The two tests exercise the ordinary proof declarations.

The clean four-pair group depends on `[propext, Quot.sound]`. The clean two-state group depends on `[propext]`. The full first-output run also printed `[propext]` for `legalFirst` and `allSecondOutputs`. The combined declaration has no accepted axiom audit.

The 442-exclusion result still relies on Lean's compiler for the full shared inventory. The census claim that every marked output is reachable, and the count of 469 distinct pairs in this slice, remain numerical.

## Reproduce

With Lean 4.8.0 on the path, run [the script](check_kernel_inventory_slices.py) from the repository root.

~~~sh
python -B check_kernel_inventory_slices.py batch
python -B check_kernel_inventory_slices.py first
~~~

To check the ordinary groups containing the changed entries, use the following matched commands. The last command in each pair should fail.

~~~sh
python -B check_kernel_inventory_slices.py batch --affected-shard
python -B check_kernel_inventory_slices.py batch --affected-shard --plant
python -B check_kernel_inventory_slices.py first --affected-shard
python -B check_kernel_inventory_slices.py first --affected-shard --plant
~~~
