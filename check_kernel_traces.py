"""Record adversarial choices and replay them as Lean kernel proof terms."""

import argparse
from functools import cache
import json
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parent
CASES = ("112", "123", "134", "222", "224", "233")
MISSING = ((0, 1, 2), (0, 1, 6), (0, 1, 14), (0, 3, 5), (0, 3, 12), (0, 3, 13))
BUDGETS = (6, 6, 7, 7, 7, 7)


def inputs(case):
    index = CASES.index(case)
    data = json.loads((ROOT / "adaptive-obstructions.json").read_text(encoding="utf-8"))[index]
    if data["missing_rows"] != list(MISSING[index]) or data["budget"] != BUDGETS[index]:
        raise ValueError("Unexpected Cycle 22 input")
    rows = [row for row in range(16) if row not in data["missing_rows"]]
    examples = data["examples"]
    columns = [
        sum(1 << i for i, (word, _) in enumerate(examples) if word & (1 << row))
        for row in rows
    ]
    rejections = [
        sum(1 << i for i, (_, fits) in enumerate(examples) if not fits & (1 << fill))
        for fill in range(8)
    ]
    return rows, examples, columns, rejections, data["budget"]


def search_trace(case):
    _, examples, columns, rejections, budget = inputs(case)
    root = (1 << len(examples)) - 1

    @cache
    def blocked(state, depth):
        if any(not (state & rejected) for rejected in rejections):
            return False
        if not depth:
            return True
        for column in columns:
            one = state & column
            zero = state ^ one
            if one and zero and not (blocked(one, depth - 1) or blocked(zero, depth - 1)):
                return False
        return True

    layers = [{} for _ in range(budget + 1)]

    def record(state, depth):
        if state in layers[depth]:
            return
        answers = 0
        if depth:
            for position, column in enumerate(columns):
                one = state & column
                zero = state ^ one
                if not (one and zero):
                    continue
                if blocked(one, depth - 1):
                    answers |= 1 << position
                    child = one
                else:
                    child = zero
                record(child, depth - 1)
        layers[depth][state] = answers

    if not blocked(root, budget):
        raise ValueError(f"No obstruction at depth {budget} for {case}")
    record(root, budget)
    blocked.cache_clear()
    return {
        "case": case,
        "layers": [
            [[hex(state), decisions] for state, decisions in sorted(layer.items())]
            for layer in layers
        ],
    }


def stored(case):
    filename = "kernel-trace-123.json" if case == "123" else "kernel-traces-24.json"
    traces = json.loads((ROOT / filename).read_text(encoding="utf-8"))
    trace = next(item for item in traces if item["case"] == case)
    return [[(int(state, 16), answers) for state, answers in layer] for layer in trace["layers"]]


def format_list(values):
    return "[" + ", ".join(map(str, values)) + "]"


