<p align="center">
<pre>
  /\_/\     seo-humanizer
 ( o.o )    AI-writing tells, French and English. Measured. SEO-safe.
  &gt; ^ &lt;     A scanner, a score, a guard, and a rewriting method.
</pre>
</p>

<p align="center">
<a href="https://blackcat-seo.github.io/seo-humanizer/"><b>Try it in your browser</b></a> ·
<a href="https://huggingface.co/spaces/BlackcatSEO/seo-humanizer">Hugging Face</a> ·
<a href="README.fr.md">Français</a> ·
<a href="benchmark/">Benchmark</a> ·
<a href="RULES.md">All rules</a> ·
<a href="skills/seo-humanizer-en/SKILL.md">Claude skill</a>
</p>

---

Most "humanizers" are a list of words to avoid and a promise. This one is a tool you can check.

It reads French and English. The 67 French rules were written for French, from typography to `il est important de noter`, `joue un rôle clé` or `niché au cœur de`; 57 rules cover English. We did not find a serious French equivalent.

Its score is measured, not asserted. A small logistic model calibrated on public corpora reaches an AUC of 0.86 in both languages on human news against AI rewrites, and it was tuned not to cry wolf: it calls 1% of French and 4% of English human web pages AI-like. The corpora, the numbers and what we threw away are in [benchmark/](benchmark/).

It guards your SEO. Rewriting for tone is how a keyword, an anchor or a table disappears without anyone noticing, so `humscan compare` checks the keyword (H1, first 100 words, headings), headings, links and anchors, figures, tables, and how much of the text was actually rewritten.

