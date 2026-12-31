![Human SEO Writer 2.4. Turn rough notes into an English draft with sources.](assets/masthead.svg)

# Human SEO Writer

A customer asks, “Can I export my files?” Your draft says yes. The manual says only people on the Pro plan can do it.

That one missing word could cost someone an afternoon.

Human SEO Writer helps your writing agent catch details like this. Give it rough notes in any language, a page or a piece of product code. It drafts in plain English and shows which claims still need checking. You can request another language for the final copy. Review notes stay in English.

![A manual limits exports to Pro accounts. Check the original terms, spot the missing condition and write “Exports require Pro.”](assets/evidence.svg)

## Check a whole batch with version 2.4.0

[Use an approved CSV plan](PLAN.md) to keep exact phrases in their assigned sections, flag repeated introductions and compare the final text with both earlier drafts. The checker asks for evidence of each intended answer. An editor still needs to judge that evidence.

## Keep the search terms your readers use

Suppose someone finds your page by searching for “tiles per box.” A shorter FAQ might lose those words while keeping the arithmetic right. The new keyword check compares the two versions before you approve an edit.

![Example comparison. The draft dropped tiles per box from the FAQ. The revised answer puts it back once.](assets/coverage.svg)

Try this with a page you already have.

```text
Use Human SEO Writer to edit this FAQ in chat. Keep the existing
title, headings, links and metadata. Compare the original and draft
against my keyword list. Show me any lost phrases or awkward repeats.
```

[Run the example and import a Search Console CSV](KEYWORDS.md). Keep your real exports private.

## How it works

One folder contains eleven skills. Each full draft goes through all eleven. A quick edit or audit uses a shorter route. Keyword preservation and both evidence checks stay in every route.

| Step | Skill | Question it helps answer |
| --- | --- | --- |
| 1 | [SEO Keyword Preservation](originals/keyword-preservation/original.md) | Which phrases and page details must survive the edit? |
| 2 | [Content Strategy](originals/content-strategy/original.md) | What does the reader still need to know? |
| 3 | [Claude SEO Content Brief](originals/seo-content-brief/original.md) | Where should the answer go? |
| 4 | [Content Research Writer](originals/content-research-writer/original.md) | Which facts and examples do we have? |
| 5 | [Source Verification](originals/source-verification/original.md) | Who made the claim first? Are the other sources independent? |
| 6 | [Citation Check](originals/citation-check-skill/original.md) | Does the passage support these exact words and numbers? |
| 7 | [Copywriting](originals/copywriting/original.md) | Can the reader act on the answer? |
| 8 | [Humanizer](originals/humanizer/original.md) | Does this sound like the writer? |
| 9 | [Copy Editing](originals/copy-editing/original.md) | Did we lose an exception when we shortened it? |
| 10 | [Claude SEO Content](originals/seo-content/original.md) | Is the page useful and clear about its limits? |
| 11 | [Superpowers Verification](originals/verification-before-completion/original.md) | What did we actually check? |

Your agent reads the original instructions as it works. This package includes two Claude SEO skills. Full plugins, external commands and paid services are outside the bundle. See [credits and licenses](THIRD-PARTY-NOTICES.md) for the exact upstream versions.

## Try it on a sample first

[Download the ZIP](https://github.com/hshakir15/human-seo-writer/archive/refs/heads/main.zip), extract it and rename the extracted folder to `human-seo-writer`. Start in an empty practice project. Put the folder named `human-seo-writer` in the location for your editor. Keep [SKILL.md](SKILL.md) directly inside that folder. Keep your older version separate.

| Editor | Project folder |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/human-seo-writer/` |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/human-seo-writer/` |
| [Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/human-seo-writer/` |
| Other editors with local file access | Ask the agent to open the extracted `SKILL.md` and follow its linked instructions. |

Start a fresh chat. Ask your agent to show the version and the paths it can read. Look for version 2.2.0. If it finds an older copy, check the project folder and your global skills directory.

Paste this into your agent.

```text
Use human-seo-writer in full mode to draft a short answer for a pottery studio.

Guests can cancel from their booking email. Classes run on London time.
A guest booked Saturday at 10 am. They want to cancel.
What can we safely tell them? Flag missing details. Draft in chat only.
```

A good answer explains where to cancel and asks about the refund deadline. If it promises a full refund, ask which sentence supports that promise. The brief gives no refund policy.

## Pick a job

| If you need… | Ask the agent… |
| --- | --- |
| A topic | “Read this page and suggest three questions it leaves unanswered. Which one would you tackle first?” |
| A guide | “Walk a first-time buyer through this decision. Give one example and show where the figures came from.” |
| A light edit | “Keep my opening line. Cut the repetition and point out any claim I should double-check.” |
| An audit | “Compare the FAQ with the actual product settings. Show me where the two disagree.” |

For a new project, start with the [short brief](templates/brief.md). For an existing site, share a single page and its closest neighbor. Ask which question each page answers. Sometimes the best edit is to leave a page alone.

[Read the worked examples](examples/field-notes.md) · [Check a source](templates/evidence.md) · [Review a draft](references/review.md)

## Where SEO fits

Start with what someone might type into search. If you have actual search queries, share a few anonymized examples. The skill tells the agent to distinguish guesses from measured demand and to preserve existing URLs and metadata during edits.

A calculator page should explain why seven packs of flooring leave a room unfinished. A software page should tell you which plan includes exports. Those details give people a reason to stay.

## Check the installation

Run these from the skill folder with Python 3.9 or later.

```sh
python3 -B scripts/workflow.py full
python3 -B scripts/review.py examples/packet.json
```

The first command checks every locked file and lists the reading order. It does no writing or research. The second deliberately exits with code 1. The fictional sample includes bad arithmetic, an unconfirmed feature, repeated wording and missing evidence. [See the test guide](TESTING.md) before using your own drafts.

## Optional local checker

The skill works without Python. If you have Python 3.9 or newer, you can also run a quick check on a saved English draft. From this repository’s root, try the included sample.

```sh
python3 scripts/check.py examples/draft.md
```

The report points to phrases worth cutting, absolute claims, unusually long lines, repeated wording and invisible formatting characters. It skips fenced code. Try `--json` for structured results or `--strict` to exit with code 1 when it finds suggestions. Use `-` to read standard input. On Windows, replace `python3` with `py -3`.

The checker reads the file locally and never changes it. It uses a few simple English rules, so expect false positives. A nonbreaking space in a price can be useful. A quoted example may deliberately sound awkward.

## A few honest limits

- This is an instruction set for an AI agent. It cannot certify human authorship, detect statistical watermarks or guarantee search rankings.
- Research depends on the sources and browsing tools your agent can access. Check the links yourself before publication, especially for health, money or legal guidance.
- The local script needs no API key. Your editor or model provider may charge for usage and may process what you share. Keep private drafts outside the public repository.
- Drafts stay in chat by default. Review the copy and any open questions before you publish. Agent instructions alone cannot enforce permissions.

## Working on the skill

Run `python3 -m unittest discover -s tests -v` to check the local script and skill header. For a writing change, show us a sentence that got better and one that should stay exactly as it was.

[Contributing](CONTRIBUTING.md) · [Credits](THIRD-PARTY-NOTICES.md) · [MIT license](LICENSE)
