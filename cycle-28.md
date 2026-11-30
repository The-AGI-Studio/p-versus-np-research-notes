# Cycle 28 · Testing the first circuit exclusion

We tested whether a truth table labelled unsafe can be built with three gates or fewer. In this four-input model, the full calculation found no such circuit, and Lean's kernel checked an initial part of the search. The calculation concerns one truth table, and the general P versus NP question remains open.

**Finite computation, kernel pilot and failed control · 30 November 2026.**

## Keep track of which gates can share wires

The first [Cycle 26](cycle-26.md) table is `??1110?000000101`. Filling rows 0, 1 and 6 with zeros gives packed word `0xa01c`, with the output of row $`i`$ in bit number `i`. The circuit has free input and constant wires, and each gate can use any two earlier wires with any binary Boolean operation.

The first gate has 70 distinct possible truth tables. After it, the second gate has 70 or 90 distinct possible truth tables, depending on which first table was available. In all there are 6,100 compatible first- and second-gate states. For each state the calculation tests the 64 ordered pairs of available inputs to the final gate, including equal inputs. A pair can produce the target only if the target is constant on every set of rows with the same two input bits. None of 390,400 pair occurrences meets that condition for `0xa01c`. The separate scalar circuit census agrees that the target is absent.

For the control, fill all three missing entries with ones. The resulting `0xa05f` has an explicit two-gate circuit. NAND of the second and fourth variable wires gives `0x5f5f`, then XOR with the first variable wire gives `0xa05f`. The calculation finds 764 compatible pair occurrences and rejects the proposed exclusion. Lean accepts the explicit circuit in its finite model.

## Reproduce

Run [the script](check_three_gate_exclusion.py) from the repository root. The second command is supposed to fail. The third command needs Lean 4.8.0 on the path and checks a prefix of the first-gate options with [the kernel verifier](ThreeGateExclusion.lean).

~~~text
python -B check_three_gate_exclusion.py
python -B check_three_gate_exclusion.py --plant
python -B check_three_gate_exclusion.py --lean --first-count 3
~~~

The baseline replay of one first output took 14 seconds. The revised duplicate check replayed three of the 70 first outputs in 32 seconds. The pilot stopped at its planned three-output prefix and reached no kernel limit. The numerical census covers all 70 first outputs. A kernel check of the full exclusion requires all 70 as well.
