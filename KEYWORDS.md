# Keep important wording through an edit

A page can keep its title and lose the question that brought someone there. Compare the body and FAQ separately. Take the results to an editor before publishing.

For an approved CSV with A, B and C rows, use [the batch comparison](PLAN.md). A list of individual phrase checks cannot validate a whole plan.

## Try the example

Run from the skill folder with Python 3.9 or newer. On Windows you can use `py -3` in place of `python3`.

```sh
python3 -B scripts/keywords.py examples/before.json --csv examples/queries.csv
python3 -B scripts/keywords.py examples/before.json examples/lost.json --csv examples/queries.csv
python3 -B scripts/keywords.py examples/before.json examples/after.json --csv examples/queries.csv
```

The first command records the original counts. The second deliberately exits with code 1 because “tiles per box” disappeared from the FAQ. The last keeps it once. No files are written. For chat-only work, ask your agent to show the same comparison in its reply.

## Protect new wording during humanization

Use `--require` for wording the owner explicitly wants verbatim. Give the section (`body` or `faq`) and the exact phrase. Compare to the original and the draft immediately before rewriting. Use private snapshots of the same page.

```sh
python3 -B scripts/keywords.py original.json final.json --require body "keyword intention"
python3 -B scripts/keywords.py pre-edit.json final.json --require body "keyword intention"
```

Repeat the option for additional approved phrases. A final comparison exits 1 if even one required phrase is absent, including phrases absent from the original. The report lists literal counts in `required_exact`. Case, spacing and punctuation matter within the phrase. The checker uses word boundaries and compares one line at a time. A baseline alone is informational.

“Check the keyword intention before writing” can become “Start by checking the keyword intention.” Changing it to “Check search intent first” fails the explicit lock. A page that keeps the phrase and gives the wrong answer still fails editorial review.

## Use your own page

1. Copy [the original example](examples/before.json) into a private folder outside this repository. Supply the exact URL, title, description, canonical, headings, link destinations, visible body and FAQ text. Use an empty string or list only for a field that really is empty. Keep headings out of the body. Put each paragraph on its own line using JSON line breaks (`\n`). Use the optional metadata object for robots directives, social tags and any additional values you want compared.
2. Put one important phrase per item in the original `keywords` list. Pick a main term, relevant supporting terms and distinctive questions. The checker always reads the original list. It also suggests the title, headings and up to eight repeated word pairs. Suggestions may be noise. Review them in context.
3. Make a second snapshot of the draft using the same structure. Keep the final edited wording in the body and FAQ fields. The checker compares supplied snapshots only. It cannot read your CMS or infer fields you omitted.
4. Add a CSV if available. Run the sample commands with private paths. To use more than one file, repeat `--csv`.

### Search Console

In Performance, filter by the exact page, then export the Queries table. Use the CSV inside the export. A typical English file has a `Top queries` column and no URL. Confirm that you filtered it to the page being checked with this command.

```sh
python3 -B scripts/keywords.py private/before.json private/after.json --csv private/Queries.csv --single-page
```

Only use that flag when **every** file without a URL column belongs to this exact page. A site-wide list of queries cannot be joined to a separate list of pages by row number. If you have a combined report, the checker selects rows whose URL matches the original exactly, including the trailing slash. No API key or paid service is used.

### Other research files

Use UTF-8, comma-separated columns and one phrase per cell. English headers ignore capitalization. Rename translated headers in a private copy.

| Purpose | Recognized headers |
| --- | --- |
| Page identifier | Page, URL, Top pages, Landing page, Assigned destination URL, Final primary destination, Primary destination, Recommended destination |
| Query | Top queries, Query, Queries |
| Chosen targets | Keyword, Original keyword, Primary keyword, Secondary keyword, Long-tail keyword |
| Research map | Research query (metrics apply only here), Page focus for writing (no separate metrics), Related on-page question |

Use exactly one recognized page column. A relative path must match a relative snapshot URL. Fragments such as `#weekly` stay distinct. For reports with both old and final destinations, use the final destination column and retain the original query for tracing. Supporting guide and evidence URLs are ignored.

Metrics and comparison-only alternatives are ignored. No search volumes are estimated.

## Read the report

- **Baseline only** means no second file was supplied.
- **Hold** means a field changed, a phrase left a section, repetition needs review or the term list is missing. Fix the draft or document an approved exception.
- **Editor review required** means the supplied data passed the mechanical checks. Review accuracy and natural wording yourself.

Code 0 means baseline or no flags, 1 means hold and 2 means invalid input. A term that never appeared in the original is visible in the report without an obligation to insert it. The repetition warning starts at three total mentions with an increase of at least two. This is a review heuristic. Check pre-existing repetition and awkward synonyms manually.

Matching ignores case and most punctuation, preserves +, # and %, and uses whole words on one line. Check numbers, languages without word spaces, abbreviations, meaning and variants manually. Lost words can be harmless. Changing “can” to “cannot” can reverse a promise even if every target remains. No tool can guarantee rankings.
