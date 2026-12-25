"""Read and validate the local skill collection. Never execute upstream commands."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGES = {
    "keyword-preservation": "Record page terms and locked fields. Compare again before final verification.",
    "content-strategy": "Choose a reader question. Check for overlap with existing pages.",
    "seo-content-brief": "Plan a short answer and supporting example. Keep search guesses explicit.",
    "content-research-writer": "Collect original evidence and an outline. Keep quotes traceable.",
    "source-verification": "Trace each source to its origin and record conflicts or missing evidence.",
    "citation-check-skill": "Compare each assertion with the exact cited passage, figures and conditions.",
    "copywriting": "Draft only what the evidence supports. Never invent a benefit or testimonial.",
    "humanizer": "Keep the author's voice. Preserve conditions, quantities, negatives and quotes.",
    "copy-editing": "Check the requested scope, clarity and proof. Compare with the source again.",
    "seo-content": "Check whether the reader can act and whether expertise and limits are clear.",
    "verification-before-completion": "Require fresh evidence for every reported check. Mark skipped checks.",
}
ROUTES = {"full": range(11), "ideas": (0,1,2,3,4,5,10), "edit": (0,3,4,5,7,8,9,10),
          "audit": (0,1,3,4,5,9,10), "draft": range(11)}


def load(root=ROOT):
    lock = json.loads((root / 'sources.json').read_text(encoding='utf8'))
    if set(lock) != set(STAGES):
        raise ValueError("Unexpected skill list")
    result = {}
    for name in STAGES:
        files = lock[name]["files"]
        if "original.md" not in files:
            raise ValueError("Missing original for " + name)
        for local, (_, digest) in files.items():
            path = root / 'originals' / name / local
            if not path.resolve().is_relative_to((root / 'originals').resolve()):
                raise ValueError("Unsafe reference path")
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Changed file " + str(path))
            if local == 'original.md':
                result[name] = data.decode('utf8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=ROUTES, nargs="?", default="full")
    parser.add_argument("--read", choices=STAGES, help="Show one original after verification")
    args = parser.parse_args()
    try:
        originals = load()
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    if args.read:
        print(originals[args.read])
        return
    print("Eleven skill files and their locked references match. Editorial work is pending.")
    for i in ROUTES[args.mode]:
        name = list(STAGES)[i]
        if name == "verification-before-completion" and args.mode in ("full", "edit", "draft"):
            print("Recheck step 1 against the final copy. Hold any unresolved losses.")
        print(f"{i+1}. originals/{name}/original.md  {STAGES[name]}")


if __name__ == "__main__":
    main()
