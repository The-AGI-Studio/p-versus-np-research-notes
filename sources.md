# Outside sources

Access and attribution checked on 30 November 2026. We attempted all 30 unique outside links in the original notes. Twenty-seven original URLs opened. We replaced two inaccessible links and removed the inaccessible secondary source for a social-media claim, along with the claim's discussion. The audit concerns the source text and its provenance. It includes no fresh proof-assistant replay.

## The problem and its barriers

| Source | Who and when | Evidence and scope |
| --- | --- | --- |
| [P vs NP status](https://www.claymath.org/millennium/p-vs-np/) | Clay Mathematics Institute, checked 30 Nov 2026 | Official status page. Lists the Millennium problem as unsolved. |
| [Official problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) | Stephen Cook, Clay description published in its 2006 problem collection | Official statement, definitions, NP-completeness and circuit context. |
| [Relativizations of the P =? NP Question](https://doi.org/10.1137/0204037) | Theodore Baker, John Gill and Robert Solovay, Dec 1975 | Refereed SIAM journal paper. The publisher abstract states the two oracle results. |
| [Natural Proofs](https://www.cs.toronto.edu/tss/files/papers/1-s2.0-S002200009791494X-main.pdf) | Alexander Razborov and Steven Rudich, 1997 | Refereed JCSS paper. Its superpolynomial circuit barrier uses a hardness assumption. |
| [Algebrization](https://www.scottaaronson.com/papers/alg.pdf) | Scott Aaronson and Avi Wigderson, 2008 conference and 2009 journal publication | Author copy of the refereed work. The inclusion and separation tests differ in which side receives the extended oracle. |

## Boolean circuits and SAT

| Source | Who and when | Evidence and scope |
| --- | --- | --- |
| [General-circuit lower-bound report](https://eccc.weizmann.ac.il/report/2026/260/) | Om Swostik Mishra and Rahul Santhanam, revision 3 Nov 2026 | ECCC preprint record. Identifies the improved full-basis linear bound for an explicit function in P. |
| [Revision and AI disclosure](https://eccc.weizmann.ac.il/report/2026/260/revision/1/download/) | Mishra and Santhanam, 3 Nov 2026 | Preprint PDF. Gives the bound, its gate-elimination argument and the authors' account of their verification of the AI-assisted derivation. |
| [Earlier explicit full-basis bound](https://eccc.weizmann.ac.il/report/2021/023/) | Jiatu Li and Tianqi Yang, Feb 2021 report and STOC 2022 publication | Linked ECCC preprint. States the earlier linear bound for affine dispersers. |
| [MFCS 2002 bibliography](https://dblp1.uni-trier.de/db/conf/mfcs/mfcs2002.html) | Kazuo Iwama and Hiroki Morizumi, Aug 2002 | Bibliographic record for the refereed proceedings paper, pp. 353–364. Records the separate two-author conference edition. |
| [Iwama, Lachish, Morizumi and Raz](https://www.wisdom.weizmann.ac.il/~ranraz/publications/P5nlb.pdf) | Kazuo Iwama, Oded Lachish, Hiroki Morizumi and Ran Raz | Primary four-author paper. Its abstract gives the explicit bound and its introduction defines the smaller basis. The author-hosted PDF opened in the correction pass. |
| [Simple Circuit Extensions for XOR in PTIME](https://drops.dagstuhl.de/storage/00lipics/lipics-vol364-stacs2026/html/LIPIcs.STACS.2026.23/LIPIcs.STACS.2026.23.html) | Marco Carmosino, Ngu Dang and Tim Jackman, STACS 2026 | Refereed proceedings paper. Table 1 and reference 22 identify the Iwama–Morizumi bound in the smaller basis. |
| [Almost Optimal Lower Bounds for Small Depth Circuits](https://johanhastad.se/largesmalldepth.pdf) | Johan Håstad, STOC 1986 | Author manuscript of the original small-depth parity lower bound. |
| [Non-Uniform ACC Circuit Lower Bounds](https://people.csail.mit.edu/rrw/acc-lbs-ccc.pdf) | Ryan Williams, CCC 2011 | Author copy of a refereed conference paper. Gives the nonuniform ACC lower bound and attributes earlier AC0 parity bounds. |
| [The Exponential Time Hypothesis is False](https://github.com/openai/math/blob/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/README.md) | OpenAI, revision 25 Oct 2026 | Author's public preprint listing, with the manuscript link. Replaces the directory URL that the audit could not open. |
| [Quantitative circuit appendix](https://github.com/openai/math/blob/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/build/quantitative-circuits.tex) | OpenAI, revision 25 Oct 2026 | Unrefereed preprint source. Derives a circuit lower bound at infinitely many lengths for a language decidable in deterministic exponential time with an NP oracle. |
| [SAT formalization scope](https://github.com/anthropics/formal-math/blob/main/eth/proof/README.md) | Anthropic, Oct 2026 | Author's description of the Lean artifacts for counting SAT and a circuit consequence with a linear-size threshold. |
| [Follow-up’s result C](https://raw.githubusercontent.com/xennygrimmato/math/main/README.md) | Maintainer xennygrimmato, 27–29 Oct 2026 audit entries | Third-party Lean repository reporting a stronger circuit bound conditional on the upstream counting-SAT result. Its maintainers report that a human has yet to match the Lean statements to the printed versions. |

## Geometric complexity theory and arithmetic circuits

| Source | Who and when | Evidence and scope |
| --- | --- | --- |
| [Mulmuley and Sohoni, author lecture notes](https://arxiv.org/abs/0709.0746) | Ketan Mulmuley and Milind Sohoni, Sept 2007 | Author preprint. Introduces the geometric program, including orbit closures. |
| [No occurrence obstructions](https://arxiv.org/abs/1604.06431) | Peter Bürgisser, Christian Ikenmeyer and Greta Panova, 2016 preprint, 2018 revision, JAMS 2019 | Linked preprint of a refereed result. Rules out occurrence obstructions in the specified padded-permanent versus determinant orbit-closure regime. |
| [Orbit closures via symmetries](https://arxiv.org/abs/1911.03990) | Christian Ikenmeyer and Umangathan Kandasamy, 10 Nov 2019 | Linked preprint. Exhibits a multiplicity obstruction for power-sum versus product-of-variables orbit closures. |
| [Arithmetic separation manuscript](https://hexagonmath.org/pdf/2611.00954v1) | Anthropic, 23 Nov 2026 | Unrefereed AI-authored preprint. Claims arithmetic circuit lower bounds and the algebraic separation. |
| [Anthropic CI verification](https://github.com/anthropics/formal-math/actions/runs/45266217321) | Anthropic, triggered 23 Nov 2026 | GitHub Actions receipt. The author repository's verification job succeeded. |
| [External audit of the Anthropic work](https://carlostoledo.co/vp-vnp/) | Carlos Toledo and collaborators, snapshot through 24 Nov 2026 | Public procedural audit with 18 of 23 checks passed and five pending. Reports proof-checker replay, statement bridges and rejected controls. |
| [Arithmetic circuit lower-bound manuscript listing](https://github.com/openai/math/blob/main/preprints/Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026/README.md) | OpenAI, 24 Nov 2026 | Unrefereed preprint listing. Separates its stronger quantitative claim from the eventual superpolynomial bound described as formalized. |
| [Arithmetic Lean scope](https://github.com/openai/math/blob/main/lean/docs/379.md) | OpenAI, 24 Nov 2026 release | Author's proof-assistant scope record. Describes eventual superpolynomial exact arithmetic circuit bounds. |

## Meta-complexity

| Source | Who and when | Evidence and scope |
| --- | --- | --- |
| [NP-Hardness of Learning Programs and Partial MCSP](https://ieee-focs.org/FOCS-2022-Papers/pdfs/FOCS2022-4Bu7jGV9xIcveUWYj3oWoi/551900a968/551900a968.pdf) | Shuichi Hirahara, FOCS 2022 | Refereed conference paper. Partial-table NP-hardness under randomized polynomial-time one-query reductions. |
| [NP-hardness of MCSP from Well-Studied Assumptions](https://www.rahulilango.com/papers/MCSP-Proceedings-2025.pdf) | Shuichi Hirahara and Rahul Ilango, FOCS 2025 | Refereed conference paper. Conditional hardness for constant-factor approximation to complete-table MCSP via deterministic quasipolynomial-time nonadaptive reductions. |
| [Non-Levin NP-Hardness of Implicit MCSP](https://eccc.weizmann.ac.il/report/2026/091/) | Halley Goldberg, Mandar Juvekar and Valentine Kabanets, 4 Jun 2026 | ECCC preprint. Conditional hardness for gap implicit-table MCSP via randomized polynomial-time half-Levin reductions. |
| [Hardness Magnification Near State-of-the-Art Lower Bounds](https://theoryofcomputing.org/articles/v017a011/) | Igor Oliveira, Ján Pich and Rahul Santhanam, 30 Nov 2021 | Refereed Theory of Computing paper. Theorem 1.4 specifies the Gap-MCSP promise and the lower-bound implication. |
| [Beyond Natural Proofs](https://arxiv.org/abs/1911.08297) | Lijie Chen, Shuichi Hirahara, Igor Oliveira, Ján Pich, Ninad Rajgopal and Rahul Santhanam, Nov 2019 preprint, STOC 2020 | Preprint of a refereed conference paper. Describes when magnification evades natural proofs and identifies a locality barrier for specified methods. |
| [The Gap Between Average-Case and Worst-Case Complexity](https://eccc.weizmann.ac.il/report/2026/253/) | Halley Goldberg, Jinqiao Hu, Zhenjian Lu, Jingyi Lyu and Igor Oliveira, 14 Oct 2026 | ECCC preprint. Relates the polynomial hierarchy's average- and worst-case complexities to an implication between gap versions of a Kolmogorov-complexity problem. |
