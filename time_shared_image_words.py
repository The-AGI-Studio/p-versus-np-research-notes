"""Time reusable word, pair and coverage checks for nested zero-wire slices."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from check_shared_circuit_inventory import ROOT, pages_for, read_certificate
from check_shared_image_words import (
    CHECKS, MEMORY_MIB, PRELUDE, assemble_slice, outputs_with_zero, pair_declaration,
)


SIZES = (16, 32, 64)
TIME_LIMIT = 720
STAMP = re.compile(r"^PVSNP_TIMING (start|words|pairs|tree|list) (16|32|64) (\d+)$", re.MULTILINE)
PAGE = """
private theorem markFromPage (word page offset value : Nat)
    (quotient : word / 256 = page) (remainder : word % 256 = offset)
    (lookup : suppliedWords[page]? = some value)
    (bit : value.testBit offset = true) : marked suppliedWords word = true := by
  unfold marked
  rw [quotient, lookup, remainder]
  exact bit
"""

FLAT = """
private def zeroPairMarked (b : Nat) : Bool := pairMarked suppliedWords (0, b)

private theorem extendCoverage (predicate : Nat → Bool) (b : Nat) (rest : List Nat)
    (headOK : predicate b = true) (tailOK : rest.all predicate = true) :
    (b :: rest).all predicate = true := by
  change (predicate b && rest.all predicate) = true
  exact (Bool.and_eq_true _ _).mpr ⟨headOK, tailOK⟩

