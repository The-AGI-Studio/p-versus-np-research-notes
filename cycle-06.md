# Cycle 6 · Finding a bad clause by reading the circuit

We tested whether reading a small circuit that supplies an assignment could reveal which rule the assignment breaks. In a model with 17 circuits, reading the circuit found every bad address and needed 14 clause checks to confirm them, compared with 98 for a full scan. The model reveals a shortcut for these deliberately simple circuits and leaves the general P versus NP problem open.

**Computation · 30 November 2026.**

## The two checks

[Cycle 5](cycle-05.md) gave an example where clause answers alone can hide a bad assignment. This time the checker can read the witness circuit. At address $`a`$, the same clause uses three distinct labels `00a`, `01a` and `10a`. The circuit supplies one bit at each label. It either always returns one or negates a conjunction that tests one particular address, ignoring the prefix.

The reference implementation evaluates the circuit on the three labels at every address and collects the addresses where all three results are zero. The structural implementation reads the circuit gates. A constant-one circuit has no violated clause. For a negated conjunction, the required value on each address bit is written in the corresponding literal. The implementation reads those literals, constructs the only address at which the conjunction is true, and checks the clause at that address.

| Quantity | Count |
| --- | ---: |
| Address widths tested | 1, 2 and 3 bits |
| Witness circuits | 3 valid, 14 invalid |
| Agreement with full scan | 17 of 17 |
| Clause checks by full scan | 98 |
| Clause checks by circuit inspection and confirmation | 14 |
| Most circuit nodes inspected for one witness | 5 |

For width $`q`$, the invalid witnesses in this family have $`q`$ literals, a conjunction and a negation. The shortcut sees those $`q+2`$ nodes and checks one address. These observations depend on a witness circuit that effectively writes out its own exceptional address. They leave open how to search an arbitrary composed decoder and witness circuit for a violation.

## Reproduce

~~~text
python -B check_witness_circuit.py
python -B check_witness_circuit.py --plant-wrong-address
~~~

Two clean runs agreed. The planted run substitutes address one for the true address zero, and the comparison fails.
