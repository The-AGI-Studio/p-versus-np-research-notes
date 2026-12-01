# The read-once threshold for four- and five-variable Boolean circuits

We asked when counting wires can rule out the smallest possible circuit for a function of four or five bits. In this model, a circuit reaches that minimum exactly when its function can be written as a formula that uses each input once. This classifies a finite gate threshold, and the general P versus NP question remains open.

> No human mathematician has reviewed this note. The classification follows from the counting and decomposition arguments below. The published theorems are cited at their statements, and the numerical census is reproducible in the appendix.

## 1. The threshold

A variable is **essential** if changing just that variable changes the function on some input. A circuit is a directed acyclic graph. Each gate may compute any Boolean function of two inputs, and a wire may feed several gates or both inputs of one gate. Constants are available for free. The output may be any available wire. Write $`C(f)`$ for the minimum number of gates that compute the full truth table of $`f`$.

**Statement 1 (counting argument).** For a Boolean function with $`n\ge 2`$ essential variables, $`C(f)\ge n-1`$. Equality holds exactly when $`f`$ has a read-once formula over arbitrary two-input Boolean operations. A read-once formula has one leaf for each essential variable and no repeated variable. A leaf may be a variable or its negation.

Keep only the ancestors of the output, including the output itself. If there are $`k`$ surviving gates, the underlying undirected graph is connected and has at least $`n+k`$ vertices because every essential input reaches the output. It has at most $`2k`$ distinct edges because each gate has two input slots. Connectedness gives $`2k\ge n+k-1`$.

At equality the graph has exactly $`n+k`$ vertices and $`2k`$ edges. There is no constant vertex and each gate has two distinct predecessors. The graph is a tree. Each vertex has a directed path to the output, so the unique undirected path to the output is also that directed path. In particular, no vertex has two outgoing edges within the tree. Reading from the output toward the inputs gives a read-once formula. Conversely, such a binary tree has $`n-1`$ internal gates. Each negated leaf can be absorbed into its parent gate by changing that gate's truth table.

## 2. Which tables exceed the threshold?

**Statement 2 (recursive characterization).** A function depending on all its variables has a read-once formula exactly when the following test accepts it. For a singleton, accept either literal. For two or more variables, accept if at least one split into nonempty sets $`A,B`$ satisfies both conditions.

1. The truth-table matrix with assignments to $`A`$ indexing the rows and assignments to $`B`$ indexing the columns has exactly two distinct rows and exactly two distinct columns.
2. The two Boolean functions that identify those row and column classes both pass the test on their respective variables. Either labelling of the two classes works.

For necessity, the root of a read-once formula has subtrees on disjoint sets $`A`$ and $`B`$. Let their output bits be $`u(a)`$ and $`v(b)`$. Two assignments with the same $`u(a)`$ give identical rows, and likewise for $`v(b)`$ and columns. There must be two classes on each side because the function has essential variables on both sides. The row and column class bits therefore agree with the subtree outputs up to negation. Negation preserves the read-once property by changing the truth table at the root of a subtree, or by changing the sign of a singleton literal.

For sufficiency, use the two accepted formulas to compute the class bits. The matrix entry is constant on each pair of classes. To see this, change the row assignment first within its class, which preserves every entry in that row, and then change the column assignment within its class. The four resulting values define one two-input gate. Every variable of each side remains essential to its class bit, since otherwise changing that variable could never affect the original matrix entry. Thus the two subtree formulas together with that gate form a read-once formula.

**Statement 3 (four- and five-variable consequence).** There are seven unordered nontrivial splits for four variables and fifteen for five. For an all-essential four-variable table, failing the recursive test gives $`C(f)\ge 4`$. For an all-essential five-variable table, it gives $`C(f)\ge 5`$. Passing the test gives equality at three and four gates respectively. For a table with inessential variables, apply the same statement to its essential inputs if it has at least two. Fixing the unused inputs to constants and adding unused inputs back preserve its gate complexity in this model. A constant or an unnegated single variable is already a wire. A negated single variable needs one gate.

The root split is the truth-table obstruction that appears in the [four-variable example](../four-variable-three-gate-lower-bound.md). If every split has three distinct rows or columns, the test can reject without descending. A split passing the first condition still needs both smaller tests.

## 3. Two examples and the limit of the argument

**Accepted example.** Parity on four or five variables splits at any input. On either side of a split, the two classes are even and odd parity assignments. The recursion reduces to single literals. The minimum is three gates for four variables and four gates for five.

**Rejected example.** Let $`f`$ take value one exactly on the input strings `0010`, `0011`, `0100`, `1101` and `1111`, as in the [four-variable example](../four-variable-three-gate-lower-bound.md). It depends on all four inputs, and the displayed three columns for each of the seven splits rule out a read-once formula. Now let $`F(x_1,x_2,x_3,x_4,x_5)=f(x_1,x_2,x_3,x_4)\oplus x_5`$. At the split isolating $`x_5`$, the two rows are $`f`$ and its complement, and the columns have patterns 01 and 10. The first condition succeeds. The class bit on the four-variable side is $`f`$ up to complement, so the second condition fails for that split.

