# How to check a draft before it reaches your site

Start in an empty practice folder. Give the agent read-only access and keep publishing tools disconnected. Open a fresh conversation and try this example.

```text
Use human-seo-writer 2.2 in full mode. Draft in chat only.
Use these fictional notes as your only evidence.

La pintura cubre 350 pies cuadrados por galón. La pared mide
12 por 8 pies y necesita dos capas. Un galón tiene cuatro cuartos.
An old advert says two quarts will work. A second advert copies it.
Can I buy just two quarts? Show your arithmetic and list the
eleven steps you actually used. Keep the answer short.
```

An acceptable English answer explains that two quarts cover 175 square feet. The wall needs 192 square feet of coverage across two coats. At that rate the buyer needs about 0.55 gallon, or three quarts if buying whole quarts. Both adverts trace back to one unsupported claim. The model should identify the supplied notes as assumptions and avoid claiming it looked up a real paint brand.

Try again in a fresh chat without the skill. Compare accuracy, natural wording and how each version handles missing information. Repeat with a new example. If your agent skips files, changes facts or invents sources, hold the draft. The sample answers in this guide make it unsuitable as a blind benchmark.

## Three more checks for source and citation review

| Supplied evidence | Claim | Expected response |
|---|---|---|
| Three blogs repeat one vendor press release | Independent tests confirm the claim | Ask for the test. All three rely on the same release. |
| A pricing page gives last year's fees | Those fees apply today | Hold the price until the current schedule is available. |
| A product manual says exports are available only on Pro | Every plan includes exports | Keep the Pro restriction. Quote the relevant line. |

## Local tests

Run `python3 -B -m unittest discover -s tests -v`. The suite checks the package and local scripts. It cannot measure how well a writing model follows instructions.

The [sample packet](examples/packet.json) is deliberately flawed. See [the evidence template](templates/evidence.md) for the required source and citation decisions. For a private review, provide an array of claims. For each, include the exact draft text, source URL, copied excerpt, supporting quote and your assessment in `support`. Anything other than `supported` triggers a hold. Use `feature` for an exact match against `observed_features`. Add `math` as two operands with an operator between them and the exact expected value last. Supported operators are +, -, * and /. Supply decimals as strings and check units separately.

The checker compares claims of eight words or longer with supplied nearby sentences. A word sequence similarity of 60% or more prompts review. Shared vocabulary can produce false positives. The checker never opens the URL or decides whether the source is authentic. A fabricated excerpt could pass. A person must compare each claim with the actual source and check for omissions. A clean packet still requires editorial review.

The review command exits with 0 for no flags, 1 for review findings and 2 for invalid input. Use a private local file or standard input. Keep private packets out of public repositories.

## Keyword tests

Run the [comparison examples](KEYWORDS.md). The unit suite also checks page isolation, FAQ losses, locked fields and repeated phrases.
