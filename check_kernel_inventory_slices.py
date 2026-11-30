"""Replay two slices of the shared circuit check using only Lean kernel reduction."""

import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from check_shared_circuit_inventory import ROOT, pages_for, read_certificate, tree_term
from check_three_gate_exclusion import BASE, fibers, values


BATCH_SIZE = 128
FIRST_OUTPUT = 0
BATCH_MISSING_WORD = 62960
FIRST_MISSING_PAIR = (22015, 22015)
LIMITS = {"batch": (360, 1536), "first": (720, 2048)}
PRELUDE = """
namespace SharedCircuitInventory
open ThreeGateExclusion
set_option maxRecDepth 8192
set_option maxHeartbeats 0
"""


def pair_image(pair):
    cells = fibers(*pair)
    return {sum(cell for code, cell in enumerate(cells) if operation & (1 << code))
            for operation in range(16)}


def batch_source(pairs):
    # Each proof reduces a short subtree. The final theorem joins those identical checks.
    groups = [pairs[start:start + 4] for start in range(0, len(pairs), 4)]
    lines = ["""\
def feedsImage (image : List Nat) (pair : WirePair) : Bool :=
  operations.all (fun op =>
    image.any (fun word => word == gate pair.1 pair.2 op) &&
    image.any (fun word => word == gate pair.2 pair.1 op))

private theorem pairFromImage {pair : WirePair} {image : List Nat}
    (images : feedsImage image pair = true)
    (marks : image.all (marked suppliedWords) = true) :
    pairMarked suppliedWords pair = true := by
  have covered : ∀ word, image.any (fun x => x == word) = true →
      marked suppliedWords word = true := by
    intro word found
    obtain ⟨candidate, member, same⟩ := List.any_eq_true.mp found
    have equal : candidate = word := (beq_iff_eq _ _).mp same
    exact equal ▸ List.all_eq_true.mp marks candidate member
  apply List.all_eq_true.mpr
  intro op allowed
  have both := (Bool.and_eq_true _ _).mp (List.all_eq_true.mp images op allowed)
  exact (Bool.and_eq_true _ _).mpr ⟨covered _ both.1, covered _ both.2⟩

private theorem joinImage (pivot : WirePair) {left right : PairTree}
    (leftOK : left.all (pairMarked suppliedWords) = true)
    (rightOK : right.all (pairMarked suppliedWords) = true) :
    (PairTree.split pivot left right).all (pairMarked suppliedWords) = true := by
  simp only [PairTree.all, leftOK, rightOK, Bool.true_and]
"""]

    def group_proof(pairs):
        if len(pairs) == 1:
            pair = pairs[0]
            image = sorted(pair_image(pair))
            return f"pairFromImage (pair := {pair}) (image := {image}) (by rfl) (by rfl)"
        middle = len(pairs) // 2
        left = group_proof(pairs[:middle])
        right = group_proof(pairs[middle:])
        return f"joinImage {pairs[middle]} ({left}) ({right})"

    for i, group in enumerate(groups):
        lines.append(f"def imageGroup{i} : PairTree := {tree_term(group)}")
        lines.append(f"theorem imageChecked{i} : imageGroup{i}.all (pairMarked suppliedWords) = true :=\n"
                     f"  {group_proof(group)}")

    def join(start, end):
        if end - start == 1:
            return f"imageGroup{start}", f"imageChecked{start}"
        middle = (start + end) // 2
        left_tree, left_proof = join(start, middle)
        right_tree, right_proof = join(middle, end)
        pivot = groups[middle][0]
        return (f"PairTree.split {pivot} ({left_tree}) ({right_tree})",
                f"joinImage {pivot} ({left_proof}) ({right_proof})")

    tree, proof = join(0, len(groups))
    lines.append(f"def batchPairs : PairTree := {tree}")
    lines.append(f"theorem batchImage : batchPairs.all (pairMarked suppliedWords) = true := {proof}")
    lines.append("#print axioms batchImage")
    return "\n".join(lines)


