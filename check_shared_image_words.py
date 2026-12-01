"""Verify the shared output words for the 128-pair circuit slice in Lean's kernel."""

import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from check_kernel_inventory_slices import BATCH_MISSING_WORD, BATCH_SIZE, PRELUDE, pair_image
from check_shared_circuit_inventory import ROOT, pages_for, read_certificate


TIME_LIMIT = 720
MEMORY_MIB = 2048
GROUP_SIZE = 4
WIDTH_MASK = 65535
CHECKS = """
private def zeroGateWord (b : Nat) (atZero atOne : Bool) : Nat :=
  match atZero, atOne with
  | false, false => 0
  | false, true => widthMask &&& b
  | true, false => widthMask &&& (widthMask ^^^ b)
  | true, true => widthMask

private theorem zeroGateWordBit (b row : Nat) (atZero atOne : Bool) :
    (zeroGateWord b atZero atOne).testBit row =
      (widthMask.testBit row && (if b.testBit row then atOne else atZero)) := by
  cases mask : widthMask.testBit row <;> cases bit : b.testBit row <;>
    cases atZero <;> cases atOne <;>
    simp [zeroGateWord, Nat.zero_testBit, Nat.testBit_and, Nat.testBit_xor, mask, bit]

private theorem gateWithZero (b op : Nat) (rightZero : Bool) :
    (if rightZero then gate b 0 op else gate 0 b op) =
      zeroGateWord b (op.testBit 0) (op.testBit (if rightZero then 2 else 1)) := by
  cases rightZero with
  | false =>
    change gate 0 b op = zeroGateWord b (op.testBit 0) (op.testBit 1)
    apply Nat.eq_of_testBit_eq
    intro row
    rw [gateBit, zeroGateWordBit, Nat.zero_testBit]
    cases bit : b.testBit row <;> rfl
  | true =>
    change gate b 0 op = zeroGateWord b (op.testBit 0) (op.testBit 2)
    apply Nat.eq_of_testBit_eq
    intro row
    rw [gateBit, zeroGateWordBit, Nat.zero_testBit]
    cases bit : b.testBit row <;> rfl

private theorem markZeroGateWord (b : Nat) (atZero atOne : Bool)
    (zero : marked suppliedWords 0 = true)
    (wire : marked suppliedWords (widthMask &&& b) = true)
    (negated : marked suppliedWords (widthMask &&& (widthMask ^^^ b)) = true)
    (ones : marked suppliedWords widthMask = true) :
    marked suppliedWords (zeroGateWord b atZero atOne) = true := by
  cases atZero with
  | false =>
    cases atOne with
    | false => exact zero
    | true => exact wire
  | true =>
    cases atOne with
    | false => exact negated
    | true => exact ones

private theorem pairWithZero (b : Nat)
    (zero : marked suppliedWords 0 = true)
    (wire : marked suppliedWords (widthMask &&& b) = true)
    (negated : marked suppliedWords (widthMask &&& (widthMask ^^^ b)) = true)
    (ones : marked suppliedWords widthMask = true) :
    pairMarked suppliedWords (0, b) = true := by
  apply List.all_eq_true.mpr
  intro op _
  apply (Bool.and_eq_true _ _).mpr
  constructor
  · change marked suppliedWords (gate 0 b op) = true
    rw [show gate 0 b op = zeroGateWord b (op.testBit 0) (op.testBit 1) from
      gateWithZero b op false]
    exact markZeroGateWord b _ _ zero wire negated ones
  · change marked suppliedWords (gate b 0 op) = true
    rw [show gate b 0 op = zeroGateWord b (op.testBit 0) (op.testBit 2) from
      gateWithZero b op true]
    exact markZeroGateWord b _ _ zero wire negated ones

private theorem joinSharedImage (pivot : WirePair) (left right : PairTree)
    (leftOK : left.all (pairMarked suppliedWords) = true)
    (rightOK : right.all (pairMarked suppliedWords) = true) :
    (PairTree.split pivot left right).all (pairMarked suppliedWords) = true := by
  simp only [PairTree.all, leftOK, rightOK, Bool.true_and]
"""


def outputs_with_zero(pair):
    left, right = pair
    if left != 0:
        raise ValueError("The recorded slice no longer has a zero wire in every pair")
    outputs = (0, right, WIDTH_MASK ^ right, WIDTH_MASK)
    if set(outputs) != pair_image(pair):
        raise ValueError(f"The gate enumeration disagrees with the zero-wire image of {pair}")
    return outputs