private def rights0 : List Nat := []
private theorem listCovered0 : rights0.all zeroPairMarked = true := rfl
"""


def tick(stage, size):
    return ("run_cmd do\n"
            "  Lean.Elab.Command.liftIO do\n"
            "    let now ← IO.monoMsNow\n"
            '    IO.FS.withFile "phase-times.txt" IO.FS.Mode.append fun file =>\n'
            f'      file.putStrLn s!"PVSNP_TIMING {stage} {size} {{now}}"')


def generate(data, max_pairs, plant=False, use_page_witnesses=False):
    sizes = tuple(size for size in SIZES if size <= max_pairs)
    batch = data["pairs"][:max_pairs]
    if len(batch) != max_pairs:
        raise ValueError("The recorded inventory contains too few pairs")
    images = [outputs_with_zero(pair) for pair in batch]
    _, planted_word, _, _ = images[SIZES[0] - 1]
    if any(planted_word in image for image in images[:SIZES[0] - 1]):
        raise ValueError("The chosen control no longer first occurs at the sixteenth pair")
    words = list(data["words"])
    if plant:
        words.remove(planted_word)
    pages = list(map(str, pages_for(words)))
    lines = [PRELUDE, tick("inventory", 16)]
    if use_page_witnesses:
        needed_pages = sorted({word // 256 for image in images for word in image})
        for page in needed_pages:
            lines.append(f"def pageValue{page} : Nat := {pages[page]}")
            pages[page] = f"pageValue{page}"
    lines.append(f"def suppliedWords : Array Nat := #[{', '.join(pages)}]")
    if use_page_witnesses:
        lines.append(PAGE)
    lines.extend((CHECKS, tick("pairHelper", 16), FLAT, tick("listHelper", 16)))
    previous = 0
    checked_words = set()
    checked_pages = set()
    saved_trees = {}
    word_counts = {}
    for size in sizes:
        lines.append(tick("start", size))
        needed = {word for image in images[previous:size] for word in image}
        for word in sorted(needed - checked_words):
            proof = "by rfl"
            if use_page_witnesses:
                page, offset = divmod(word, 256)
                if page not in checked_pages:
                    lines.append(f"theorem readPage{page} : suppliedWords[{page}]? = some pageValue{page} := by rfl")
                    checked_pages.add(page)
                proof = (f"markFromPage {word} {page} {offset} pageValue{page} "
                         f"rfl rfl readPage{page} (by rfl)")
            lines.append(f"theorem wordMarked{word} : marked suppliedWords {word} = true := {proof}")
        checked_words.update(needed)
        word_counts[size] = len(checked_words)
        lines.append(tick("words", size))

        for i in range(previous, size):
            lines.append(pair_declaration(batch, images, i))
        lines.append(tick("pairs", size))

        node, proof = assemble_slice(batch, 0, size, lines, saved=saved_trees)
        lines.append(f"theorem treeCovered{size} : {node}.all (pairMarked suppliedWords) = true := {proof}")
        lines.append(tick("tree", size))

        for i in range(previous, size):
            right = batch[i][1]
            lines.append(f"def rights{i + 1} : List Nat := {right} :: rights{i}")
            lines.append(f"theorem listCovered{i + 1} : rights{i + 1}.all zeroPairMarked = true :=\n"
                         f"  extendCoverage zeroPairMarked {right} rights{i} checkedImage{i} listCovered{i}")
        lines.append(tick("list", size))
        previous = size
    lines.extend((f"#print axioms treeCovered{max_pairs}", f"#print axioms listCovered{max_pairs}",
                  "end SharedCircuitInventory", ""))
    return "\n".join(lines), word_counts, planted_word


def report_stages(raw_output, word_counts, accepted):
    stamps = {(int(size), stage): int(stamp) for stage, size, stamp in STAMP.findall(raw_output)}
    if accepted and len(stamps) != 5 * len(word_counts):
        raise ValueError("Accepted run is missing timing checkpoints")
    print("pairs  words  cumulative milliseconds by phase (words, pair facts, tree joins, list joins)")
    totals = [0, 0, 0, 0]
    for size, word_count in word_counts.items():
        ordered = [stamps.get((size, phase)) for phase in ("start", "words", "pairs", "tree", "list")]
        columns = []
        for i, (left, right) in enumerate(zip(ordered, ordered[1:])):
            if left is None or right is None:
                columns.append("incomplete")
                continue
            if right < left:
                raise ValueError("Lean clock markers are out of order")
            totals[i] += right - left
            columns.append(str(totals[i]))
        print(f"{size:5} {word_count:6}  {' '.join(columns)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean", help="Lean 4.8.0 executable")
    parser.add_argument("--max-pairs", type=int, choices=SIZES, default=SIZES[-1])
    parser.add_argument("--plant", action="store_true", help="omit the first output unique to pair 16")
    parser.add_argument("--page-witnesses", action="store_true",
                        help="check each inventory page once and reuse its lookup")
    args = parser.parse_args()
    generated, word_counts, planted = generate(read_certificate(), args.max_pairs, args.plant,
                                               args.page_witnesses)
    print(f"Control word {planted}. Planted deletion: {args.plant}", flush=True)
    base = "\n".join((ROOT / name).read_text(encoding="utf-8")
                     for name in ("ThreeGateExclusion.lean", "SharedCircuitInventory.lean"))
    base = base.replace("import Lean", "import Lean\n" + tick("loaded", 16), 1)
    with TemporaryDirectory() as scratch:
        replay = Path(scratch) / "SharedImageTiming.lean"
        replay.write_text(base + generated, encoding="utf-8")
        start = perf_counter()
        try:
            run = subprocess.run(
                [args.lean, f"--memory={MEMORY_MIB}", str(replay)],
                timeout=TIME_LIMIT, capture_output=True, check=False, cwd=scratch,
                encoding="utf-8", errors="replace",
            )
            output, errors, status = run.stdout, run.stderr, run.returncode
        except subprocess.TimeoutExpired as limit:
            output = (limit.stdout or b"").decode("utf-8", errors="replace")
            errors = (limit.stderr or b"").decode("utf-8", errors="replace")
            status = 124
            print(f"Lean reached the {TIME_LIMIT}-second time limit.")
        elapsed = perf_counter() - start
        clock = Path(scratch) / "phase-times.txt"
        checkpoints = clock.read_text(encoding="utf-8") if clock.is_file() else ""
        print(checkpoints, end="")
        output = output.replace("\r\n", "\n")
        print(output.replace(str(replay), replay.name), end="")
        print(errors.replace(str(replay), replay.name), end="")
        report_stages(checkpoints, word_counts, status == 0)
        print(f"Lean total wall seconds: {elapsed:.2f}. Exit: {status}")
        return status


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