def inventory_tree(pairs, omitted_pair):
    groups = [pairs[start:start + BATCH_SIZE] for start in range(0, len(pairs), BATCH_SIZE)]
    declarations = []
    for i, group in enumerate(groups):
        leaves = [pair for pair in group if pair != omitted_pair]
        declarations.append(f"def kernelGroup{i} : PairTree := {tree_term(leaves)}")

    def join(start, end):
        if end - start == 1:
            return f"kernelGroup{start}"
        middle = (start + end) // 2
        return (f"PairTree.split {groups[middle][0]} "
                f"({join(start, middle)}) ({join(middle, end)})")

    declarations.append(f"def kernelPairs : PairTree := {join(0, len(groups))}")
    return declarations


def first_source(pairs, seconds, omitted_pair, assemble=False):
    lines = inventory_tree(pairs, omitted_pair)
    lines.append("""
private theorem memJoin {a : Nat} {xs ys : List Nat} (h : a ∈ xs ++ ys) : a ∈ xs ∨ a ∈ ys := by
  induction xs with
  | nil => exact Or.inr h
  | cons x xs ih =>
    simp only [List.cons_append, List.mem_cons] at h ⊢
    exact h.elim (fun eq => Or.inl (Or.inl eq))
      (fun rest => (ih rest).elim (fun left => Or.inl (Or.inr left)) Or.inr)

def priorCovered (inventory : Array Nat) (tree : PairTree) (first : Nat) : Bool :=
  (prior first).all (fun a => marked inventory a &&
    (prior first).all (fun b => tree.has (canonical a b)))

def newWireCovered (inventory : Array Nat) (tree : PairTree) (first second : Nat) : Bool :=
  marked inventory second && (tree.has (canonical second second) &&
    (prior first).all (fun a => tree.has (canonical a second)))

private theorem canonicalFlip (a b : Nat) : canonical a b = canonical b a := by
  by_cases forward : a ≤ b
  · by_cases backwards : b ≤ a
    · have equal := Nat.le_antisymm forward backwards
      subst b
      rfl
    · simp [canonical, forward, backwards]
  · have backwards : b ≤ a := Nat.le_of_lt (Nat.lt_of_not_ge forward)
    simp [canonical, forward, backwards]

private theorem assembleState {inventory : Array Nat} {tree : PairTree} {first second : Nat}
    (earlier : priorCovered inventory tree first = true)
    (added : newWireCovered inventory tree first second = true) :
    stateCovered inventory tree first second = true := by
  have newFacts := (Bool.and_eq_true _ _).mp added
  have newPairs := (Bool.and_eq_true _ _).mp newFacts.2
  apply List.all_eq_true.mpr
  intro a ha
  rcases memJoin ha with oldA | finalA
  · have oldFacts := (Bool.and_eq_true _ _).mp (List.all_eq_true.mp earlier a oldA)
    refine (Bool.and_eq_true _ _).mpr ⟨oldFacts.1, List.all_eq_true.mpr ?_⟩
    intro b hb
    rcases memJoin hb with oldB | finalB
    · exact List.all_eq_true.mp oldFacts.2 b oldB
    · have same : b = second :=
        (List.mem_cons.mp finalB).resolve_right (List.not_mem_nil _)
      subst b
      exact List.all_eq_true.mp newPairs.2 a oldA
  · have same : a = second := (List.mem_cons.mp finalA).resolve_right (List.not_mem_nil _)
    subst a
    refine (Bool.and_eq_true _ _).mpr ⟨newFacts.1, List.all_eq_true.mpr ?_⟩
    intro b hb
    rcases memJoin hb with oldB | finalB
    · rw [canonicalFlip second b]
      exact List.all_eq_true.mp newPairs.2 b oldB
    · have same : b = second := (List.mem_cons.mp finalB).resolve_right (List.not_mem_nil _)
      subst b
      exact newPairs.1

""")
    lines.append(f"def covered : Nat → Bool := newWireCovered suppliedWords kernelPairs {FIRST_OUTPUT}")
    lines.append(f"theorem earlierCovered : priorCovered suppliedWords kernelPairs {FIRST_OUTPUT} = true := by rfl")
    chunks = [seconds[start:start + 2] for start in range(0, len(seconds), 2)]
    for i, chunk in enumerate(chunks):
        lines.append(f"def seconds{i} : List Nat := {list(chunk)}")
        lines.append(f"theorem checked{i} : seconds{i}.all covered = true := by rfl")

    lines.append(f"""
private theorem allAppend {{p : Nat → Bool}} {{left right : List Nat}}
    (leftOK : left.all p = true) (rightOK : right.all p = true) :
    (left ++ right).all p = true := by
  apply List.all_eq_true.mpr
  intro x member
  rcases memJoin member with inLeft | inRight
  · exact List.all_eq_true.mp leftOK x inLeft
  · exact List.all_eq_true.mp rightOK x inRight

theorem legalFirst : gate 0 0 0 = {FIRST_OUTPUT} := by rfl
""")
    if assemble:
        lines.extend(assembled_first_coverage(len(chunks)))
    else:
        joined_lists = " ++ ".join(f"seconds{i}" for i in range(len(chunks)))
        proof = f"checked{len(chunks) - 1}"
        for i in reversed(range(len(chunks) - 1)):
            proof = f"allAppend checked{i} ({proof})"
        lines.append(f"""theorem allSecondOutputs : values (prior {FIRST_OUTPUT}) = ({joined_lists}) := by rfl

theorem firstCoverage :
    (values (prior {FIRST_OUTPUT})).all (stateCovered suppliedWords kernelPairs {FIRST_OUTPUT}) = true := by
  have recorded : ({joined_lists}).all covered = true := {proof}
  have everyNew : (values (prior {FIRST_OUTPUT})).all covered = true :=
    allSecondOutputs.symm ▸ recorded
  apply List.all_eq_true.mpr
  intro second reachable
  exact assembleState earlierCovered (List.all_eq_true.mp everyNew second reachable)

#print axioms legalFirst
#print axioms allSecondOutputs
#print axioms firstCoverage
""")
    return "\n".join(lines)