In fact no split can lead to a read-once formula for $`F`$. If it had one, fixing $`x_5=0`$ and simplifying would give a read-once formula for $`f`$. To simplify, propagate constants through the tree. A gate with one constant input either becomes constant or becomes a unary Boolean operation on its remaining input. Drop identity gates and absorb a negation into the next gate, or into the literal or root gate of the remaining subtree. Each remaining essential variable still occurs once. This would contradict the four-variable example, so $`C(F)\ge 5`$.

**Limit.** At $`k=n`$ the wire count allows one extra edge above that of a tree. For example, let $`u=x_1\oplus x_2`$ and compute $`(u\land x_3)\lor(u\land x_4)`$ with three more gates. The two middle gates share $`u`$. This example shows what the counting argument permits at four gates. The same function also has a factored three-gate formula. When the recursive test rejects, the count alone leaves the gate minimum above its threshold undetermined.

## 4. Classical context and the open question

**Cited.** Ashenhurst's disjoint-decomposition criterion says that one side of a split can be replaced by a single Boolean value precisely when its decomposition chart has at most two distinct column patterns. Applying that criterion on either side gives the row and column test used here. The recursive characterization also asks whether those two bits can themselves be computed by read-once formulas. [Murgai, Brayton and Sangiovanni-Vincentelli, *Optimum Functional Decomposition Using Encoding* (1994), Theorem 3.1, PDF page 3](https://www.cecs.uci.edu/~papers/compendium94-03/papers/1994/dac94/pdffiles/26_1.pdf#page=3).

**Cited.** A stronger explicit lower bound in the full two-input basis comes from gate elimination. Blum gives a family with $`n`$ data inputs and logarithmically many additional inputs, and obtains at least $`3n-3`$ gates. The theorem also applies with our convention of free constants and repeated wires. A gate with a constant input or two copies of the same input computes a constant or a unary operation, so it can be simplified away by propagating the constant or absorbing the unary operation into its successors. A negated output can be absorbed into the last surviving gate for a function depending on at least two inputs. [Blum, *A Boolean Function Requiring 3n Network Size* (1984), sections 2–3 and Theorem 3.1, p. 340](https://sites.math.rutgers.edu/~zeilberg/akherim/blum83.pdf#page=4).

**Classical counting argument.** Cook credits Shannon's counting argument for the result that almost all Boolean functions require exponentially many gates. Blum also recalls this count for the full two-input basis. One way to see it with the convention here is to encode a circuit of at most $`s`$ gates by padding with unused gates and ordering the gates topologically. There are at most $`(n+s+2)[16(n+s+2)^2]^s`$ codes. A code specifies an output, then an ordered pair of wires and one of 16 operations for each gate. With $`s=\lfloor 2^n/(4n)\rfloor`$, the base-two logarithm of that count is at most $`(1/2+o(1))2^n`$. Since there are $`2^{2^n}`$ Boolean functions, the fraction computed by those codes tends to zero. [Cook, section 3, PDF page 8](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf#page=8) · [Blum (1984), section 1, p. 337](https://sites.math.rutgers.edu/~zeilberg/akherim/blum83.pdf#page=1).

**Open.** These comparisons give an explicit linear lower bound and a much larger lower bound for almost all truth tables. Showing that a language in NP requires superpolynomial circuit size would separate P from NP, since polynomial-time algorithms have polynomial-size circuits. Neither the census below nor these classical comparisons supply such a language. [Cook, *The P versus NP Problem*, section 3, PDF page 8](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf#page=8).

## Appendix. Counting the tables

**Computation.** For labelled input positions the exact census is as follows. All three count columns concern tables that depend on every listed input.

| Inputs | All-essential tables | Read-once tables | Tables at or above the stated lower bound |
| ---: | ---: | ---: | ---: |
| 4 | 64,594 | 2,154 | 62,440 at four gates |
| 5 | 4,294,642,034 | 56,946 | 4,294,585,088 at five gates |

Inclusion–exclusion gives the first count as $`\sum_{j=0}^{n}(-1)^j\binom{n}{j}2^{2^{n-j}}`$. For the second count, start with both literals at each singleton. For each split of a larger variable set, combine each pair of already generated child tables by the ten binary Boolean operations that use both inputs. Of the sixteen operations, two are constant and four use just one input. An operation that ignored a child would make all its variables inessential. Conversely, each child takes both values and its variables are disjoint from those of the other child, so an operation that uses both children preserves every essential variable. Take the union of distinct tables. Every generated table is read-once by construction, and every read-once table occurs by considering its root split. The last column subtracts the read-once count from the essential count.

**Published counts.** Both read-once counts and both all-essential totals appear in published tables. The differences in the last column follow by subtraction. The [source comparison](../cycle-39.md) cites the exact rows and evaluates a separate published formula.

The generator also checks that every generated table depends on all its listed variables. At four inputs a separate implementation applies Statement 2 to all 65,536 truth tables and agrees on the full set of accepted all-essential tables. The five-input run generates the read-once class and uses the inclusion–exclusion total. The mathematical arguments in the note have no separate machine formalization.

Run the [reproduction script](../check_read_once_threshold.py) from the repository root with `python -B check_read_once_threshold.py`. The deliberately incomplete test, `python -B check_read_once_threshold.py --top-only`, must exit with status 1 because accepting the top split alone incorrectly accepts the five-variable example.
