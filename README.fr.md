<p align="center">
<pre>
  /\_/\     seo-humanizer
 ( o.o )    Les marques d'écriture IA, en français et en anglais. Mesurées. Sans casser le SEO.
  &gt; ^ &lt;     Un scanner, un score, une garde, et une méthode de réécriture.
</pre>
</p>

<p align="center">
<a href="https://blackcat-seo.github.io/seo-humanizer/"><b>Essayer dans le navigateur</b></a> ·
<a href="https://huggingface.co/spaces/BlackcatSEO/seo-humanizer">Hugging Face</a> ·
<a href="README.md">English</a> ·
<a href="benchmark/">Mesures</a> ·
<a href="RULES.md">Toutes les règles</a> ·
<a href="skills/seo-humanizer/SKILL.md">Skill Claude</a>
</p>

---

La plupart des « humaniseurs » se résument à une liste de mots à éviter et à une promesse. Celui-ci se vérifie.

Il lit le français pour de vrai. Ses 67 règles françaises ont été écrites pour le français, de la typographie aux tournures qu'on retrouve partout depuis 2023 : `il est important de noter`, `joue un rôle clé`, `niché au cœur de`, la virgule suivie de `soulignant` ou `témoignant de`. 57 règles couvrent l'anglais. Nous n'avons pas trouvé d'équivalent sérieux en français.

Son score est mesuré. Un petit modèle logistique, calibré sur des corpus publics, atteint une AUC de 0,86 en français comme en anglais pour distinguer des articles de presse humains de réécritures IA. Il a été réglé pour ne pas crier au loup : sur des pages web humaines, il n'en classe que 1 % (français) et 4 % (anglais) comme « marqué IA ». Corpus, chiffres et ce que nous avons écarté : [benchmark/](benchmark/).

Il protège le SEO. C'est en réécrivant pour le ton qu'on perd un mot-clé, une ancre ou un tableau sans s'en rendre compte. `humscan compare` vérifie le mot-clé (H1, 100 premiers mots, Hn), les titres, les liens et leurs ancres, les chiffres, les tableaux, et la part du texte réellement réécrite.

