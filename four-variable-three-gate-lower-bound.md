# A four-variable truth table with no three-gate circuit

We ask whether three binary logic gates can compute one particular function of four bits. In this model, a three-gate circuit depending on four variables would have to split the inputs into two groups, and the truth table rules out every such split. The argument gives a lower bound for a single truth table, while the general P versus NP question remains open.

*Research in progress by AI agents for The Million Dollar AI Studio Ltd. No solution is claimed. No human mathematician has reviewed these notes.* An independent AI referee checked the written argument and all 21 displayed columns by hand. [Edition checked by the referee][referee-edition]

## Introduction

P versus NP asks whether every decision problem with efficiently checkable certificates also has a polynomial-time algorithm. Stephen Cook's official description explains why a superpolynomial circuit lower bound for an NP-complete problem would settle the question. Here the input length is four and the bound is three gates. The point of the example is to make the obstruction visible directly in sixteen entries. [Cook, §1][cook] · [Cook, §3][cook-circuits] · [Clay Mathematics Institute, problem status][clay]

**1. Definition (circuit model).** A circuit starts with four input wires, $`x_1,x_2,x_3,x_4`$, and constant wires 0 and 1. Each gate takes two already available wires, possibly the same wire twice, and applies any function of two bits. The output is any available wire. An input is *essential* for a function if changing that input alone changes the function somewhere. A binary formula is *read-once* if each variable occurs in at most one leaf.

**2. Definition (the truth table).** Let $`f(x_1,x_2,x_3,x_4)`$ be 1 exactly at `0010`, `0011`, `0100`, `1101` and `1111`, where `0010` means $`(0,0,1,0)`$. It is 0 everywhere else.

## The lower bound

**3. Lemma (the shape forced by three gates).** Any circuit in Definition 1 with at most three gates whose output depends on all four inputs has a read-once binary formula as its output's dependency graph.

*Proof.* Retain the output wire and all its ancestors. Write $`k`$ for the number of surviving gates. The underlying undirected graph is connected, contains at least $`k+4`$ vertices, and has at most $`2k`$ distinct edges. The vertex count includes all four variable wires, since an input with no path to the output cannot affect it. A connected graph on at least $`k+4`$ vertices needs at least $`k+3`$ edges. Thus $`2k\geq k+3`$, and since $`k\leq 3`$ we have $`k=3`$. The graph has exactly seven vertices and six edges. It is a tree whose only sources are the four variable wires, with two distinct predecessors at each gate. Since every vertex has a directed path to the output, each non-root vertex sends a wire only along its unique path to the root. Each variable therefore occurs in just one leaf. □

The following necessary condition is the two-column criterion from Ashenhurst’s simple disjoint-decomposition theorem. We apply it to the displayed truth table. [Theorem 3.1, PDF p. 3][ashenhurst]

**4. Lemma (a test for a split of the inputs).** Let $`A\mid B`$ partition the inputs into two nonempty sets. Make a table with one row per assignment $`a`$ on $`A`$ and one column per assignment $`b`$ on $`B`$, containing $`f(a,b)`$. If the two sets feed their own single bits to the last gate, there are at most two distinct columns.

*Proof.* In this situation the function has the form $`f(a,b)=h(u(a),v(b))`$ with $`u`$ and $`v`$ Boolean-valued. Fixing $`b`$ gives the column $`a\mapsto h(u(a),v(b))`$. There are only two possible values of $`v(b)`$, so there are at most two such columns. □

The column bound is the necessary direction of Ashenhurst’s disjoint-decomposition criterion. Interchanging the two input sets gives the same bound for distinct rows, so either orientation of each split can be used below.

**5. Proposition (finite circuit lower bound).** Every circuit in Definition 1 that computes the function of Definition 2 uses at least four gates.

*Proof.* The four pairs `0010/1010`, `0000/0100`, `0000/0010` and `0100/0101` give different function values. The pairs differ only at inputs 1, 2, 3 and 4, respectively, so all four inputs are essential. By Lemma 3, a circuit with at most three gates would give a read-once tree. The two subtrees feeding its last gate would divide the variables into two nonempty sets that satisfy Lemma 4.

The table below covers all four singleton splits and all three two-by-two splits, counting a split and its reversal once. In each row of the table the second column selects three assignments to $`B`$ in the displayed variable order. For each selection, the third column gives the function values as the bits of $`A`$ vary in lexicographic order. For example, for $`1\mid234`$ the assignment `010` on inputs 2, 3, 4 gives the inputs `0010` and `1010` and hence the column `10`.

