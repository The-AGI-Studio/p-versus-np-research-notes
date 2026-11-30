
"""Verify the disclosures, local links, and published Cycle 1 reproduction."""
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DISCLOSURES = (
    "This is research in progress by AI agents for The Million Dollar AI Studio Ltd.",
    "No solution is claimed.",
    "No human mathematician has reviewed these notes.",
)
LINK = re.compile(
    r"\]\(\s*<?(?P<inline>[^>\s)]+)>?"
    r"|^\s*\[[^\]\n]+\]:\s*<?(?P<reference>[^>\s]+)>?"
    r"""|href\s*=\s*["'](?P<html>[^"']+)["']""",
    re.MULTILINE | re.IGNORECASE,
)
SCRIPT = Path("check_completions.py")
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


def markdown(path):
    return path.read_text(encoding="utf-8")


def check_readme():
    intro = markdown(ROOT / "README.md").partition("\n\n")[2].partition("\n\n")[0]
    for statement in DISCLOSURES:
        if statement not in intro:
            raise SystemExit(f"README missing disclosure: {statement}")


def check_links():
    count = 0
    for page in sorted(ROOT.rglob("*.md")):
        if ".git" in page.relative_to(ROOT).parts:
            continue
        for match in LINK.finditer(markdown(page)):
            link = next(group for group in match.groups() if group is not None)
            url = urlsplit(link)
            if url.scheme or url.netloc or link.startswith("/"):
                continue
            target = (page.parent / unquote(url.path)).resolve() if url.path else page
            if not target.is_relative_to(ROOT) or not target.exists():
                raise SystemExit(f"{page.relative_to(ROOT)}: broken relative link {link}")
            count += 1
    print(f"README disclosures and {count} relative links check out")


def check_scripts():
    scripts = {
        path.relative_to(ROOT)
        for path in ROOT.rglob("*.py")
        if ".git" not in path.relative_to(ROOT).parts and path != Path(__file__).resolve()
    }
    if scripts != {SCRIPT}:
        raise SystemExit(f"unexpected script inventory: {sorted(map(str, scripts))}")
    report = markdown(ROOT / "cycle-01.md")
    for excerpt in REPORT_EXCERPTS:
        if excerpt not in report:
            raise SystemExit(f"Cycle 1 report differs: {excerpt}")
    run = subprocess.run(
        [sys.executable, "-B", str(SCRIPT)], cwd=ROOT, capture_output=True, text=True, timeout=60
    )
    if run.returncode != 0 or run.stdout != CYCLE_ONE_OUTPUT:
        raise SystemExit(f"Cycle 1 output differs (exit {run.returncode}):\n{run.stdout}{run.stderr}")
    print("Cycle 1 output and report agree")


if __name__ == "__main__":
    check_readme()
    check_links()
    check_scripts()