Il tourne partout avec les mêmes résultats : ligne de commande Python, port JavaScript identique (testé à chaque commit), [démo dans le navigateur](https://blackcat-seo.github.io/seo-humanizer/), hook pre-commit, GitHub Action, skill Claude et prompt pour n'importe quel modèle.

Il ne promet pas qu'un texte passera un détecteur d'IA. Il montre ce qui sonne écrit par une machine, où et pourquoi, pour qu'un rédacteur le corrige sans casser ce qui fait ranker la page.

## Démarrage

```bash
pip install git+https://github.com/blackcat-seo/seo-humanizer
humscan article.md                      # score, problèmes avec numéro de ligne, signaux
humscan article.md --json               # sortie machine
humscan compare avant.md apres.md --keyword "audit SEO technique" --min-rewrite 0.4
```

Markdown, HTML ou texte brut. Langue détectée automatiquement (`--lang fr|en` pour forcer). Aucune dépendance, Python 3.8+.

```
Score d'humanité: 0.0/100  (Verdict: marqué IA)  lang=fr  Mots=259

Problèmes principaux:
  [1] fr.vocab.intensifs  x6 (+5)  Abus d'intensifs (crucial, essentiel, incontournable...).
      l.3: …encement naturel joue un rôle crucial dans le succès de toute entre…
      correction: Gardez-en un, remplacez les autres par la raison concrète.
  [3] fr.opener.il-convient  x1 (+4)  Remplissage « Il est important de noter / Il convient de souligner ».
      l.3: …PME ou une grande entreprise, il est essentiel de comprendre les fondamentaux…
      correction: Supprimez la formule et gardez l'information.
  ...
```

## Ce qui est mesuré

Chaque règle a une sévérité (1, 2 ou 3, qui pèsent 1, 2 ou 4 points) et une tolérance par 1000 mots : un « essentiel » isolé ne pose aucun problème, six en posent un. Elles couvrent les ouvertures toutes faites, le texte qui se commente, les restes de chatbot, l'emphase sur l'importance, le vocabulaire, le ton de brochure, l'antithèse réflexe, les participes de fin de phrase, l'autorité vague, les atténuations, les conclusions génériques, les leçons énoncées et la mise en forme. Liste complète : [RULES.md](RULES.md).

Le rapport donne aussi des signaux : variation des longueurs de phrase, diversité lexicale (MATTR), phrases ouvertes par un connecteur, énumérations par trois, chiffres, références nommées, première personne, variation des longueurs de paragraphe.

Quatre d'entre eux entrent dans le score avec les règles : points de règles par 1000 mots, variation des longueurs de phrase, ouvertures par connecteur et énumérations par trois. Sous 30, le texte est marqué IA ; de 30 à 49, mitigé ; à partir de 50, humain. Au seuil de 30, le score attrape environ la moitié des réécritures IA d'articles de presse et classe à tort 6 % des articles humains, 1 % des pages web humaines en français et 4 % en anglais. La diversité lexicale et les références nommées auraient porté l'AUC à 0,95 sur la presse, mais elles faisaient passer pour IA un quart des pages web humaines : elles sont affichées, pas comptées.

Deux profils. `neutral` (par défaut) ne fait que détecter. `web` ajoute un style maison sans tiret long ni demi-cadratin. Les tirets restent hors de la détection volontairement : dans la presse française, ils sont plus fréquents chez les humains que chez l'IA.

## La garde SEO

```bash
humscan compare avant.md apres.md -k "audit SEO technique" --min-rewrite 0.4
```

| Contrôle | Échoue quand |
|---|---|
| Mot-clé | il sort du H1 ou des 100 premiers mots (échec), devient nettement plus rare ou apparaît dans moins de Hn (alerte) |
| Titres | le nombre de H1 change (échec), des Hn disparaissent (alerte) |
| Liens | une URL disparaît (échec), une URL ou une ancre change (alerte) |
| Chiffres | un nombre de l'original manque (alerte) |
| Tableaux | un tableau ou une ligne est perdu (échec) |
| Longueur | le nombre de mots varie de plus de 15 % (alerte) |
| Taux de réécriture | inférieur à `--min-rewrite` (échec). Part des mots de l'original qui n'ont pas survécu, calculée par plus longue sous-séquence commune |

`--min-rewrite 0.4` correspond à la règle courante du recyclage de contenu : au moins 40 % du texte réellement réécrit.

## La méthode de réécriture

Le scanner repère, une personne (ou un modèle guidé par la méthode) réécrit. Deux passes, puis la garde :

1. Les mots. Corriger ce que le scanner signale, sévérité 3 d'abord. Dire ce que fait la chose plutôt que son importance. Supprimer le remplissage au lieu de le remplacer. Ne jamais remplacer un tic par son synonyme.
2. La structure. En choisir une ou deux : l'idée principale répétée à chaque section, toutes les sections bâties sur le même gabarit, des références vagues, un texte qui ne parle à personne, un rythme monotone. Tout appliquer partout crée un nouveau gabarit.
3. La garde. Lancer `compare`. Aucun échec avant livraison.

Ne jamais inventer de chiffres, de noms ou d'anecdotes pour paraître humain. La méthode complète est dans le skill Claude ([français](skills/seo-humanizer/SKILL.md), [anglais](skills/seo-humanizer-en/SKILL.md)) et dans un [prompt pour tout modèle](prompts/seo-humanizer.prompt.md).

## Dans vos outils

Plugin Claude Code : `/plugin marketplace add blackcat-seo/claude-skills`, puis `/plugin install seo-humanizer@blackcat-seo` ([marketplace](https://github.com/blackcat-seo/claude-skills)). Il contient les skills français et anglais, moteur inclus.

Fichier de skill Claude : `python scripts/build_skill.py` produit `dist/seo-humanizer.skill`, moteur inclus, à ajouter dans Claude ou à décompresser dans `~/.claude/skills/`.

pre-commit :

```yaml
- repo: https://github.com/blackcat-seo/seo-humanizer
  rev: v0.1.0
  hooks:
    - id: humscan
```

GitHub Action :

```yaml
- uses: blackcat-seo/seo-humanizer@v0.1.0
  with:
    files: "content/**/*.md"
    min-score: "30"
```

## Limites

Le score est calibré sur de la presse produite par des modèles de 2023-2024 (Aya-23, Command R+, Llama 2 chat, Mistral chat). Les modèles récents ont de nouvelles habitudes ; le catalogue de règles les suit plus vite que les corpus publics.

Sous 150 mots, les signaux statistiques ne veulent rien dire (avertissement `short_text`). Les textes très courts et familiers, comme les réponses de forum, sont le point faible du score : voir [benchmark/](benchmark/).

Un texte peut passer tous les contrôles et ne rien dire. C'est un problème de rédaction, pas de détection.

## Crédits

Inspiré par [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), [blader/humanizer](https://github.com/blader/humanizer), [humanizer-stack](https://github.com/JensHeitmann/humanizer-stack) et [StoryScope](https://arxiv.org/abs/2604.03136) ; mesuré sur [mMGTD](https://huggingface.co/datasets/C4AI-Community/mMGTD-corpus), [HC3 French](https://huggingface.co/datasets/almanach/hc3_french_ood), [RAID](https://huggingface.co/datasets/liamdugan/raid) et [C4](https://huggingface.co/datasets/allenai/c4). Détails dans [ATTRIBUTION.md](ATTRIBUTION.md). Code sous licence MIT, règles et documentation sous CC BY 4.0.

Fait à Montréal par [BlackCat SEO](https://blackcatseo.ca/), l'équipe derrière [leak-atlas](https://github.com/blackcat-seo/leak-atlas) et [Prediict](https://prediict.ai/).
