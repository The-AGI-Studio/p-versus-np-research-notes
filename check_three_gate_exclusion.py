"""Check a first unsafe fill with a dependency-preserving three-gate search."""
import argparse
import json
from itertools import product
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from check_completions import input_tables
from check_kernel_traces import inputs
from check_safe_fill_witnesses import gate_witnesses
from check_three_gate_fills import scalar_three_gate_tables


ROOT = Path(__file__).resolve().parent
BASE = input_tables(4)
FULL = BASE[1]


def fibers(left, right):
    a, b = FULL ^ left, FULL ^ right
    return a & b, a & right, left & b, left & right


def compatible(target, left, right):
    return all((target & cell) in (0, cell) for cell in fibers(left, right))


def values(wires):
    seen = {}
    for left, right in product(wires, repeat=2):
        cells = fibers(left, right)
        for operation in range(16):
            word = sum(cell for code, cell in enumerate(cells) if operation & (1 << code))
            seen.setdefault(word, None)
    return tuple(reversed(seen))


def targets():
    _, examples, _, _, _ = inputs("123")
    word, mask = examples[0]
    if word != 0xA01C or mask != 128:
        raise ValueError("The first labels behind Cycle 25 changed")
    return word, word | 67


def analyze(plant):
    unsafe, safe = targets()
    target = safe if plant else unsafe
    start = perf_counter()
    first_outputs = values(BASE)
    states = 0
    pair_tests = 0
    accepts = 0
    for first in first_outputs:
        wires = (*BASE, first)
        for second in values(wires):
            states += 1
            final = (*wires, second)
            for left, right in product(final, repeat=2):
                pair_tests += 1
                accepts += compatible(target, left, right)
    elapsed = perf_counter() - start
    _, _, scalar = scalar_three_gate_tables()
    _, witnesses = gate_witnesses()
    if (target in scalar) != bool(accepts) or (target in witnesses) != bool(accepts):
        raise SystemExit("Independent excluded/realizable classifications disagree")
    if safe not in witnesses:
        raise SystemExit("The known safe fill lost its witness")
    result = {
        "target": hex(target), "first_outputs": len(first_outputs),
        "two_gate_states": states, "ordered_pair_tests": pair_tests,
        "compatible_pair_occurrences": accepts,
        "plant_circuit": witnesses[safe], "search_seconds": round(elapsed, 3),
    }
    print(json.dumps(result, indent=2))
    if plant and accepts:
        raise SystemExit("The planted circuit succeeds, so its exclusion is false")


def lean_data(count, plant):
    unsafe, safe = targets()
    target = safe if plant else unsafe
    firsts = (0x5F5F,) if plant else values(BASE)
    checked = firsts if count is None else firsts[:count]
    lines = ["""
namespace ThreeGateExclusion
set_option maxRecDepth 8192
set_option maxHeartbeats 0

theorem plantedCircuit : HasCircuit 41055 := by
  refine ⟨61680, by decide, 43690, by decide, 7, by decide,
    65280, by decide, 24415, by decide, 6, by decide, Or.inl ?_⟩
  decide

theorem checkedCons (target first : Nat) (tail : List Nat)
    (head : checkFirst target first = true)
    (rest : tail.all (checkFirst target) = true) :
    (first :: tail).all (checkFirst target) = true := by
  simp [List.all, head, rest]
"""]
    for index, first in enumerate(checked):
        lines.append(f"theorem checked{index} : checkFirst {target} {first} = true := by rfl")
    if plant:
        lines.append("#print axioms plantedCircuit")
    else:
        checked_list = "[" + ", ".join(map(str, checked)) + "]"
        lines.append(f"def checkedFirstOutputs : List Nat := {checked_list}")
        lines.append("theorem orderedFirstOutputs : " +
                     ("values base" if count is None else f"(values base).take {count}") +
                     " = checkedFirstOutputs := by rfl")
        lines.append(f"theorem prefixChecked : checkedFirstOutputs.all (checkFirst {target}) = true := by")
        lines.append("  exact " + "\n    ".join(
            [f"checkedCons {target} {value} _ checked{index} (" for index, value in enumerate(checked)] +
            ["rfl" + ")" * len(checked)]
        ))
        if count is None:
            lines.append(f"""
theorem exclusionChecked : excludes {target} = true := by
  rw [excludes, orderedFirstOutputs]
  exact prefixChecked

theorem firstUnsafeFill : ¬ HasCircuit {target} :=
  checkSound {target} exclusionChecked

#print axioms firstUnsafeFill
#print axioms exclusionChecked
#print axioms checkSound
""")
        lines.extend(["#print axioms prefixChecked", "#print axioms orderedFirstOutputs",
                      "#print axioms plantedCircuit"])
    lines.append("end ThreeGateExclusion")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", metavar="PATH", nargs="?", const="lean",
                        help="replay with a Lean 4.8.0 executable")
    parser.add_argument("--first-count", type=int, choices=range(1, 71), metavar="1–70",
                        help="replay a prefix of the distinct first gates")
    parser.add_argument("--plant", action="store_true", help="try excluding the known safe fill")
    args = parser.parse_args()
    if not args.lean:
        if args.first_count is not None:
            parser.error("--first-count is for the Lean replay")
        analyze(args.plant)
        return 0
    print("Lean replay:", "planted safe fill" if args.plant else
          f"{args.first_count or 70} first-gate outputs", flush=True)
    source = (ROOT / "ThreeGateExclusion.lean").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as scratch:
        file = Path(scratch) / "ThreeGateExclusionReplay.lean"
        file.write_text(source + lean_data(args.first_count, args.plant), encoding="utf-8")
        return subprocess.run([args.lean, str(file)], check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
