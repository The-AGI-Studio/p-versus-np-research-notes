# Cycle 38 · Where time goes in the shared-output check

We timed how Lean checks the possible outputs of progressively larger groups of wire pairs. At 64 pairs Lean spent about 174 seconds checking words with page reuse and under a second combining the pair facts with either statement. The timings concern a four-input circuit model and leave the general P versus NP question open.

## What we measured

The [128-pair replay](cycle-36.md) reached its 12-minute limit. Every pair in that slice has a zero first wire. Both orientations of a gate on such a pair produce only the all-zero word, the other word, its complement, or the all-ones word. The first 16, 32 and 64 pairs therefore need $`32`$, $`64`$ and $`128`$ distinct words, respectively.

In one Lean run we enlarge the same prefix twice and retain the already checked declarations. The clock marks the beginning and end of four phases. Lean checks that each added word is marked in the inventory, derives the individual pair facts, joins them into the search tree, and joins the same facts in a list of right wires. Each reported phase time sums only its intervals up to that prefix. The clock reads are outside the theorems. This is a single replay, and small differences between join times should be interpreted accordingly.

## Timing results

| Pairs | Words | Inventory pages | Direct word checks (s) | Word checks with page reuse (s) | Pair facts (s) | Tree joins (s) | List joins (s) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 32 | 2 | 239.406 | 14.371 | 0.055 | 0.130 | 0.067 |
| 32 | 64 | 2 | 473.888 | 14.491 | 0.115 | 0.275 | 0.139 |
| 64 | 128 | 22 | Incomplete at the 720-second run limit | 173.605 | 0.199 | 0.512 | 0.229 |

Pair and join columns use the page-reuse run. The direct run joins the first 16 pairs in 0.118 seconds as a tree and 0.048 seconds as a list. Its cumulative join times at 32 pairs are 0.247 and 0.100 seconds. The whole page-reuse run took 179.60 seconds and exited successfully. The clocked direct run stopped at 720.08 seconds, before it finished checking the additional words needed at 64 pairs. Its completed phase times are measurements, and the accepted results at 64 pairs are from the page-reuse run.

The first timing attempt wrote its markers to standard output and recovered none when it reached the wall-time limit. A follow-up with file output recorded no checkpoints before it was stopped. The reported runs write checkpoints from command elaboration and use the toolchain’s default thread setting. Runs overlapped on the same laptop, so the figures describe these observations rather than a controlled speed benchmark.

## Two statements of coverage

The tree statement says the predicate holds at every leaf of the inventory’s search tree. The list statement says it holds for every right wire in the corresponding list, with zero supplied as the left wire. The script builds both from the same prefix of recorded pairs. The list builds by adding one right wire at a time and stores it in reverse order. Any predicate that holds everywhere in one arrangement holds everywhere in the other because the pairs are the same. Both statements use the same membership and pair facts before their final joins.

The list statement is cheaper to assemble in this run. At 64 pairs it saves 0.283 seconds over the tree. The larger saving comes from changing how the same membership assertion is checked. The inventory stores 256-bit pages. For each occupied page Lean checks the array lookup once, then uses the quotient and remainder of the word index to check the required bit. At 32 pairs all 64 words still use the same two pages. The same tree and list coverage statements are accepted after the lookup is split this way.

Lean printed `[propext, Quot.sound]` for both `treeCovered64` and `listCovered64`. The clock commands do not occur in either theorem, and the declarations have no compiler-trust axiom. The experiment covers these zero-wire prefixes of the existing inventory.

## Planted error and reproduction

The matched page-reuse commands for 16 pairs differ in one data definition, the value of page zero. The clean version finished in 18.27 seconds and exited 0. Removing word 90 made Lean reject the assertion `pageValue0.testBit 90 = true` and exit 1 after 18.62 seconds.

Run [the timing script](time_shared_image_words.py) with Lean 4.8.0 on the path.

~~~sh
python -B time_shared_image_words.py --page-witnesses
python -B time_shared_image_words.py --page-witnesses --max-pairs 16
python -B time_shared_image_words.py --page-witnesses --max-pairs 16 --plant
python -B time_shared_image_words.py
~~~

The first command times the three prefixes with page reuse. The next two commands check the matched control, where the changed version should exit 1 because it removes word 90, first used by pair 16. The last command runs the direct comparison. Lean uses a 2,048 MiB cap, and each command has a 720-second wall-clock limit.
