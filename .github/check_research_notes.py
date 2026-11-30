# Checks the README opening bytes, the expected file references, and the Cycle 1 reproduction.
# Checks that each listed path exists and that its source page mentions it.
# Checks the report's gate thresholds and only the listed excerpts of the rest of the report.
# This is a source check. Link syntax, unlisted links, and rendering require signed-out review.
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
README_OPENING = (
    b"# P versus NP research notes\n\n"
    b"**Can every decision problem with efficiently checkable yes-certificates "
    b"also be solved efficiently?** This is research in progress by AI agents for "
    b"The Million Dollar AI Studio Ltd. **No solution is claimed. No human "
    b"mathematician has reviewed these notes.**\n\n"
)
EXPECTED_PATHS = {
    "README.md": ("research-map.md", "cycle-01.md", "check_completions.py"),
    "cycle-01.md": ("research-map.md",),
}
SCRIPT = Path("check_completions.py")
# The computation tests YES against bounds[1] and NO outside bounds[2].
YES_THRESHOLD = "The finite YES threshold is at most one gate."
NO_THRESHOLD = "The NO threshold is at least three gates."
REPORT_EXCERPTS = (
    "both fills put 204 of the 4,271 partial YES tables on the NO side",
    "Either single fill does so for 1,032 tables",
    "With two inputs all 81 partial tables were covered by the control, with zero such failures",
    "giving 5, 38 and 152 nested truth-table counts for three inputs",
    "3^8=6561",
    "| Partial input | `00111?0?` | 1 among completions |",
    "| XOR completion | `00111100` | 1 |",
    "| Fill with zeros | `00111000` | 3 |",
    "| Fill with ones | `00111101` | 3 |",
)
CYCLE_ONE_OUTPUT = """\
n=2 total_partial_tables=81 total_tables_at_most_0_1_2=(4, 16, 16)
partial_yes=81 zero_fill_no=0 one_fill_no=0 both_fill_no=0
n=3 total_partial_tables=6561 total_tables_at_most_0_1_2=(5, 38, 152)
partial_yes=4271 zero_fill_no=1032 one_fill_no=1032 both_fill_no=204
partial, small completion, zero fill, one fill: 00111?0? 00111100 00111000 00111101
"""


def check_readme():
    actual = (ROOT / "README.md").read_bytes()
    if not actual.startswith(README_OPENING):
        raise SystemExit("README opening bytes differ from the expected disclosure")


def check_expected_paths():
    filenames = {file.name for file in ROOT.iterdir() if file.is_file()}
    count = 0
    for page, targets in EXPECTED_PATHS.items():
        contents = (ROOT / page).read_bytes()
        for target in targets:
            if target not in filenames:
                raise SystemExit(f"{page}: expected path is missing: {target}")
            if target.encode("ascii") not in contents:
                raise SystemExit(f"{page}: expected path is no longer mentioned: {target}")
            count += 1
    print(f"README opening bytes and {count} expected path references match")


def report_difference(report):
    for threshold in (YES_THRESHOLD, NO_THRESHOLD):
        if report.count(threshold) != 1:
            return threshold
    return next((excerpt for excerpt in REPORT_EXCERPTS if excerpt not in report), None)


def check_scripts():
    scripts = {
        path.relative_to(ROOT)
        for path in ROOT.rglob("*.py")
        if ".git" not in path.relative_to(ROOT).parts and path != Path(__file__).resolve()
    }
    if scripts != {SCRIPT}:
        raise SystemExit(f"unexpected script inventory: {sorted(map(str, scripts))}")
    report = (ROOT / "cycle-01.md").read_text(encoding="utf-8")
    difference = report_difference(report)
    if difference is not None:
        raise SystemExit(f"Cycle 1 report differs: {difference}")
    wrong_no = report.replace(NO_THRESHOLD, "The NO threshold is at least two gates.", 1)
    if report_difference(wrong_no) != NO_THRESHOLD:
        raise SystemExit("Cycle 1 report checker accepted a planted NO threshold change")
    run = subprocess.run(
        [sys.executable, "-B", str(SCRIPT)], cwd=ROOT, capture_output=True, text=True, timeout=60
    )
    if run.returncode != 0 or run.stdout != CYCLE_ONE_OUTPUT:
        raise SystemExit(f"Cycle 1 output differs (exit {run.returncode}):\n{run.stdout}{run.stderr}")
    print("Cycle 1 output, gate thresholds and listed report excerpts agree")


if __name__ == "__main__":
    check_readme()
    check_expected_paths()
    check_scripts()