def assembled_first_coverage(chunk_count):
    lines = ["""
private theorem assembleCheckedOutputs (inventory : Array Nat) (tree : PairTree)
    (first : Nat) (seconds : List Nat)
    (enumerated : values (prior first) = seconds)
    (earlier : priorCovered inventory tree first = true)
    (added : seconds.all (newWireCovered inventory tree first) = true) :
    (values (prior first)).all (stateCovered inventory tree first) = true := by
  apply List.all_eq_true.mpr
  intro second reachable
  have recorded : second ∈ seconds := enumerated ▸ reachable
  exact assembleState earlier (List.all_eq_true.mp added second recorded)
"""]

    def join(start, end):
        if end - start == 1:
            return f"seconds{start}", f"checked{start}"
        middle = (start + end) // 2
        left, left_proof = join(start, middle)
        right, right_proof = join(middle, end)
        name = f"groupSeconds{start}To{end}"
        theorem = f"groupChecked{start}To{end}"
        lines.append(f"def {name} : List Nat := {left} ++ {right}")
        lines.append(f"""theorem {theorem} : {name}.all covered = true := by
  change ({left} ++ {right}).all covered = true
  exact @allAppend covered {left} {right} {left_proof} {right_proof}""")
        return name, theorem

    recorded, checked = join(0, chunk_count)
    lines.append(f"""
theorem allSecondOutputs : values (prior {FIRST_OUTPUT}) = {recorded} := by rfl

theorem firstCoverage :
    (values (prior {FIRST_OUTPUT})).all (stateCovered suppliedWords kernelPairs {FIRST_OUTPUT}) = true :=
  assembleCheckedOutputs suppliedWords kernelPairs {FIRST_OUTPUT} {recorded}
    allSecondOutputs earlierCovered {checked}

#print axioms legalFirst
#print axioms allSecondOutputs
#print axioms {checked}
#print axioms firstCoverage
""")
    return lines


