"""Compare two private JSON page snapshots. All inputs are data. No network or writes."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re
import sys
import unicodedata

LOCKED = ("url", "title", "description", "canonical", "headings", "links", "metadata")
SECTIONS = ("body", "faq")
COLUMNS = {
    "query": "query", "top queries": "query", "queries": "query",
    "keyword": "keyword", "primary keyword": "primary",
    "secondary keyword": "secondary", "long-tail keyword": "long-tail",
    "research query (metrics apply only here)": "primary",
    "page focus for writing (no separate metrics)": "focus",
    "related on-page question": "question",
}


def phrase(text):
    if not isinstance(text, str):
        raise ValueError("Expected a text field")
    return " ".join(re.findall(r"\w+|[+#%]", unicodedata.normalize("NFKC", text).casefold()))


def imports(path, url, single_page=False):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = [s.strip().casefold() for s in next(reader, [])]
        pages = [i for i, col in enumerate(header) if col in ("page", "url", "top pages", "landing page")]
        fields = [(i, COLUMNS[c]) for i, c in enumerate(header) if c in COLUMNS]
        if not fields or len(pages) > 1:
            raise ValueError("Expected keyword or query columns and at most one page column")
        if not pages and not single_page:
            raise ValueError("No page column. Use --single-page only for a page-filtered file")
        found = False
        for row in reader:
            if not row:
                continue
            if len(row) != len(header):
                raise ValueError(f"Malformed CSV at line {reader.line_num}")
            if pages and row[pages[0]].strip() != url:
                continue
            for i, role in fields:
                if row[i].strip():
                    found = True
                    yield row[i].strip(), role
        if not found:
            raise ValueError("No matching phrases for this URL")


def snapshot(page):
    if not isinstance(page, dict):
        raise ValueError("Expected a JSON page object")
    for field in (*LOCKED[:4], *SECTIONS):
        if not isinstance(page.get(field), str):
            raise ValueError("Missing text field " + field)
    if not page["url"].strip() or not page["body"].strip():
        raise ValueError("Supply a URL and visible body text")
    for field in ("headings", "links"):
        if not isinstance(page.get(field), list) or not all(isinstance(x, str) for x in page[field]):
            raise ValueError("Expected a list of strings for " + field)
    if not isinstance(page.get("metadata", {}), dict):
        raise ValueError("Expected a metadata object")
    return {k: [" " + phrase(line) + " " for line in page[k].splitlines()] for k in SECTIONS}


def candidates(page):
    # Suggestions only. A frequent expression is not proof of search demand.
    counts = Counter()
    for field in SECTIONS:
        for line in page[field].splitlines():
            words = phrase(line).split()
            counts.update(" ".join(pair) for pair in zip(words, words[1:]) if min(map(len, pair)) >= 3)
    return [pair for pair, n in counts.most_common(8) if n >= 2]


def compare(before, after, extra=()):
    old, new = snapshot(before), snapshot(after)
    changes = [k for k in LOCKED if before.get(k) != after.get(k)]
    targets = {}
    def add(text, role):
        key = phrase(text)
        if not key:
            raise ValueError("Empty keyword")
        roles = targets.setdefault(key, [])
        if role not in roles:
            roles.append(role)
    for word, role in extra:
        add(word, role)
    words = before.get("keywords", [])
    if not isinstance(words, list):
        raise ValueError("keywords must be a list")
    for word in words:
        add(word, "selected")
    for word in [before["title"], *before["headings"]]:
        if phrase(word):
            add(word, "heading or title")
    suggestions = candidates(before)
    for word in suggestions:
        add(word, "repeated pair")
    issues = []
    rows = []
    if not any(any(r not in ("heading or title", "repeated pair") for r in roles)
               for roles in targets.values()):
        issues.append("No selected keywords or page queries. Review suggested terms first.")
    for key, roles in targets.items():
        pattern = re.compile(" " + re.escape(key) + "(?= )")
        def counts(parts):
            return {s: sum(len(pattern.findall(line)) for line in parts[s]) for s in SECTIONS}
        a, b = counts(old), counts(new)
        lost = [s for s in SECTIONS if a[s] and not b[s]]
        if lost:
            issues.append(f"{key} missing from {', '.join(lost)}")
        if sum(b.values()) >= 3 and sum(b.values()) >= sum(a.values()) + 2:
            issues.append(f"{key} repeated more often. Check for stuffing.")
        rows.append(dict(term=key, roles=roles, before=a, after=b, lost_from=lost))
    return dict(status="hold" if changes or issues else "editor review required",
                changed_fields=changes, issues=issues, coverage=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path, nargs="?")
    parser.add_argument("--csv", type=Path, action="append", default=[])
    parser.add_argument("--single-page", action="store_true")
    args = parser.parse_args()
    try:
        before = json.loads(args.before.read_text(encoding="utf-8-sig"))
        after = json.loads(args.after.read_text(encoding="utf-8-sig")) if args.after else before
        snapshot(before)
        extra = [item for path in args.csv for item in imports(path, before["url"], args.single_page)]
        result = compare(before, after, extra)
        if not args.after:
            result["status"] = "baseline only"
        print(json.dumps(result, indent=2))
        return int(result["status"] == "hold")
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
