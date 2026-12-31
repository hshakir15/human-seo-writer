# Check an approved protection plan

Use Python 3.9+ from the skill folder. The checker reads local files and prints JSON. Keep private material outside the skill repository. Use a separate directory for each trial.

## Freeze the plan before editing

Use the original UTF-8 CSV. Record its SHA-256 digest before drafting. On Windows use Get-FileHash with SHA256 and convert the hash to lowercase. Preserve the original bytes, including line endings. Use the recorded digest on every run. Approval applies to wording and sections too. Changing either requires a new plan and review.

```csv
Page URL,Original keyword,Protection category,Protected section,Case policy
/tiles/,tile calculator,A,body,strict
/tiles/,tiles per box,B,faq,
/tiles/,free design,C,body,
```

The first four headers are required. Extra columns are allowed. Country and Search intent appear in the report when present. Use body or faq. Keep one query per row. A row ID is its position starting at 1 after the header, counting nonempty records.

- A or Category A - Exact Protected requires the full phrase in the final section. Missing phrases trigger a hold even when absent from the original. Default strict preserves case, internal spaces and punctuation. Only an explicit ignore-case policy allows differences in capitalization. Both literal and policy counts are shown.
- B or Category B - Meaning-Protected requires answer evidence. A natural variation can work if the answer addresses the actual question.
- C or Category C - Research Opportunity is optional. Do not force it into the text.

## Compare all pages

Use the [snapshot schema](KEYWORDS.md) in three folders under snapshots named original, pre-humanization and final-humanized. Each folder needs exactly one JSON file per distinct plan URL. Use --origin for root-relative CSV paths when the snapshots use absolute URLs. Matching retains paths, trailing slashes, query strings and fragments. Never use a URL from the CSV as a file path or a command.

```sh
python -B scripts/plan.py plan.csv snapshots --origin https://example.org --expect-sha256 DIGEST --require-edit https://example.org/tiles/
```

Replace DIGEST with the recorded lowercase hash. Repeat --require-edit for each page that must receive a real body edit. This flag detects unchanged normalized body words. Review the actual diff for substance. A one-word change alone is poor evidence of improvement. Repeated first four words flag a review, including similar “Use this … calculator to” openings. Assess whether the repetition is helpful.

The first run without evidence lists every A and B row needing review. Keep the report. Counts are ordered original, pre-humanization, final. Both comparisons retain existing warnings about phrase loss, changed fields and repetition. The single-page --require option belongs to keywords.py only.

## Supply evidence and rerun

Add --evidence evidence.json to the same command. Copy each term and resolved URL from the corresponding report row. Use the approved hash. Example evidence for rows 1 and 2 follows.

```json
{
  "plan_sha256": "DIGEST",
  "rows": {
    "1": {
      "url": "https://example.org/tiles/",
      "term": "tile calculator",
      "kind": "interaction",
      "method": "Desktop browser",
      "steps": "Enter tile count and pack size, then calculate.",
      "inputs": "25 tiles, 12 per box",
      "expected": "3 boxes",
      "observed": "3 boxes",
      "reason": "The calculator rounded the partial box up."
    },
    "2": {
      "url": "https://example.org/tiles/",
      "term": "tiles per box",
      "kind": "passage",
      "quote": "Divide the tile count by the number of tiles per box and round up.",
      "reason": "The FAQ explains how pack size changes the order."
    }
  }
}
```

For questions about using a feature, test the actual feature. Log the expected result independently before testing. Preserve raw evidence separately. Compare expected and observed in the same format. For an informational answer, quote a contiguous passage in the assigned final section. Check the actual claim, arithmetic, jurisdiction, units and dates against reliable sources. Use kind unsupported or partial with a reason for unresolved targets. They remain on hold. Never manufacture evidence to clear a warning.

Exit 2 means invalid input or incomplete page inventory. Exit 1 means hold. Exit 0 means ready for editorial review only. The script checks submitted evidence for completeness and consistency. It cannot judge relevance, confirm a browser was run, verify originality or authorize publication.
