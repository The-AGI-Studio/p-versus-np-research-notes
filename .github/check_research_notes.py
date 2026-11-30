
"""Verify the disclosures, local links, and published Cycle 1 reproduction."""
from functools import cache
from html import unescape
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
import posixpath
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
DESTINATION = r"<(?:\\.|[^<>\n])*>|(?:\\.|[^\s()<>\\]|\((?:\\.|[^()\\\n])*\))+"
LINK = re.compile(
    rf"\]\([ \t]*(?P<inline>{DESTINATION})"
    rf"|^[ ]{{0,3}}\[[^\]\n]+\]:[ \t]*(?P<reference>{DESTINATION})",
    re.MULTILINE,
)
FENCE = re.compile(r"^[ ]{0,3}(?P<fence>`{3,}|~{3,})(?P<tail>.*)$")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", re.DOTALL)
HEADING = re.compile(
    r"^[ ]{0,3}#{1,6}[ \t]+(?P<atx>[^\n]+)"
    r"|^(?P<setext>[^\n]+)\n[ ]{0,3}(?:=+|-+)[ \t]*$",
    re.MULTILINE,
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
    source = markdown(ROOT / "README.md")
    heading, _, remainder = source.partition("\n\n")
    intro = remainder.partition("\n\n")[0]
    # Keep the first paragraph in plain Markdown so a hidden copy cannot
    # satisfy the visible disclosure. Plain text and bold are both allowed.
    if (
        not re.fullmatch(r"# [^<>\n]+", heading)
        or not intro
        or intro.startswith((" ", "\t", "#", ">", "- ", "+ ", "* ", "~"))
        or re.match(r"\d+[.)]\s", intro)
        or any(character in intro for character in "<>[]\n\\`")
    ):
        raise SystemExit("README disclosures must be in the visible opening paragraph")
    visible = intro.replace("**", "")
    for statement in DISCLOSURES:
        if statement not in visible:
            raise SystemExit(f"README missing disclosure: {statement}")


def without_examples(source):
    lines = []
    opening = None
    in_comment = False
    for line in source.splitlines():
        match = FENCE.fullmatch(line)
        if opening is not None:
            if (
                match and match["fence"][0] == opening[0]
                and len(match["fence"]) >= len(opening) and not match["tail"].strip()
            ):
                opening = None
            continue
        if not in_comment and match and (
            match["fence"][0] == "~" or "`" not in match["tail"]
        ):
            opening = match["fence"]
            continue

        # Keep positions aligned so literal comment markers in code spans
        # cannot hide links in the prose that follows them.
        markers = INLINE_CODE.sub(lambda code: " " * len(code[0]), line)
        position = 0
        visible = []
        while position < len(line):
            delimiter = "-->" if in_comment else "<!--"
            boundary = markers.find(delimiter, position)
            if not in_comment:
                visible.append(line[position:] if boundary == -1 else line[position:boundary])
            if boundary == -1:
                break
            position = boundary + len(delimiter)
            in_comment = not in_comment
        lines.append("".join(visible))
    return "\n".join(lines)


class HTMLTargets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if value is None:
                continue
            if name == "href" or (name == "src" and tag in {"img", "source"}):
                self.links.append(value)
            if name == "id" or (tag == "a" and name == "name"):
                self.anchors.add(value)


@cache
def page_source(page):
    return without_examples(markdown(page))


@cache
def anchors(page):
    source = page_source(page)
    html = HTMLTargets()
    html.feed(INLINE_CODE.sub("", source))
    known = set()
    for match in HEADING.finditer(source):
        label = match["atx"] or match["setext"]
        label = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", label)
        label = unescape(re.sub(r"<[^>]*>", "", label)).strip().lower()
        slug = "".join(
            "-" if char == " " else char for char in label
            if char.isalnum() or char in " _-"
        )
        candidate = slug
        number = 1
        while candidate in known:
            candidate = f"{slug}-{number}"
            number += 1
        known.add(candidate)
    return known | html.anchors


def resolve_target(page, path):
    if not path:
        return page
    if "\\" in path:
        return None
    parent = "" if path.startswith("/") else page.parent.relative_to(ROOT).as_posix()
    path = posixpath.normpath(posixpath.join(parent, path.lstrip("/")))
    target = ROOT
    for part in PurePosixPath(path).parts:
        if part in {"..", ".git"} or not target.is_dir():
            return None
        # GitHub is case-sensitive even on a case-insensitive local clone.
        if part not in {child.name for child in target.iterdir()}:
            return None
        target /= part
    return target if target.resolve().is_relative_to(ROOT) else None


def markdown_links(source):
    for match in LINK.finditer(source):
        link = match["inline"] or match["reference"]
        if link.startswith("<"):
            link = link[1:-1]
        yield unescape(re.sub(r"\\([()<> ])", r"\1", link))


def check_links():
    count = 0
    for page in sorted(ROOT.rglob("*.md")):
        if ".git" in page.relative_to(ROOT).parts:
            continue
        source = INLINE_CODE.sub("", page_source(page))
        html = HTMLTargets()
        html.feed(source)
        for link in (*markdown_links(source), *html.links):
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = resolve_target(page, unquote(url.path))
            fragment = unquote(url.fragment)
            if target and fragment and target.is_dir():
                target = target / "README.md"
            if (
                target is None
                or (fragment and (
                    not target.is_file() or target.suffix.lower() != ".md"
                    or fragment not in anchors(target)
                ))
            ):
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