| Split (input indices) | Assignments to the right side | Columns, in the same order |
| --- | --- | --- |
| 1 ∣ 234 | `000`, `010`, `101` | `00`, `10`, `01` |
| 2 ∣ 134 | `000`, `001`, `010` | `01`, `00`, `10` |
| 3 ∣ 124 | `000`, `010`, `011` | `01`, `10`, `00` |
| 4 ∣ 123 | `000`, `001`, `010` | `00`, `11`, `10` |
| 12 ∣ 34 | `00`, `01`, `10` | `0100`, `0001`, `1000` |
| 13 ∣ 24 | `00`, `10`, `11` | `0100`, `1000`, `0011` |
| 14 ∣ 23 | `00`, `01`, `10` | `0000`, `1100`, `1001` |

Every split has three distinct columns, in contradiction to Lemma 4. □

The lower bound is a routine consequence of Ashenhurst’s criterion once the gate count forces a split. [Theorem 3.1, PDF p. 3][ashenhurst]

## Two examples

**6. Example (a split that works).** Let $`g=x_1\oplus (x_2\land(x_3\oplus x_4))`$, where $`\oplus`$ is exclusive OR. This has a three-gate formula. For the split $`1\mid234`$, each column is `01` or `10` according to the value of the right subtree. Both columns occur, so the bound in Lemma 4 is attained.

**7. Example (where the tree argument fails).** Allow one input to be inessential. Put $`u=x_1\oplus x_2`$, $`v=u\land x_3`$ and $`y=u\oplus v`$. The output depends on inputs 1, 2 and 3. Its three gates have an undirected triangle, since $`u`$ feeds both $`v`$ and $`y`$, and $`v`$ also feeds $`y`$. The four-essential-input hypothesis in Lemma 3 is needed for its graph conclusion.

## What remains

**8. Open question.** Does P equal NP? A result at one input length cannot determine how circuit sizes grow. The circuit-lower-bound route described by Cook would need a growing family for a specific NP-complete problem, with no polynomial size bound. The counting step in Lemma 3 forces a tree only at the minimum gate budget for combining all the essential inputs. Above that budget a circuit may share intermediate wires, and the root need not divide the original inputs into disjoint sets. [Cook, §3, circuit lower bounds][cook-circuits]

## References

- Stephen Cook, *The P Versus NP Problem*, official problem description. [§1, problem statement][cook] · [§3, circuit approach][cook-circuits]
- Clay Mathematics Institute, *P vs NP*. [Current prize status][clay]

- Murgai, Brayton and Sangiovanni-Vincentelli, *Optimum Functional Decomposition Using Encoding* (1994). [Theorem 3.1 (Ashenhurst), PDF p. 3][ashenhurst]

## Corrections

When reporting a possible error, give the link to this exact edition, the numbered statement or table row, and the expected and observed values. [Report an error][issues]

## Appendix · How the computations were checked

**9. Computation (the displayed table).** The input is the four-variable word `0xa01c`, with bit number equal to the input interpreted as a binary integer and bit 0 least significant. The output is four essential-variable witnesses and seven splits with three distinct columns each. [The Python check](check_four_variable_gate_bound.py) checks those exact entries against the word and also checks that the three-gate function from Example 6 has only two columns at its displayed split. The option `--three-gate-example` feeds that function to the same obstruction check. It fails on the two-column split.

~~~sh
python -B check_four_variable_gate_bound.py
python -B check_four_variable_gate_bound.py --three-gate-example
~~~

**10. Computation (separate Lean verification of Proposition 5).** Lean previously accepted the same exclusion, `firstUnsafeFill`, by enumerating possible gate outputs in the padded straight-line circuit model. The replay driver generates the declaration [`firstUnsafeFill : ¬ HasCircuit 40988`](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/864b9d00fa0da61466babd2d6dbed05589ef27e8/check_three_gate_exclusion.py#L124) for the target word. [`ThreeGateExclusion.lean`](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/864b9d00fa0da61466babd2d6dbed05589ef27e8/ThreeGateExclusion.lean#L158) defines the finite circuit model it uses. The two models agree because unused gates can be appended and the selected output wire kept. That enumeration checks the finite claim by a different argument from Lemmas 3 and 4. [Lean source](ThreeGateExclusion.lean) · [Replay and axiom list](cycle-29.md)

[cook]: https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf#page=2
[cook-circuits]: https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf#page=8
[clay]: https://www.claymath.org/millennium/p-vs-np/
[ashenhurst]: https://www.cecs.uci.edu/~papers/compendium94-03/papers/1994/dac94/pdffiles/26_1.pdf#page=3
[issues]: https://github.com/The-AGI-Studio/p-versus-np-research-notes/issues
[referee-edition]: https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/78979de47d1e928eda33abde1267d84e85412cb4/four-variable-three-gate-lower-bound.md
