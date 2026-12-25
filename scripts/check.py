"""A small, read-only prose check. Findings are prompts for a human editor."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

FILLER = re.compile(
    r"\b(?:in today['’]s fast.paced world|it goes without saying|"
    r"unlock the (?:full )?potential|in order to|at the end of the day)\b", re.I)
ABSOLUTES = re.compile(r"\b(?:guaranteed|always|never|everyone|flawless)\b|100%\s+accurate", re.I)
WORD = re.compile(r"\w+(?:['’-]\w+)*", re.UNICODE)


def check(text):
    findings = []
    seen = {}
    fence = None
    words = 0

    def flag(kind, note):
        findings.append(dict(line=number, kind=kind, note=note))

    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        marker = re.match(r"^(`{3,}|~{3,})", line)
        if fence:
            if re.fullmatch(re.escape(fence[0]) + "{%d,}" % len(fence), line):
                fence = None
            continue
        if marker:
            fence = marker.group()
            continue
        if not line:
            continue
        for char in sorted(set(raw)):
            if unicodedata.category(char) == "Cf" or char in "\u00a0\u202f":
                flag("unicode", "Inspect U+%04X %s in context. It may be intentional." %
                     (ord(char), unicodedata.name(char, "unnamed")))
        line = re.sub(r"`[^`]*`|https?://\S+", " ", line)
        tokens = WORD.findall(line)
        words += len(tokens)
        key = " ".join(line.casefold().split())
        if len(tokens) >= 8:
            if key in seen:
                flag("repeat", "Same wording as line %d." % seen[key])
            seen.setdefault(key, number)
        for kind, pattern in [("filler", FILLER), ("claim", ABSOLUTES)]:
            for match in pattern.finditer(line):
                flag(kind, "Review “%s”." % match.group())
        for part in re.split(r"(?<=[.!?])\s+", line):
            count = len(WORD.findall(part))
            if count > 30:
                flag("length", "%d words on one line without a sentence break." % count)
    return {"words": words, "findings": findings}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", help="UTF-8 Markdown or text file, or - for stdin")
    p.add_argument("--json", action="store_true")
    p.add_argument("--strict", action="store_true", help="Exit 1 on findings")
    args = p.parse_args()
    try:
        text = (sys.stdin.buffer.read().decode("utf-8") if args.file == "-"
                else Path(args.file).read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as exc:
        p.error(str(exc))
    report = check(text)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("%d words, %d suggestions" % (report["words"], len(report["findings"])))
        for item in report["findings"]:
            print("Line {line} [{kind}] {note}".format(**item))
    return int(args.strict and bool(report["findings"]))


if __name__ == "__main__":
    sys.exit(main())
