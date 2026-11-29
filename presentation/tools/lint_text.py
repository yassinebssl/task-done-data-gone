"""Plain-text lint for everything the audience reads or hears (slides, notes, speeches).

   python presentation/tools/lint_text.py FILE [FILE ...]      exit code = number of findings

It catches the cheap tells only. The `stop-slop` and `humanizer` skills do the real rewrite; this keeps regressions out.
Quoted text (between “ ” or on `> ` lines) is skipped.
"""
import re
import sys
from pathlib import Path

STOCK = ["delve", "delving", "tapestry", "landscape", "leverage", "leveraging", "leveraged", "robust", "seamless",
         "seamlessly", "crucial", "pivotal", "game-changer", "game changing", "unlock", "testament", "in today's world",
         "in today’s world", "ever-evolving", "realm", "navigate the", "intricate"]
STOCK_RE = re.compile(r"\b(" + "|".join(re.escape(w) for w in STOCK) + r")\b", re.I)
CONTRAST_RE = re.compile(r"\b(?:is|are|was|were|isn't|aren't|it's)?\s*not (?:just|only|merely|simply)\b[^.\n]{0,80}\bbut\b|"
                         r"\bnot (?:just|only) [^.\n]{0,80}[,;]\s*(?:but )?(?:also|it)\b", re.I)
LETS_DIVE_RE = re.compile(r"\blet(?:'|’)s (?:dive|delve|unpack|explore)\b", re.I)
TRIAD_RE = re.compile(r"\b\w+(?: \w+)?, \w+(?: \w+)?,? and \w+(?: \w+)?\b")
CLOSER_RE = re.compile(r"^(?:and )?(?:that(?:'|’)s|that is) (?:the point|it|all|the whole story)\.?$|"
                       r"^simple as that\.?$|^and (?:that|this) (?:matters|changes everything)\.?$", re.I)
BOLD_LABEL_RE = re.compile(r"\*\*[^*\n]{1,40}:\*\*|\*\*[^*\n]{1,40}\*\*:")
QUOTE_RE = re.compile(r"“[^”]*”")


def lint(text: str, path: str = "") -> list[dict]:
    findings = []

    def add(rule, snippet, line):
        findings.append({"rule": rule, "snippet": snippet.strip()[:80], "line": line})

    is_md = str(path).endswith(".md")
    cleaned_lines = []
    for n, raw in enumerate(text.splitlines(), 1):
        if raw.lstrip().startswith(">"):
            cleaned_lines.append("")
            continue
        cleaned_lines.append(QUOTE_RE.sub("", raw))
    for n, line in enumerate(cleaned_lines, 1):
        if not line.strip():
            continue
        for m in STOCK_RE.finditer(line):
            add("stock-word", m.group(0), n)
        for m in CONTRAST_RE.finditer(line):
            add("not-x-but-y", m.group(0), n)
        for m in LETS_DIVE_RE.finditer(line):
            add("lets-dive", m.group(0), n)
        if is_md and not line.lstrip().startswith("|"):
            for m in BOLD_LABEL_RE.finditer(line):
                add("bold-label", m.group(0), n)
        if CLOSER_RE.match(line.strip()):
            add("closer", line, n)
    body = " ".join(cleaned_lines)
    words = max(1, len(body.split()))
    if body.count("—") * 100 / words > 2:
        add("dashes", f"{body.count('—')} em dashes in {words} words", 0)
    for para in re.split(r"\n\s*\n", "\n".join(cleaned_lines)):
        hits = TRIAD_RE.findall(para)
        if len(hits) >= 2:
            add("triads", hits[0], 0)
    return findings


def lint_files(paths) -> int:
    total = 0
    for p in map(Path, paths):
        for f in lint(p.read_text(encoding="utf-8"), str(p)):
            print(f"{p}:{f['line']}: {f['rule']}: {f['snippet']}")
            total += 1
    return total


if __name__ == "__main__":
    sys.exit(min(lint_files(sys.argv[1:]), 125))
