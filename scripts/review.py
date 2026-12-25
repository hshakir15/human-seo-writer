"""Check an explicit evidence packet locally. No network or file writes."""
import argparse
import json
import sys
from difflib import SequenceMatcher
from fractions import Fraction
from operator import add, sub, mul, truediv
from pathlib import Path
from urllib.parse import urlsplit

OPS = {"+": add, "-": sub, "*": mul, "/": truediv}


def review(packet):
    issues = []
    claims = packet["claims"]
    if not isinstance(claims, list) or not claims:
        raise ValueError("List at least one claim")
    for i, claim in enumerate(claims, 1):
        if not isinstance(claim, dict) or not str(claim.get("text", "")).strip():
            raise ValueError("Missing claim text")
        def flag(kind):
            issues.append({"claim": i, "issue": kind})
        url = urlsplit(claim.get("url", ""))
        if url.scheme not in ("http", "https") or not url.hostname:
            flag("missing source URL")
        quote = claim.get("quote", "").strip()
        if not quote or quote not in claim.get("excerpt", ""):
            flag("missing or unmatched quote")
        if claim.get("provenance") != "checked":
            flag("source origin unresolved")
        if claim.get("citation") != "matches":
            flag("citation needs review")
        for condition in claim.get("required_terms", []):
            if condition.casefold() not in claim["text"].casefold():
                flag("missing qualification: " + condition)
        if claim.get("support") != "supported":
            flag("unresolved evidence")
        if "feature" in claim and claim["feature"] not in packet.get("observed_features", []):
            flag("unconfirmed feature")
        if "math" in claim:
            a, op, b, expected = claim["math"]
            if OPS[op](Fraction(str(a)), Fraction(str(b))) != Fraction(str(expected)):
                flag("arithmetic mismatch")
        words = claim["text"].casefold().split()
        for other in packet.get("nearby", []):
            if len(words) >= 8 and SequenceMatcher(None, words, other.casefold().split()).ratio() >= .60:
                flag("possible overlap")
                break
    return {"claims": len(claims), "issues": issues,
            "status": "hold" if issues else "editor review required"}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("packet", help="JSON file or - for standard input")
    args = p.parse_args()
    try:
        data = sys.stdin.buffer.read() if args.packet == "-" else Path(args.packet).read_bytes()
        result = review(json.loads(data))
    except (ValueError, TypeError, KeyError, AttributeError, OSError, ArithmeticError) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))
    sys.exit(int(bool(result["issues"])))
