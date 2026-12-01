# Cycle 39 · Comparing the read-once counts with published tables

We checked the counts of four- and five-input functions that can be written using each of their inputs once. The published table and a separate published formula both give 2,154 and 56,946 in this model, exactly as our census did. The agreement checks those finite counts, and the general P versus NP question remains open.

## Match the definitions before comparing the numbers

An essential input is one whose value can change the output when all the other inputs are held fixed. The [read-once note](notes/read-once-circuit-threshold.md) counts functions of labelled inputs, with every input essential, over arbitrary two-input Boolean gates. Kodandapani and Seth call a function *nondegenerate* when every input is essential. Their AOEN column counts the functions that can be realized without fan-out by AND, OR, exclusive OR and NOT gates. Use the nondegenerate subcolumn, $`F_{ND}(n)`$. [Kodandapani and Seth, *On Combinational Networks with Restricted Fan-Out* (1978), section III and Table II, printed pp. 313–315](https://oeis.org/A005736/a005736.pdf?b%27%27=#page=8) · [University of Nebraska–Lincoln publication record](https://digitalcommons.unl.edu/csearticles/42/).

The two gate sets give the same functions for this comparison. Every binary operation depending on both inputs is a signed conjunction or an exclusive OR with a possible output negation. Either form uses each input just once. Conversely, each of AND, OR and exclusive OR is an allowed two-input gate. Negations can be absorbed into the neighboring gates. In a fan-out-free output tree in the AOEN model, a variable feeds at most one occurrence. The comparison concerns which functions admit such trees. An AOEN tree may count explicit NOT gates differently when measuring its size.

| Essential inputs | Published read-once count | Published count of all essential tables | Difference |
| ---: | ---: | ---: | ---: |
| 4 | 2,154 | 64,594 | 62,440 |
| 5 | 56,946 | 4,294,642,034 | 4,294,585,088 |

The read-once counts appear directly in the AOEN, $`F_{ND}`$ subcolumn of Table II. The counts of all tables depending on every input appear directly in the $`k=\ell=2`$ block of Couceiro, Lehtonen and Waldhauser’s Table 1, in the column for $`U_{nn}^{k\ell}`$ defined in section 6. The differences are the lower-bound counts from our read-once threshold. We found the two input columns separately in those papers and obtained the differences by subtraction. Searches for the two differences together, and the low-input tables and exact formula cited here, yielded no direct printed listing of the differences. [Couceiro, Lehtonen and Waldhauser, *Decompositions of Functions Based on Arity Gap* (2012), section 6 and Table 1, PDF pp. 8 and 11](https://www.math.u-szeged.hu/~twaldha/cikkek/2012_2.pdf#page=11).

## A second published count

Zubkov’s exact equation (3) counts functions that have a read-once formula over the full binary basis. For a partition $`M=(q_1,\ldots,q_k)`$ of $`n-1`$, it gives the term $`2^{n-k}P(M)\prod_{i=1}^k F_{q_i+4}`$, where $`F_j`$ is a Fibonacci number. The coefficient $`P(M)`$ sums the weights of the partition paths from (1). Increasing a part of value $`q`$ has weight $`(q+1)`$ times its multiplicity. Appending a part of size one has weight equal to the current sum of the parts minus their number plus one. The script evaluates the two sums with integer arithmetic and gets the same counts as the table and our enumeration. [Zubkov, *Refined Estimates of the Number of Repetition-Free Boolean Functions in the Full Binary Basis* (2010), Definitions 1–3, Lemma 1 and equation (3), printed Russian ed. pp. 721–723](https://www.mathnet.ru/php/getFT.phtml?jrnid=mzm&option_lang=eng&paperid=8720&what=fullt#page=3).

## Check the comparison

From the repository root, run the [Python script](check_published_read_once_counts.py) with the standard library.

~~~sh
python -B check_published_read_once_counts.py
python -B check_published_read_once_counts.py --include-inessential
~~~

The second command deliberately reads the adjacent AOEN total column, which also includes functions that ignore at least one input. It gives 2,680 and 68,968, so the script rejects both comparisons and exits with status 1. This catches a column-selection error even though both wrong values were copied accurately.