def pair_declaration(batch, images, i):
    pair = batch[i]
    marks = " ".join(f"wordMarked{word}" for word in images[i])
    return (f"theorem checkedImage{i} : pairMarked suppliedWords {pair} = true :=\n"
            f"  pairWithZero {pair[1]} {marks}")


def assemble_slice(batch, start, stop, lines, saved=None):
    if saved is not None and (start, stop) in saved:
        return saved[start, stop]
    if stop - start == 1:
        return f"PairTree.leaf {batch[start]}", f"checkedImage{start}"
    middle = (start + stop) // 2
    left, left_proof = assemble_slice(batch, start, middle, lines, saved)
    right, right_proof = assemble_slice(batch, middle, stop, lines, saved)
    pivot = batch[middle]
    label = f"{start}To{stop}"
    node, proof = f"imageTree{label}", f"imageChecked{label}"
    lines.append(f"def {node} : PairTree := PairTree.split {pivot} ({left}) ({right})")
    lines.append(f"theorem {proof} : {node}.all (pairMarked suppliedWords) = true := by\n"
                 f"  change (PairTree.split {pivot} ({left}) ({right})).all (pairMarked suppliedWords) = true\n"
                 f"  exact joinSharedImage {pivot} ({left}) ({right}) {left_proof} {right_proof}")
    if saved is not None:
        saved[start, stop] = node, proof
    return node, proof


def proof_source(data, plant=False, affected_shard=False):
    batch = data["pairs"][:BATCH_SIZE]
    images = [outputs_with_zero(pair) for pair in batch]
    first_affected = next(i for i, image in enumerate(images) if BATCH_MISSING_WORD in image)
    if len(batch) != BATCH_SIZE or first_affected != 64:
        raise ValueError("The recorded batch or its interior control changed")
    start, stop = 0, len(batch)
    if affected_shard:
        start = first_affected // GROUP_SIZE * GROUP_SIZE
        stop = start + GROUP_SIZE
    needed = sorted({word for image in images[start:stop] for word in image})
    words = list(data["words"])
    if plant:
        words.remove(BATCH_MISSING_WORD)
    pages = ", ".join(map(str, pages_for(words)))
    lines = [PRELUDE, f"def suppliedWords : Array Nat := #[{pages}]", CHECKS]
    for word in needed:
        lines.append(f"theorem wordMarked{word} : marked suppliedWords {word} = true := by rfl")

    for i in range(start, stop):
        lines.append(pair_declaration(batch, images, i))

    node, proof = assemble_slice(batch, start, stop, lines)
    lines.append(f"theorem batchImage : {node}.all (pairMarked suppliedWords) = true := {proof}")
    lines.extend(("#print axioms batchImage", f"#print axioms wordMarked{BATCH_MISSING_WORD}",
                  "end SharedCircuitInventory", ""))
    return "\n".join(lines), (stop - start, len(needed), first_affected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean", help="Lean 4.8.0 executable")
    parser.add_argument("--affected-shard", action="store_true", help="replay four pairs containing the changed entry")
    parser.add_argument("--plant", action="store_true", help="remove the marked word used at the 65th pair")
    args = parser.parse_args()
    generated, (pairs, words, first_affected) = proof_source(read_certificate(), args.plant, args.affected_shard)
    print(f"{pairs} wire pairs, {words} distinct output words, first affected pair index {first_affected}", flush=True)
    base = "\n".join((ROOT / name).read_text(encoding="utf-8")
                     for name in ("ThreeGateExclusion.lean", "SharedCircuitInventory.lean"))
    with TemporaryDirectory() as scratch:
        replay = Path(scratch) / "SharedImageWordsReplay.lean"
        replay.write_text(base + generated, encoding="utf-8")
        start = perf_counter()
        try:
            return subprocess.run([args.lean, f"--memory={MEMORY_MIB}", str(replay)],
                                  timeout=TIME_LIMIT, check=False).returncode
        except subprocess.TimeoutExpired:
            print(f"Lean exceeded the {TIME_LIMIT}-second wall-clock limit.")
            return 124
        finally:
            print(f"Lean elapsed seconds: {perf_counter() - start:.2f}")


if __name__ == "__main__":
    raise SystemExit(main())
