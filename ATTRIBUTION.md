# Attribution

seo-humanizer is written from scratch: the rule catalogs, the engines, the score model and the skill are original work by BlackCat SEO. It builds on ideas that other people published first, and it was measured on corpora that other people built. Credit where it is due:

## Ideas

- **[Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)**, maintained by WikiProject AI Cleanup. The reference catalogue of AI-writing patterns in English. We read it, we did not copy it: the French catalogue has no equivalent there, and every English rule here is reworded and re-scoped (allowances per 1000 words, severities, fixes).
- **[blader/humanizer](https://github.com/blader/humanizer)** and **[JensHeitmann/humanizer-stack](https://github.com/JensHeitmann/humanizer-stack)**: Claude skills that turned that catalogue into a rewriting workflow, and added a structural pass. seo-humanizer started as an answer to what they leave out: French, SEO, and measurement.
- **StoryScope** (Russell et al., 2026, [arXiv:2604.03136](https://arxiv.org/abs/2604.03136)): the finding that structure betrays AI text more reliably than vocabulary. Our structure pass is a non-fiction, web-content adaptation of that idea, written in our own words.

## Calibration corpora

Used to fit and measure the score. Only aggregate statistics are published here, never the texts.

- **mMGTD corpus**, French split (Aya-23 and Command R+ rewrites of French news, with the unchanged human originals). [C4AI-Community/mMGTD-corpus](https://huggingface.co/datasets/C4AI-Community/mMGTD-corpus), described in Kadiyala et al., *Robust and Fine-Grained Detection of AI Generated Texts* ([arXiv:2504.11952](https://arxiv.org/abs/2504.11952)). Read from the mirror [kanwal-mehreen18/Multilingual_Machine_Generated_Text_Detection](https://huggingface.co/datasets/kanwal-mehreen18/Multilingual_Machine_Generated_Text_Detection).
- **HC3 French** (Antoun et al., 2023): native French ChatGPT and BingGPT answers, native French FAQ answers, and the English HC3 test split. [almanach/hc3_french_ood](https://huggingface.co/datasets/almanach/hc3_french_ood), CC BY-SA 4.0.
- **RAID** (Dugan et al., ACL 2024): news domain, no adversarial attack, human vs llama-chat and mistral-chat. [liamdugan/raid](https://huggingface.co/datasets/liamdugan/raid).

- **C4** (Raffel et al., 2020) and its multilingual version mC4 (Xue et al., 2021): web pages crawled before 2020, used as human web text to count false alarms. [allenai/c4](https://huggingface.co/datasets/allenai/c4), ODC-BY.

If you use the benchmark numbers, please cite these datasets as well as this repository.
