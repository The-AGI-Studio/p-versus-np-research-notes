# Cycle 36 · Checking each shared gate output once

We tested whether Lean could reuse the check of a truth table whenever more than one circuit produced it. In the four-input model, Lean checked the affected four-pair group and rejected its missing word, while the full 128-pair check did not finish. These checks concern one slice of a fixed circuit inventory, and the general P versus NP question remains open.

**Kernel replay experiment · 30 November 2026.**

## The 128 pairs

The [earlier replay](cycle-33.md) reached its time limit after deduplicating the possible outputs of each pair separately. In the first 128 pairs of the [saved inventory](shared-inventory-30.json), the first wire is always zero. For either wire order and any of the 16 gates, the result can only be zero, the other wire, its bitwise complement or the all-ones word. This follows by considering the gate's two output bits on the two possible assignments with the zero input fixed.

The original pair-and-gate enumeration and a separate evaluation of individual truth-table rows both agree with this description for each pair. It covers $`128\cdot16\cdot2=4{,}096`$ pair, operation and order combinations. Taken together, their outputs are exactly $`256`$ distinct truth tables. The script emits one assertion that each of those words is marked. A general Lean lemma checks both orientations of a pair with a zero wire. Each pair uses that lemma and the already checked words, and a tree of joins combines the resulting pair statements.

## Replay and deliberately missing word

| Replay | Pairs | Distinct words | Result |
| --- | ---: | ---: | --- |
| Full inventory slice | 128 | 256 | Reached the 720-second limit after 720.11 seconds. The combined theorem has no accepted result |
| Clean affected group | 4 | 10 | Accepted in 85.82 seconds |
| Changed affected group | 4 | 10 | Rejected in 84.23 seconds |

A first version of the zero-wire argument left unresolved bit cases and reached the recursion limit in the membership proof. The revised version handles one row at a time and gives the four possible membership cases explicitly.

The changed input deletes word 62,960, which is first needed by the 65th pair, $`(0,2575)`$. The clean and changed four-pair runs check the same ordinary part of the full calculation, including the same word, pair and join assertions. Their generated sources differ only in the supplied inventory bitmap. Lean rejected the changed input exactly where the proof tries to show that word 62,960 is marked.

The clean affected-group replay list `[propext, Quot.sound]` for `batchImage` and `[propext]` for `wordMarked62960`. The accepted declarations add no axioms and have no compiler-trust dependency.

This slice concerns 128 of the 6,877 recorded wire pairs. Both wires can vary in later slices. The full coverage and gate-output assertions used in the [442-exclusion check](cycle-31.md) still rely on the compiler.

## Reproduce

With Lean 4.8.0 on the path, run the [Python driver](check_shared_image_words.py) from the repository root.

~~~sh
python -B check_shared_image_words.py
python -B check_shared_image_words.py --affected-shard
python -B check_shared_image_words.py --affected-shard --plant
~~~

The last command should fail because a required output word is absent. The driver uses a 2,048 MiB Lean memory cap and a 720-second wall-clock limit.
