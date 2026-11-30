"""Build a common circuit inventory and replay its coverage theorem in Lean 4.8."""
import argparse
from itertools import combinations_with_replacement
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from check_kernel_traces import inputs
from check_three_gate_exclusion import BASE, fibers, values
from check_three_gate_fills import bitwise_three_gate_tables, scalar_three_gate_tables


ROOT = Path(__file__).resolve().parent
CERTIFICATE = ROOT / "shared-inventory-30.json"
MISSING_PAIR = (0, 0)


def census():
    first_options = values(BASE)
    pairs = set()
    states = 0
    for first in first_options:
        earlier = (*BASE, first)
        for second in values(earlier):
            states += 1
            wires = sorted(set((*earlier, second)))
            pairs.update(combinations_with_replacement(wires, 2))

    words = set(BASE)
    for left, right in pairs:
        cells = fibers(left, right)
        for operation in range(16):
            words.add(sum(cell for code, cell in enumerate(cells) if operation & (1 << code)))
    if words != bitwise_three_gate_tables()[2] or words != scalar_three_gate_tables()[2]:
        raise SystemExit("The shared inventory disagrees with an independent circuit census")
    if (len(first_options), states, len(pairs), len(words)) != (70, 6100, 6877, 3000):
        raise SystemExit("The recorded inventory sizes changed")
    return {"first_outputs": len(first_options), "two_gate_states": states,
            "pairs": sorted(pairs), "words": sorted(words)}


def read_certificate():
    data = json.loads(CERTIFICATE.read_text(encoding="utf-8"))
    data["pairs"] = [tuple(pair) for pair in data["pairs"]]
    if (data["pairs"] != sorted(set(data["pairs"])) or
            any(not 0 <= a <= b < 65536 for a, b in data["pairs"]) or
            data["words"] != sorted(set(data["words"])) or
            any(not 0 <= word < 65536 for word in data["words"])):
        raise ValueError("Malformed shared circuit certificate")
    return data


def pages_for(words):
    pages = [0] * 256
    for word in words:
        pages[word // 256] |= 1 << (word % 256)
    return pages


def tree_term(pairs):
    if not pairs:
        return "PairTree.empty"
    if len(pairs) == 1:
        return f"PairTree.leaf {pairs[0]}"
    middle = len(pairs) // 2
    return (f"PairTree.split {pairs[middle]} ({tree_term(pairs[:middle])}) "
            f"({tree_term(pairs[middle:])})")


def replay_source(data, pilot, bad_label):
    _, recorded, _, _, _ = inputs("123")
    lines = ["""
namespace SharedCircuitInventory
open ThreeGateExclusion
set_option maxRecDepth 8192
set_option maxHeartbeats 0
"""]
    if not bad_label:
        # Keep individual definitions small enough for Lean's parser and code generator.
        pairs = data["pairs"]
        groups = [pairs[start:start + 128] for start in range(0, len(pairs), 128)]
        lines.extend(f"def group{i} : PairTree := {tree_term(group)}"
                     for i, group in enumerate(groups))

        def join(groups, offset=0):
            if len(groups) == 1:
                return f"group{offset}"
            middle = len(groups) // 2
            left = join(groups[:middle], offset)
            right = join(groups[middle:], offset + middle)
            return f"PairTree.split {groups[middle][0]} ({left}) ({right})"

        lines.append("def suppliedPairs : PairTree := " + join(groups))
    pages = ", ".join(map(str, pages_for(data["words"])))
    lines.append(f"def suppliedInventory : Array Nat := #[{pages}]")
    if pilot:
        lines.append("""
theorem pilotCoverage : stateCovered suppliedInventory suppliedPairs 0 0 = true := by rfl

theorem pilotOutput : pairMarked suppliedInventory (0, 0) = true := by rfl

#print axioms pilotCoverage
#print axioms pilotOutput
""")
    elif bad_label:
        lines.append("""
theorem falseLabelAbsent :
    noTargetsMarked suppliedInventory [(40988, 7)] = true := by rfl
""")
    else:
        records = ", ".join(f"({word}, {mask})" for word, mask in recorded)
        lines.append(f"def recordedLabels : List (Nat × Nat) := [{records}]")
        lines.append("""
theorem reachabilityCheck : statesCovered suppliedInventory suppliedPairs = true := by
  native_decide

theorem imageCheck : suppliedPairs.all (pairMarked suppliedInventory) = true := by
  native_decide

theorem everyOutputMarked : ∀ target, HasCircuit target → marked suppliedInventory target = true :=
  fun _ witness => circuitOutputMarked reachabilityCheck imageCheck witness

theorem negativeCount : (negativeLabels recordedLabels).length = 442 := by rfl

theorem recordedAbsences :
    noTargetsMarked suppliedInventory (negativeLabels recordedLabels) = true := by rfl

theorem recordedExclusions :
    ∀ entry ∈ negativeLabels recordedLabels, ¬ HasCircuit (completion entry.1 entry.2) :=
  excludeLabels reachabilityCheck imageCheck recordedAbsences

#print axioms circuitOutputMarked
#print axioms excludeLabels
#print axioms reachabilityCheck
#print axioms imageCheck
#print axioms everyOutputMarked
#print axioms negativeCount
#print axioms recordedAbsences
#print axioms recordedExclusions
""")
    lines.append("end SharedCircuitInventory")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", metavar="PATH", nargs="?", const="lean",
                        help="replay with a Lean 4.8.0 executable")
    parser.add_argument("--pilot", action="store_true", help="kernel-check one reachable state")
    parser.add_argument("--missing-pair", action="store_true", help="remove the reachable pair (0, 0)")
    parser.add_argument("--bad-label", action="store_true", help="ask Lean to exclude an actual safe fill")
    parser.add_argument("--write-certificate", action="store_true", help="regenerate the JSON data")
    args = parser.parse_args()
    if (args.pilot or args.bad_label) and not args.lean:
        parser.error("the pilot and the false label require --lean")
    if args.bad_label and (args.pilot or args.missing_pair):
        parser.error("the false label is a separate control")

    timer = perf_counter()
    if args.write_certificate:
        data = census()
        CERTIFICATE.write_bytes((json.dumps(data, separators=(",", ":")) + "\n").encode("utf-8"))
    data = read_certificate()
    if args.missing_pair:
        data["pairs"].remove(MISSING_PAIR)

    if not args.lean:
        expected = census()
        if data != expected:
            if MISSING_PAIR not in data["pairs"]:
                raise SystemExit("The certificate omitted the reachable pair (0, 0)")
            raise SystemExit("The saved certificate differs from the regenerated inventory")
        print(json.dumps({"first_outputs": data["first_outputs"], "two_gate_states": data["two_gate_states"],
                          "canonical_pairs": len(data["pairs"]), "marked_words": len(data["words"])},
                         indent=2))
        return 0

    mode = "kernel pilot" if args.pilot else "false label" if args.bad_label else "full inventory"
    print(f"{mode}: {len(data['pairs'])} pairs and {len(data['words'])} marked words", flush=True)
    sources = [ROOT / name for name in ("ThreeGateExclusion.lean", "SharedCircuitInventory.lean")]
    source = "\n".join(file.read_text(encoding="utf-8") for file in sources)
    with tempfile.TemporaryDirectory() as scratch:
        file = Path(scratch) / "SharedCircuitInventoryReplay.lean"
        file.write_text(source + replay_source(data, args.pilot, args.bad_label), encoding="utf-8")
        code = subprocess.run([args.lean, str(file)], check=False).returncode
    print(f"Elapsed seconds: {perf_counter() - timer:.2f}", flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