def assemble(case, outfile, limit=None, plant=False):
    rows, examples, columns, rejections, budget = inputs(case)
    layers = stored(case)
    root = (1 << len(examples)) - 1
    if len(layers) != budget + 1 or len(layers[-1]) != 1 or layers[-1][0][0] != root:
        raise ValueError("Unexpected root or layer count")
    indices = []
    for layer in layers:
        mapping = {state: i for i, (state, _) in enumerate(layer)}
        if len(mapping) != len(layer):
            raise ValueError("Repeated state in a layer")
        indices.append(mapping)
    total = sum(map(len, layers))
    prefix = (ROOT / "KernelProbeTraces.lean").read_text(encoding="utf-8").rstrip()
    end = "end KernelProbeTraces"
    if not prefix.endswith(end):
        raise ValueError("Invalid checker source")
    outfile.write(prefix[:-len(end)])
    outfile.write(f"""def knownRows : List Nat := {format_list(rows)}
def labelled : List Example := {format_list([tuple(e) for e in examples])}
def model : Model := ⟨{format_list(map(hex, columns))}, {format_list(map(hex, rejections))}⟩

set_option maxRecDepth 8192 in
set_option maxHeartbeats 5000000 in
theorem encodedModel : encode knownRows labelled = model := rfl

""")
    if plant:
        # Isolate a recorded varying reply in layer one. Use a different
        # genuine base-state obstruction with an incompatible state mask.
        for state, answers in layers[1]:
            for position, column in enumerate(columns):
                one = state & column
                zero = state ^ one
                if not (one and zero):
                    continue
                bit = bool(answers & (1 << position))
                expected = one if bit else zero
                wrong = next(value for value, _ in layers[0] if value != expected)
                direction = str(bit).lower()
                outfile.write(f"theorem wrongBase : Recorded model 0 {hex(wrong)} := rfl\n")
                outfile.write(
                    f"theorem planted : split {hex(state)} {hex(column)} "
                    f"{direction} = {hex(wrong)} := rfl\n{end}\n"
                )
                return 2, total
        raise ValueError("Missing varying reply for planted control")
    emitted = 0
    for depth, layer in enumerate(layers):
        for index, (state, answers) in enumerate(layer):
            if limit is not None and emitted >= limit:
                outfile.write(f"\n{end}\n")
                return emitted, total
            header = f"theorem n{depth}_{index} : Recorded model {depth} {hex(state)} :="
            if not depth:
                outfile.write(f"{header} rfl\n")
            else:
                steps = []
                for position, column in enumerate(columns):
                    one = state & column
                    zero = state ^ one
                    if not one:
                        steps.append("onlyZero rfl")
                    elif not zero:
                        steps.append("onlyOne rfl")
                    elif answers & (1 << position):
                        steps.append(f"takeOne (next := {hex(one)}) rfl n{depth - 1}_{indices[depth - 1][one]}")
                    else:
                        steps.append(f"takeZero (next := {hex(zero)}) rfl n{depth - 1}_{indices[depth - 1][zero]}")
                replies = "⟨" + ", ".join((*steps, "True.intro")) + "⟩"
                outfile.write(f"{header}\n  record model {depth - 1} {hex(state)} rfl {replies}\n")
            emitted += 1
    outfile.write(f"""
theorem caseLowerBound (tree : Tree) (depth : tree.depth ≤ {budget})
    (allowed : tree.Allowed (encode knownRows labelled)) :
    ¬ Works tree (2 ^ labelled.length - 1) := by
  rw [encodedModel] at allowed
  exact recordedRulesOut model tree {budget} {hex(root)} depth allowed n{budget}_0

#print axioms encodedModel
#print axioms caseLowerBound

{end}
""")
    return emitted, total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="+", choices=CASES)
    parser.add_argument("--lean", default="lean", help="Lean executable")
    parser.add_argument("--generate", action="store_true", help="record new traces instead of checking")
    parser.add_argument("--write", type=Path, help="write generated traces without shell redirection")
    parser.add_argument("--emit", type=Path, help="write the proof source without running Lean")
    parser.add_argument("--limit", type=int, help="check an initial segment of the recorded steps")
    parser.add_argument("--plant", action="store_true", help="give a local reply the wrong earlier state")
    options = parser.parse_args()
    if options.generate:
        content = "[\n" + ",\n".join(
            "  " + json.dumps(search_trace(case), separators=(",", ":")) for case in options.case
        ) + "\n]\n"
        if options.write:
            options.write.write_text(content, encoding="utf-8", newline="\n")
        else:
            print(content, end="")
        return
    if len(options.case) != 1:
        parser.error("verify one case at a time")
    if options.write or (options.limit is not None and options.limit < 1):
        parser.error("--write is for generation, and --limit must be positive")
    case = options.case[0]
    with tempfile.TemporaryDirectory() as temp:
        path = options.emit or Path(temp) / ("ProbeTrace" + case + ".lean")
        with path.open("w", encoding="utf-8", newline="\n") as outfile:
            emitted, total = assemble(case, outfile, options.limit, options.plant)
        print(f"{case}: {emitted} of {total} recorded state declarations", flush=True)
        if options.emit:
            return
        result = subprocess.run([options.lean, str(path)], check=False)
        raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