It runs the same everywhere: a Python CLI, a JavaScript port that gives identical results (tested on every commit), a [browser demo](https://blackcat-seo.github.io/seo-humanizer/), a pre-commit hook, a GitHub Action, a Claude skill and a plain prompt for any model.

What it does not do is promise that a text will pass an AI detector. It tells you what reads as machine-written, where, and why, so an editor can fix it without breaking what the page ranks for.

## Quick start

```bash
pip install git+https://github.com/blackcat-seo/seo-humanizer
humscan article.md                      # score, issues with line numbers, signals
humscan article.md --json               # machine-readable
humscan compare before.md after.md --keyword "technical SEO audit" --min-rewrite 0.4
```

Markdown, HTML or plain text. Language is detected (`--lang fr|en` to force). No dependencies, Python 3.8+.

```
Humanity score: 0.0/100  (Verdict: AI-like)  lang=en  Words=218

Top issues:
  [2] en.vocab.ai-words  x5 (+8)  High-frequency AI vocabulary.
      l.7: …t about fixing errors, it's about building a seamless experience for your…
  [3] en.close.future  x1 (+4)  Generic upbeat closer.
      l.19: …professionals for support. The future looks bright for businesses that…
  [3] en.opener.important-note  x1 (+4)  'It is important to note' filler.
      l.3: …small business or a large enterprise, it's important to note that a sol…
  ...
```

## What it measures

Each rule has a severity (1, 2, 3, weighing 1, 2, 4 points) and an allowance per 1000 words: one "essential" is fine, six are a tell. They cover openers, meta-commentary, chatbot leftovers, inflated significance, vocabulary, brochure tone, negate-then-assert, trailing participles, vague authority, hedging, stock conclusions, stated lessons and formatting. Full list in [RULES.md](RULES.md).

The report also gives signals: sentence-length variation, lexical diversity (MATTR), sentences opening on a connector, lists of three, figures, named references, first person, paragraph-length variation.

Four of them feed the score with the rules: rule points per 1000 words, sentence-length variation, connector openings and lists of three. Below 30 the text reads AI-like, 30 to 49 is mixed, 50 and up human-like. At 30, the score catches about half of the AI news rewrites and flags 6% of human news, 1% (FR) and 4% (EN) of human web pages. Lexical diversity and named references would have pushed the AUC to 0.95 on news, but they flagged a quarter of human web pages, so they are shown and not scored.

Two profiles exist. `neutral` (default) is detection only. `web` adds a house-style rule set (no em or en dashes). We kept dashes out of detection on purpose: in French news, they are more frequent in human text than in AI text, and our corpora cannot confirm the English em-dash folklore for current models. See [benchmark/](benchmark/).

## The SEO guard

```bash
humscan compare before.md after.md -k "audit SEO technique" --min-rewrite 0.4
```

| Check | Fails when |
|---|---|
| Keyword | it leaves the H1 or the first 100 words (fail), appears much less often or in fewer headings (warn) |
| Headings | the number of H1 changes (fail), headings disappear (warn) |
| Links | a URL disappears (fail), a URL or anchor text changes (warn) |
| Figures | a number from the original is missing (warn) |
| Tables | a table or a row is lost (fail) |
| Length | the word count moves by more than 15% (warn) |
| Rewrite ratio | below `--min-rewrite` (fail). Share of the original's words that did not survive, by longest common subsequence |

## Rewriting: the method

The scanner finds; a person (or a model guided by the method) rewrites. Two passes, then the guard:

1. Words. Fix what the scanner flags, severity 3 first. Say what a thing does instead of how important it is. Delete filler instead of replacing it. Never swap a tic for its synonym.
2. Structure. Pick one or two: the main point repeated in every section, every section built on the same template, vague references, no reader in the text, monotone rhythm. Applying all of them everywhere creates a new template.
3. Guard. Run `compare`. No fail before delivery.

Never invent figures, names or anecdotes to sound human. The method is spelled out in the Claude skill ([English](skills/seo-humanizer-en/SKILL.md), [French](skills/seo-humanizer/SKILL.md)) and in a [prompt for any model](prompts/seo-humanizer.prompt.md).

## Use it in your stack

Claude Code plugin: `/plugin marketplace add blackcat-seo/claude-skills`, then `/plugin install seo-humanizer@blackcat-seo` ([marketplace](https://github.com/blackcat-seo/claude-skills)). It ships the English and French skills with the engine bundled.

Claude skill file: `python scripts/build_skill.py` builds `dist/seo-humanizer.skill` with the engine bundled; add it to Claude, or unzip it in `~/.claude/skills/`. The skill is written in French and works on English text too.

pre-commit:

```yaml
- repo: https://github.com/blackcat-seo/seo-humanizer
  rev: v0.1.0
  hooks:
    - id: humscan
```

GitHub Action:

```yaml
- uses: blackcat-seo/seo-humanizer@v0.1.0
  with:
    files: "content/**/*.md"
    min-score: "30"
```

JavaScript:

```js
const humscan = require("./js/humscan.js");
const report = humscan.scan(text, { profile: "neutral" });
```

## Limits

- The score is calibrated on news-like text from 2023-2024 models (Aya-23, Command R+, Llama 2 chat, Mistral chat). Newer models have newer habits; the rule catalogue follows them faster than public corpora do.
- Under 150 words, statistical signals are noise (`short_text` warning). Very short, informal text (forum answers) is where the score is weakest: see [benchmark/](benchmark/).
- A text can pass every check and still say nothing. That is an editing problem, not a detection one.

## Credits

Built on ideas from [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), [blader/humanizer](https://github.com/blader/humanizer), [humanizer-stack](https://github.com/JensHeitmann/humanizer-stack) and [StoryScope](https://arxiv.org/abs/2604.03136); measured on [mMGTD](https://huggingface.co/datasets/C4AI-Community/mMGTD-corpus), [HC3 French](https://huggingface.co/datasets/almanach/hc3_french_ood), [RAID](https://huggingface.co/datasets/liamdugan/raid) and [C4](https://huggingface.co/datasets/allenai/c4). Details in [ATTRIBUTION.md](ATTRIBUTION.md). Code under MIT, rules and docs under CC BY 4.0.

Made in Montréal by [BlackCat SEO](https://blackcatseo.ca/), the team behind [leak-atlas](https://github.com/blackcat-seo/leak-atlas) and [Prediict](https://prediict.ai/).
