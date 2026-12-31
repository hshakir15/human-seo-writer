"""Read-only batch gate for approved protection plans and private page snapshots."""
import argparse
import csv
import hashlib
import io
import json
from collections import defaultdict
from pathlib import Path
import re
from urllib.parse import urlsplit

if __package__:
    from .keywords import compare, exact_count, phrase, snapshot, SECTIONS
else:
    from keywords import compare, exact_count, phrase, snapshot, SECTIONS

STAGES = ("original", "pre-humanization", "final-humanized")
FIELDS = ("Page URL", "Original keyword", "Protection category", "Protected section")
CATEGORIES = {"Category A - Exact Protected": "A", "Category B - Meaning-Protected": "B",
              "Category C - Research Opportunity": "C", "A": "A", "B": "B", "C": "C"}


def read_plan(raw, origin):
    if origin:
        parsed = urlsplit(origin)
        if parsed.scheme not in ("https", "http") or not parsed.hostname or origin != f"{parsed.scheme}://{parsed.netloc}":
            raise ValueError("Use an HTTP(S) origin without a trailing slash")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    headers = reader.fieldnames or []
    if len(set(headers)) != len(headers) or not set(FIELDS).issubset(headers):
        raise ValueError(f"Use unique headers including {FIELDS}")
    rows = []
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"Malformed plan row {reader.line_num}")
        url, term, kind, section = [row[key] for key in FIELDS]
        case = row.get("Case policy", "") or "strict"
        if (not url.strip() or url != url.strip() or url.startswith("//") or
                not phrase(term) or term != term.strip() or len(term.splitlines()) != 1 or
                kind not in CATEGORIES or section not in SECTIONS or case not in ("strict", "ignore-case")):
            raise ValueError(f"Invalid plan row {reader.line_num}")
        rows.append(dict(id=str(len(rows)+1), url=origin+url if url.startswith("/") else url,
                         term=term, category=CATEGORIES[kind], section=section, case=case,
                         country=row.get("Country", ""), intent=row.get("Search intent", "")))
    if not rows:
        raise ValueError("Empty plan")
    return rows


def pages(folder):
    result = {}
    for path in folder.glob("*.json"):
        page = json.loads(path.read_text(encoding="utf-8-sig"))
        snapshot(page)
        if page["url"] in result:
            raise ValueError(f"Duplicate snapshot URL in {folder}")
        result[page["url"]] = page
    return result


def evidence_check(row, page, record):
    if not isinstance(record, dict) or record.get("term") != row["term"] or record.get("url") != row["url"]:
        return "missing or mismatched evidence"
    def filled(*keys):
        return all(isinstance(record.get(k), str) and record[k].strip() for k in keys)
    if not filled("reason"):
        return "missing explanation"
    if record.get("kind") == "passage" and filled("quote"):
        if record["quote"] in page[row["section"]]:
            return None
        return "quote absent from final section"
    if record.get("kind") == "interaction" and filled("steps", "inputs", "expected", "observed", "method"):
        if record["expected"].strip() == record["observed"].strip():
            return None
        return "expected and observed differ"
    return "partial, unsupported or incomplete evidence"


def audit(raw, root, origin="", evidence=None, edits=()):
    rows = read_plan(raw, origin)
    digest = hashlib.sha256(raw).hexdigest()
    groups = defaultdict(list)
    for row in rows:
        groups[row["url"]].append(row)
    records = {}
    if evidence is not None:
        if not isinstance(evidence, dict) or evidence.get("plan_sha256") != digest:
            raise ValueError("Evidence does not match the approved CSV bytes")
        records = evidence.get("rows")
        if not isinstance(records, dict) or set(records) - {r["id"] for r in rows}:
            raise ValueError("Expected evidence keyed by plan row number")
    if set(edits) - set(groups):
        raise ValueError("Requested edit URL outside plan")
    stages = [pages(root / stage) for stage in STAGES]
    for stage, values in zip(STAGES, stages):
        if set(values) != set(groups):
            raise ValueError(f"{stage} missing or extra URLs: {sorted(set(values) ^ set(groups))}")
    issues, reports = [], {}
    openings = defaultdict(list)
    for url, targets in groups.items():
        original, pre, final = versions = [stage[url] for stage in stages]
        for row in targets:
            section, term = row["section"], row["term"]
            texts = [p[section] for p in versions]
            row["literal"] = [exact_count(t, term) for t in texts]
            counts = row["literal"]
            if row["case"] == "ignore-case":
                counts = [exact_count(t.casefold(), term.casefold()) for t in texts]
            row["counts"] = counts
            if row["category"] == "C":
                row["evidence"] = "optional"
                continue
            if row["category"] == "A" and not counts[-1]:
                issues.append(f"Row {row['id']} required phrase missing in {section}: {term}")
            error = evidence_check(row, final, records.get(row["id"]))
            row["evidence"] = error or "record supplied, editorial review required"
            if error:
                issues.append(f"Row {row['id']} {error}")
        # Keep the existing loss, immutable-field and repetition checks on both drafts.
        extra = [(r["term"], "plan") for r in targets if r["category"] == "A"]
        comparisons = {}
        for name, source in zip(STAGES, (original, pre)):
            check = compare(source, final, extra)
            comparisons[name] = check
            if check["status"] == "hold":
                issues.append(f"{url} review changes against {name}")
        changed = [s for s in SECTIONS if phrase(original[s]) != phrase(final[s])]
        if url in edits and "body" not in changed:
            issues.append(f"{url} requested body edit missing")
        reports[url] = dict(changed_sections=changed, comparisons=comparisons)
        intro = phrase(final["body"].strip().splitlines()[0])
        intro = re.sub(r"^use this (?:\w+ ){0,6}calculator to\b", "use this calculator to", intro)
        openings[" ".join(intro.split()[:4])].append(url)
    repeated = {k: v for k, v in openings.items() if k and len(v) >= 2}
    if repeated:
        issues.append("Review repeated openings")
    return dict(status="hold" if issues else "editor review required", plan_sha256=digest,
                rows=rows, pages=reports, repeated_openings=repeated, issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("snapshots", type=Path)
    parser.add_argument("--origin", default="")
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--require-edit", action="append", default=[], metavar="URL")
    parser.add_argument("--expect-sha256")
    args = parser.parse_args()
    try:
        raw = args.plan.read_bytes()
        if args.expect_sha256 is not None and hashlib.sha256(raw).hexdigest() != args.expect_sha256:
            raise ValueError("Approved plan changed")
        evidence = None if not args.evidence else json.loads(args.evidence.read_text(encoding="utf-8-sig"))
        result = audit(raw, args.snapshots, args.origin, evidence, args.require_edit)
        print(json.dumps(result, indent=2))
        return int(result["status"] == "hold")
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
