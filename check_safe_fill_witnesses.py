"""Build explicit circuits for the recorded positive labels and replay them in Lean."""
import argparse
from itertools import combinations
from pathlib import Path
import subprocess
import tempfile

from check_completions import input_tables
from check_kernel_traces import CASES, MISSING, inputs


ROOT = Path(__file__).resolve().parent


def gate_choices(wires):
    full = wires[1]
    for left, right in combinations(range(len(wires)), 2):
        a, b = wires[left], wires[right]
        cells = ((full ^ a) & (full ^ b), (full ^ a) & b, a & (full ^ b), a & b)
        for operation in range(16):
            value = sum(cell for i, cell in enumerate(cells) if operation & (1 << i))
            yield value, (left, right, operation)


def gate_witnesses():
    base = input_tables(4)
    one = {value: ((), index) for index, value in enumerate(base)}
    for value, gate in gate_choices(base):
        one.setdefault(value, ((gate,), len(base)))
    two = one.copy()
    three = {}
    for first, (prefix, _) in one.items():
        if not prefix:
            continue
        wires = (*base, first)
        seconds = {}
        for value, gate in gate_choices(wires):
            if value not in wires:
                seconds.setdefault(value, gate)
        for second, gate in seconds.items():
            gates = (*prefix, gate)
            two.setdefault(second, (gates, len(wires)))
            extended = (*wires, second)
            for value, last in gate_choices(extended):
                three.setdefault(value, ((*gates, last), len(extended)))
    return two, {**three, **two}


def circuit_term(witness):
    gates, output = witness
    gate_terms = ", ".join(f"⟨{a}, {b}, {operation}⟩" for a, b, operation in gates)
    return f"⟨[{gate_terms}], {output}⟩"


def render(examples, two, three, plant):
    missing = MISSING[CASES.index("123")]
    known = 0xFFFF ^ sum(1 << row for row in missing)
    extra = [sum(1 << row for bit, row in enumerate(missing) if fill & (1 << bit)) for fill in range(8)]
    representatives = {}
    for value, witness in two.items():
        representatives.setdefault(value & known, witness)
    rows = []
    changed = False
    for word, mask in examples:
        options = []
        for fill, add in enumerate(extra):
            witness = three[word | add] if mask & (1 << fill) else None
            if plant and not changed and witness is not None:
                if word | add == 0:
                    raise ValueError("The planted constant would be a correct witness")
                witness = ((), 0)
                changed = True
            options.append("none" if witness is None else f"some {circuit_term(witness)}")
        rows.append(f"  ⟨{word}, {mask}, {circuit_term(representatives[word])}, [{', '.join(options)}]⟩")
    if plant and not changed:
        raise ValueError("No positive label available for the planted constant")
    return ",\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean", help="path to the Lean 4.8.0 executable")
    parser.add_argument("--first", action="store_true", help="replay the first table only")
    parser.add_argument("--plant", action="store_true", help="attach a wrong circuit to the first safe label")
    args = parser.parse_args()
    _, examples, _, _, _ = inputs("123")
    if args.first or args.plant:
        examples = examples[:1]
    two, three = gate_witnesses()
    data = render(examples, two, three, args.plant)
    count = len(examples)
    positives = sum(mask.bit_count() for _, mask in examples)
    extra_lean = f"""
namespace SafeFillWitnesses
set_option maxRecDepth 8192 in
def supplied : List Example := [
{data}
]

def positiveCount (entries : List Example) : Nat :=
  (entries.map (fun e => (fillCodes.filter (fun f => e.safeMask.testBit f)).length)).foldl Nat.add 0

set_option maxRecDepth 8192 in
set_option maxHeartbeats 0 in
theorem checkedCases : supplied.all checkExample = true := by rfl

theorem tablesAdmissible :
    ∀ e ∈ supplied, ∃ value, eval 2 e.admissible = some value ∧
      value &&& 65468 = e.word :=
  certifiedTables supplied checkedCases

theorem positiveLabels :
    ∀ e ∈ supplied, ∀ fill ∈ fillCodes, e.safeMask.testBit fill = true →
      ∃ circuit, eval 3 circuit = some (completion e.word fill) :=
  certifiedFills supplied checkedCases

set_option maxRecDepth 8192 in
theorem coverageCounts : (supplied.length, positiveCount supplied) = ({count}, {positives}) := by rfl

#print axioms checkedCases
#print axioms tablesAdmissible
#print axioms positiveLabels
#print axioms coverageCounts

end SafeFillWitnesses
"""
    print(f"Replay for {count} tables and {positives} positive labels", flush=True)
    source = (ROOT / "SafeFillWitnesses.lean").read_text(encoding="utf-8") + extra_lean
    with tempfile.TemporaryDirectory() as scratch:
        test = Path(scratch) / "SafeFillReplay.lean"
        test.write_text(source, encoding="utf-8")
        return subprocess.run([args.lean, str(test)], check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
