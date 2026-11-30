# Checks the SHA-256 digest of each listed Markdown page and compares the full Cycle 1 stdout.
# The script must exit successfully with empty stderr.
# The reviewer checks page coverage and judges the prose.
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGE_DIGESTS = {
    "README.md": "c53579ce58d697939a47852c777a94d1c8c187905926880fd3eb60199e6be7f0",
    "cycle-01.md": "e5f928ca78727c448bb9540f47188a12613f43311a1f2a6d08e8da2f5e5c0070",
    "research-map.md": "e92d98c06b2bae8f357b7fde8ed24bfe25188675a9e390984f03dca1da0682e4",
}
SCRIPT = Path("check_completions.py")
CYCLE_ONE_OUTPUT = """\
n=2 total_partial_tables=81 total_tables_at_most_0_1_2=(4, 16, 16)
partial_yes=81 zero_fill_no=0 one_fill_no=0 both_fill_no=0
n=3 total_partial_tables=6561 total_tables_at_most_0_1_2=(5, 38, 152)
partial_yes=4271 zero_fill_no=1032 one_fill_no=1032 both_fill_no=204
partial, small completion, zero fill, one fill: 00111?0? 00111100 00111000 00111101
"""


def check_pages():
    for page, expected in PAGE_DIGESTS.items():
        path = ROOT / page
        if not path.is_file():
            raise SystemExit(f"{page} is missing")
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise SystemExit(f"{page} digest differs from the reviewed page")
    print(f"All {len(PAGE_DIGESTS)} reviewed page digests match")


def check_scripts():
    scripts = {
        path.relative_to(ROOT)
        for path in ROOT.rglob("*.py")
        if ".git" not in path.relative_to(ROOT).parts and path != Path(__file__).resolve()
    }
    if scripts != {SCRIPT}:
        raise SystemExit(f"unexpected script inventory: {sorted(map(str, scripts))}")
    run = subprocess.run(
        [sys.executable, "-B", str(SCRIPT)], cwd=ROOT, capture_output=True, text=True, timeout=60
    )
    if run.returncode != 0 or run.stdout != CYCLE_ONE_OUTPUT or run.stderr:
        raise SystemExit(f"Cycle 1 output differs (exit {run.returncode}):\n{run.stdout}{run.stderr}")
    print("Python script inventory and complete Cycle 1 stdout match. Stderr is empty.")


if __name__ == "__main__":
    check_pages()
    check_scripts()