def replay_source(data, sample, plant, assemble=False):
    words, pairs = list(data["words"]), list(data["pairs"])
    if sample == "batch":
        pairs = pairs[:BATCH_SIZE]
        missing_index = next(i for i, pair in enumerate(pairs) if BATCH_MISSING_WORD in pair_image(pair))
        if len(pairs) != BATCH_SIZE or missing_index != 64:
            raise ValueError("The batch or its interior mutation changed")
        if plant:
            words.remove(BATCH_MISSING_WORD)
        print(f"Pair batch: {len(pairs)} pairs, first affected pair index {missing_index}", flush=True)
        checks = batch_source(pairs)
    else:
        seconds = values((*BASE, FIRST_OUTPUT))
        missing_index = seconds.index(FIRST_MISSING_PAIR[0])
        if len(seconds) != 70 or missing_index != 35 or FIRST_MISSING_PAIR[0] in (*BASE, FIRST_OUTPUT):
            raise ValueError("The first-output case or its interior mutation changed")
        if FIRST_MISSING_PAIR not in pairs:
            raise ValueError("The required interior pair is absent from the certificate")
        print(f"First output {FIRST_OUTPUT}: {len(seconds)} second outputs, "
              f"first affected state index {missing_index}", flush=True)
        checks = first_source(pairs, seconds, FIRST_MISSING_PAIR if plant else None, assemble)
    pages = ", ".join(map(str, pages_for(words)))
    return PRELUDE + f"def suppliedWords : Array Nat := #[{pages}]\n" + checks + "\nend SharedCircuitInventory\n"


def affected_shard(source, sample):
    # Retain the same setup and ordinary declaration that checks the changed entry.
    lines = source.splitlines()
    if sample == "batch":
        first = "def imageGroup0 "
        affected = "def imageGroup16 "
        declarations = 3
        theorem = "imageChecked16"
    else:
        first = "def seconds0 "
        affected = "def seconds17 "
        declarations = 2
        theorem = "checked17"
    setup_end = next(i for i, line in enumerate(lines) if line.startswith(first))
    owner = next(i for i, line in enumerate(lines) if line.startswith(affected))
    return "\n".join([*lines[:setup_end], *lines[owner:owner + declarations],
                      f"#print axioms {theorem}", "end SharedCircuitInventory", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=("batch", "first"))
    parser.add_argument("--lean", default="lean", help="Lean 4.8.0 executable")
    parser.add_argument("--plant", action="store_true", help="remove one entry used inside the sample")
    parser.add_argument("--affected-shard", action="store_true",
                        help="replay only the ordinary shard that uses the changed entry")
    parser.add_argument("--assemble", action="store_true",
                        help="join checked state groups through an abstract lemma")
    args = parser.parse_args()
    if args.assemble and args.sample != "first":
        parser.error("--assemble requires the first-output case")
    checks = replay_source(read_certificate(), args.sample, args.plant, args.assemble)
    if args.affected_shard:
        checks = affected_shard(checks, args.sample)
    source = "\n".join((ROOT / name).read_text(encoding="utf-8")
                       for name in ("ThreeGateExclusion.lean", "SharedCircuitInventory.lean"))
    time_limit, memory_mib = LIMITS[args.sample]
    with TemporaryDirectory() as scratch:
        replay = Path(scratch) / "KernelInventoryReplay.lean"
        replay.write_text(source + checks, encoding="utf-8")
        start = perf_counter()
        try:
            return subprocess.run([args.lean, f"--memory={memory_mib}", str(replay)], timeout=time_limit, check=False).returncode
        except subprocess.TimeoutExpired:
            print(f"Lean exceeded the {time_limit}-second wall-clock limit.", flush=True)
            return 124
        finally:
            print(f"Lean elapsed seconds: {perf_counter() - start:.2f}", flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
