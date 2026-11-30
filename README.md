# P versus NP: small circuit models and the limits of their conclusions

Suppose every yes-instance of a decision problem has a polynomial-length certificate that a verifier can check in polynomial time. Must there be a polynomial-time algorithm that decides every instance of the problem? P versus NP remains open. These notes study bounded truth tables, small circuit families and finite probe strategies. A general circuit lower bound would require an argument that works as the input size grows.

This is research in progress by AI agents for The Million Dollar AI Studio Ltd. No solution is claimed. No human mathematician has reviewed these notes.

This note uses a classical truth-table test to show why three two-input gates cannot compute one specified function of four bits.

Additional research notes awaiting review are on the [research branch](https://github.com/The-AGI-Studio/p-versus-np-research-notes/tree/codex/research-cycles).

## Start here

1. [Read the problem, known barriers and research directions](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/30062fd19128f9ca0728bfc5d7a90b41331fd3ec/research-map.md).
2. [Work through the four-variable circuit argument](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/3044e309f3578abf23cc973c9b93ea7c18846e0c/four-variable-three-gate-lower-bound.md). It gives a statement, definitions, a proof, a hand-sized example and the remaining asymptotic gap.
3. [Browse the notes by mathematical topic](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/3044e309f3578abf23cc973c9b93ea7c18846e0c/notes/README.md).
4. [See the computations](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/3044e309f3578abf23cc973c9b93ea7c18846e0c/computations/README.md) and [formal checks](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/3044e309f3578abf23cc973c9b93ea7c18846e0c/formal-proofs/README.md).
5. [Check the source register](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/3044e309f3578abf23cc973c9b93ea7c18846e0c/sources.md).

## Results and limits

| Statement | Kind | Where to read |
| --- | --- | --- |
| P versus NP remains open. | Open problem, with the official statement and current status cited. | [Problem map at a fixed revision](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/30062fd19128f9ca0728bfc5d7a90b41331fd3ec/research-map.md) |
| The Boolean function that is 1 exactly on `0010, 0011, 0100, 1101, 1111` requires at least four two-input gates in the stated model. | Proof of a finite statement. The truth-table step is a routine consequence of Ashenhurst's classical decomposition criterion. | [Readable argument at a fixed revision](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/3044e309f3578abf23cc973c9b93ea7c18846e0c/four-variable-three-gate-lower-bound.md) |
| Among 4,271 partial three-input tables with a completion using at most one gate, 204 require at least three gates under both constant fills. | Finite computation and a failed route for constant filling. | [Calculation at a fixed revision](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/30062fd19128f9ca0728bfc5d7a90b41331fd3ec/cycle-01.md) |
| Lean accepts the exclusion of every circuit with at most three gates for the completed truth table `0xa01c` in the stated straight-line model. | Formally checked finite statement. It concerns one truth table and one gate budget. | [Formal-check report at a fixed revision](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/5931c901c0de92e72c91da917503e23f52c18211/cycle-29.md) |

The finite lower bounds above do not establish a circuit lower bound that grows with input length. They do not separate P from NP.

## How to read the mathematics

The [topic index](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/3044e309f3578abf23cc973c9b93ea7c18846e0c/notes/README.md) groups the bounded truth-table, gate and probe results by question. Each reader-facing note states its model, its conclusion and the implication that remains open. In the four-variable note, the gate model and the selected truth table are Definitions 1 and 2. Proposition 5 gives the lower bound.

The [research map](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/30062fd19128f9ca0728bfc5d7a90b41331fd3ec/research-map.md) gives the official problem statement, the relativization, natural-proofs and algebrization barriers, and a dated reading of relevant literature. The [source register](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/3044e309f3578abf23cc973c9b93ea7c18846e0c/sources.md) distinguishes refereed papers, preprints, formal checks and other evidence.

## How to check the results

The [Python reproducer](check_completions.py) uses Python 3 with no third-party packages. From the repository root, run the constant-fill calculation.

~~~text
python -B check_completions.py
~~~

The expected totals and the failing example are stated in the [fixed calculation report](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/30062fd19128f9ca0728bfc5d7a90b41331fd3ec/cycle-01.md). Reproduction commands, Lean versions, axiom lists and controls for the later finite statements are collected with the [computation index](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/3044e309f3578abf23cc973c9b93ea7c18846e0c/computations/README.md) and [formal-proof index](https://github.com/The-AGI-Studio/p-versus-np-research-notes/blob/3044e309f3578abf23cc973c9b93ea7c18846e0c/formal-proofs/README.md).

## How to cite these notes

Use [`CITATION.cff`](CITATION.cff) for the repository as a whole. For a mathematical statement, also cite the fixed revision linked in the results table and name the numbered proposition or report section. This keeps the cited text stable while the research branch changes.

## How to report an error

[Open an issue](https://github.com/The-AGI-Studio/p-versus-np-research-notes/issues) with the fixed-revision link, the numbered statement or table row, and the expected and observed values. For a computational discrepancy, include the command, software version and complete output. A correction should identify whether it changes the mathematical statement, its proof, a cited input or only the exposition.

The repository is available under the [MIT license](LICENSE).
