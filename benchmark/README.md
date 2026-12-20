# Benchmark

What the score is worth, measured on public corpora, with the numbers that flatter it and the ones that don't. Everything here is reproducible: [load_corpora.js](load_corpora.js) downloads the corpora in a browser tab opened on huggingface.co, [calibrate.js](calibrate.js) fits and measures. Raw results: [results.json](results.json).

## Corpora

| Set | Human | AI | Source |
|---|---|---|---|
| FR news | 718 French news articles | 1340 rewrites of French news by Aya-23 and Command R+ (2024) | [mMGTD](https://huggingface.co/datasets/C4AI-Community/mMGTD-corpus), "Unchanged" vs "Rewritten" |
| FR Q&A | 824 native French FAQ answers | 208 native French ChatGPT and BingGPT answers (2023) | [HC3 French](https://huggingface.co/datasets/almanach/hc3_french_ood) |
| FR web | 800 French web pages crawled before 2020 | - | [C4 multilingual](https://huggingface.co/datasets/allenai/c4), first shard |
| EN news | 1500 news articles | 898 articles by Llama 2 chat and Mistral chat (2023) | [RAID](https://huggingface.co/datasets/liamdugan/raid), news, no attack |
| EN Q&A | 165 human answers | 324 ChatGPT answers (2023) | HC3 English test split |
| EN web | 800 English web pages crawled before 2020 | - | [C4 en](https://huggingface.co/datasets/allenai/c4), first shard |

Texts under 80 words are skipped (150 for web pages, which also need 15+ words per paragraph on average, to keep article-like pages and drop menus and listings). The model is fitted on the news sets only; Q&A and web pages are held out.

## Results

| | FR | EN |
|---|---|---|
| AUC, news (5-fold cross-validation) | 0.86 | 0.86 |
| AUC, Q&A (never seen in training) | 0.73 | 0.82 |
| AI news scored AI-like (below 30) | 49% | 54% |
| AI news scored below 50 | 75% | 77% |
| Human news scored AI-like | 6.1% | 5.7% |
| Human web pages scored AI-like | 0.9% | 4.1% |
| Human web pages scored human-like (50+) | 97% | 88% |
| Human Q&A scored AI-like | 6.7% | 1.8% |

Read it this way: the score is built not to cry wolf. On human web pages, the kind of text an SEO actually edits, it almost never says "AI-like". The price is that it lets through about half of the AI rewrites at that threshold. A score of 30 to 49 ("mixed") is where most of the rest sits, and the line-by-line findings tell you why.

## What we tried and dropped

The first model used all nine signals. On news it reached AUC 0.95 in both languages, and it would have made a nicer headline. Then we ran it on human web pages from C4, and 19 to 32% of them scored AI-like. Lexical diversity (MATTR) and the density of named references separate AI rewrites from news very well, but repetitive, human-written marketing copy has the same profile. A tool for editing web content cannot ship that, so those signals are reported in the output and carry no weight in the score.

| Signal | AUC alone on news, FR / EN | In the score? |
|---|---|---|
| Rule points per 1000 words | 0.73 / 0.64 | yes |
| Sentence-length variation | 0.81 / 0.80 (inverted) | yes, from 5 sentences up |
| Sentences opening on a connector | 0.67 / 0.69 | yes |
| Lists of three | 0.53 / 0.56 | yes |
| Lexical diversity (MATTR) | 0.89 / 0.85 (inverted) | no, flags human web copy |
| Named references | 0.75 / 0.79 (inverted) | no, genre-dependent |
| Figures | 0.68 / 0.74 (inverted) | no, genre-dependent |
| Mean sentence length | 0.47 / 0.56 | no signal |
| First person | 0.49 / 0.44 | no signal |

Rules were cut or softened the same way, on evidence:

Exclamation marks went first. They were above their allowance on 25% of human French web pages and 21% of English ones, against 2.5% and 0.9% of AI news. Straight quotes in French followed (13% of human web pages, 6% of AI news), then ellipses and curly quotes, both more frequent in human text, and the English "studies show", which human journalists use more than the models did.

Dashes got a separate fate. In French news, em and en dashes are more frequent in human text than in AI text, so they stay out of detection and live in the optional `web` profile, as a house style. Our corpora predate the models that made the English em dash famous; we cannot confirm or deny it, so we do not count it.

## The rules that carry the signal

Share of texts where the rule is above its allowance: AI news / human news / human web pages. Full table in [results.json](results.json).

| Rule | AI news | Human news | Human web |
|---|---|---|---|
| `fr.syntax.participe-final` (", soulignant...") | 19.3% | 0.3% | 0.9% |
| `fr.vocab.souligne` ("souligne l'importance") | 19.0% | 0% | 0% |
| `fr.vocab.intensifs` (crucial, essentiel...) | 6.2% | 0.1% | 1.1% |
| `fr.opener.il-convient` ("il est important de noter") | 3.9% | 0% | 0.5% |
| `fr.chat.bien-sur` | 3.1% | 0.6% | 0.4% |
| `fr.vocab.naviguer` | 2.7% | 0% | 0.1% |
| `en.vocab.intensifiers` | 10.4% | 1.1% | 1.6% |
| `en.vocab.revolution` | 4.7% | 0.3% | 1.4% |
| `en.promo.nestled` | 4.5% | 0.7% | 3.0% |
| `en.vocab.underscores` | 3.6% | 0.1% | 0.3% |
| `en.vocab.key-role` | 2.8% | 0.1% | 0.8% |
| `en.vocab.testament` | 2.8% | 0% | 0% |

Most rules fire on well under 1% of any set: these corpora come from 2023-2024 models, and many of the tics the catalogue targets (`delve`, `ce n'est pas X, c'est Y`) belong to later models. A rule that never fires on human text costs nothing to keep; the table is there so you can see which ones are proven and which ones are watch-list.

## Limits

The AI side is old: Aya-23, Command R+, Llama 2 chat, Mistral chat, ChatGPT 2023. Public corpora lag behind the models people actually use.

News is not web copy. We fitted on news because that is where paired human and AI text exists, and used web pages to count false alarms only; with no AI-written web pages to compare, detection on web copy is not measured.

Under 150 words the statistics are noise, and under 5 sentences sentence variation is ignored. English Q&A comes from Reddit and other forums, short and informal: the hardest set, and the one where the score is least reliable.

If you have a corpus of human and AI-written web pages, in French especially, we would like to run this on it.
