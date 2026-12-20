---
name: seo-humanizer
description: Removes AI-writing tells from French or English text without breaking its SEO (keyword, headings, links, figures), with a scanner that measures before and after. Use to humanize, de-AI, recycle or proofread an article.
---

# seo-humanizer

Rewrites a French or English text in three passes (surface, structure, SEO guard) and measures the result with a deterministic scanner. The final text should read as written by a person and keep everything its ranking depends on.

## When to Use This Skill

- A draft "sounds like AI" and you want to know why, line by line
- Recycling an old article: at least 40% of the wording must really change
- Proofreading a blog post or a service page before publishing
- Checking that a rewrite kept the focus keyword, the H1, the headings, the links and the figures
- Reviewing a batch of AI-assisted drafts in a pre-commit hook or CI

## What This Skill Does

1. **Scores the text** from 0 to 100 with a small model calibrated on public corpora (AUC 0.86 in French and English), and lists every rule over its allowance with the line where it fires.
2. Fixes surface tics: inflated importance, filler phrases, "not X but Y", vague authorities, stacked intensifiers, generic endings, bold-label bullets.
3. Fixes structure: the lesson repeated at the end of every section, identical section templates, vague references, a reader nobody talks to, flat rhythm.
4. Guards SEO: compares before and after and fails if the keyword leaves the H1 or the introduction, a link or a table is lost, or the H1 count changes.
5. Reports: score before and after, rules fixed, guard status and rewrite ratio.

## How to Use

### Install the scanner

```bash
pip install git+https://github.com/blackcat-seo/seo-humanizer
humscan article.md                 # score, issues by line, signals
humscan article.md --profile web   # also flags long dashes
humscan compare before.md after.md -k "focus keyword" --min-rewrite 0.4
```

It reads Markdown, HTML or plain text, detects French or English (`--lang` to force), and needs no other dependency.

### Basic

```
Humanize this article. Focus keyword: "technical SEO audit".
```

Claude keeps a copy of the original, runs `humscan`, rewrites, runs `humscan compare`, and delivers the text with a short report.

### Advanced

```
Recycle this 2023 post for 2026. Keep the URL, the H1 and every link anchor.
At least 40% must be rewritten. Use the web profile.
```

### Method

0. Frame: language, focus keyword (taken from the H1 if not given), type of text, audience, and what is locked (H1, anchors, figures, quotes, product names). Save the original as `before.md`.
1. Diagnose: run the scanner, note the rules over allowance, then read the whole text. About half of the tells have no pattern: uniform rhythm, equal paragraphs, polite content that says nothing.
2. Surface pass: fix rules by severity, highest first. Say what a thing does instead of how important it is. Delete filler without replacing it ("It is important to note that the deadline is 30 days" becomes "The deadline is 30 days"). Name the source and date of "experts say", or drop the claim. Never swap a tic for its synonym.
3. Structure pass: outline the text one line per paragraph, then pick one or two fixes: say the main idea once, break one section's template, replace "a popular tool" with its name, address the reader once, vary sentence length. Applying every fix everywhere creates a new template.
4. SEO guard: `humscan compare before.md after.md -k "keyword"`. `fail` must be fixed before delivery; `warn` must be justified. Anchors and URLs never change unless asked.
5. Final check: target a score of 50 or more, no rule over allowance, no `fail`.
6. Deliver: the text, then the score before and after, the rules fixed, the guard status and anything kept on purpose.

Never invent to humanize: no figure, name, date, quote or anecdote that does not come from the original, the user or a verified source with its link.

## Example

Prompt: "Humanize this intro. Keyword: technical SEO audit."

> In today's ever-changing digital world, SEO plays a crucial role in the success of any business. Whether you are a small business or a large company, it is essential to understand the fundamentals of a technical SEO audit. In this article, we will explore the key steps to optimize your site.

Output:

> A technical SEO audit looks at what search engines manage to crawl, what they index and how fast the pages load. Before working on content, for a small business or a large group alike, it is the first thing to do: an excellent text on a page Google does not index will never be read.

Report on the full article: score 0.0 → 80.9, 25 rules over allowance → 0, SEO guard `pass`, rewrite ratio 81%, no fact added that was not in the original. The before and after (in French, the language of the original) are in the [examples folder](https://github.com/blackcat-seo/seo-humanizer/tree/main/examples); the quotes above are their first paragraphs in English.

Inspired by [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) and [blader/humanizer](https://github.com/blader/humanizer).

## Tips

- A mixed score (30 to 49) deserves a read, not a rewrite: the scanner is tuned to avoid false alarms, so it flags only about half of AI rewrites below 30.
- Under 150 words the statistical signals are unreliable; rely on the rule list.
- In French, long dashes are more frequent in human news than in AI text, so they only count with `--profile web`.
- A text that passes every check but says nothing concrete is not humanized, it is sanded.

## Common Use Cases

- Agencies reviewing freelance or AI-assisted articles before they reach a client
- Content recycling projects with a minimum rewrite ratio
- Bilingual sites that need the same standard in French and English
- CI or pre-commit checks on a docs or blog repository (`humscan --min-score 30`)

Rules catalog: [RULES.md](https://github.com/blackcat-seo/seo-humanizer/blob/main/RULES.md). Method and measurements: [benchmark](https://github.com/blackcat-seo/seo-humanizer/tree/main/benchmark). French version of this skill: [skills/seo-humanizer](https://github.com/blackcat-seo/seo-humanizer/tree/main/skills/seo-humanizer).
