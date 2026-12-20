---
name: seo-humanizer
description: Retire les marques d'écriture IA d'un texte FR ou EN sans casser son SEO (mot-clé, Hn, liens, chiffres), avec un scanner mesuré avant/après. Pour humaniser, dé-IA-iser, recycler ou relire un article.
---

# seo-humanizer

Humanise un texte français ou anglais en trois passes (surface, structure, garde SEO), avec un scanner déterministe qui mesure avant et après. Le texte final doit sonner écrit par une personne et garder intact tout ce qui fait son référencement.

À utiliser dès que l'utilisateur demande d'humaniser, de « dé-IA-iser », de retirer les tics d'IA, de recycler un contenu, de relire un article avant publication, ou de vérifier si un texte « sonne IA ». Complète `redac-humaine` : celui-ci rédige, celui-là audite et réécrit un texte existant.

## Le scanner

```bash
python3 scripts/scan.py article.md                        # score + problèmes + signaux
python3 scripts/scan.py article.md --profile web          # + style maison BlackCat (aucun tiret long ni demi-cadratin)
python3 scripts/scan.py article.md --json                 # sortie machine
python3 scripts/scan.py compare avant.md apres.md -k "mot-clé focus" --min-rewrite 0.4
```

- Lit Markdown, HTML ou texte brut. Langue détectée automatiquement (`--lang fr|en` pour forcer).
- **Score d'humanité /100** : sous 30 = marqué IA, 30 à 49 = mitigé, 50 et plus = humain.
- **Problèmes** : chaque règle a une tolérance par 1000 mots (un « essentiel » isolé n'est pas un problème, six le sont). Sévérité 1, 2 ou 3 ; la ligne et un extrait sont donnés.
- **Signaux** : variation des longueurs de phrase, diversité lexicale (MATTR), phrases ouvertes par un connecteur, énumérations par trois, chiffres, références nommées, première personne. Trois d'entre eux entrent dans le score avec les règles (variation des longueurs de phrase, ouvertures par connecteur, énumérations par trois) ; les autres sont informatifs.
- **compare** (garde SEO) : mot-clé dans le H1, dans les 100 premiers mots, dans les Hn, nombre d'occurrences ; H1 et Hn ; liens et ancres ; chiffres ; tableaux ; écart de longueur ; taux de réécriture (part des mots de l'original réellement changés). Statut `pass`, `warn` ou `fail`.
- Catalogue complet des règles : [references/regles.md](references/regles.md).

Profil : `--profile web` pour tout livrable BlackCat (la règle maison interdit les tirets longs). Le profil par défaut (`neutral`) ne compte pas les tirets, car en français ils sont plus fréquents chez les humains que chez l'IA (mesuré, voir Limites).

## Méthode

### 0. Cadrer
Avant de toucher au texte, établir : langue, mot-clé focus, type de texte (article de blogue, page service, fiche, courriel...), public, et ce qui est verrouillé (H1, ancres de liens, chiffres, citations, noms de produits). Si l'utilisateur ne donne pas le mot-clé, le déduire du H1 et le dire.

Copier l'original tel quel (`avant.md`) : il sert à la garde SEO.

### 1. Diagnostic
Lancer le scanner sur l'original. Noter le score, les règles en dépassement et les signaux faibles. Lire aussi le texte en entier : environ la moitié des tics ne se repère pas par motif (rythme uniforme, paragraphes calibrés pareil, propos poli mais vide).

### 2. Passe surface (mots et tournures)
Corriger chaque règle en dépassement, en commençant par la sévérité 3. Principes :
- **Dire ce que la chose fait**, pas son importance. « Joue un rôle clé dans le référencement » devient ce qu'elle change, concrètement.
- **Supprimer les formules de remplissage** sans les remplacer : « Il est important de noter que le délai est de 30 jours » devient « Le délai est de 30 jours ».
- **Antithèses réflexes** (« Ce n'est pas X, c'est Y ») : dire Y directement.
- **Participes de fin de phrase** (« , soulignant... », « , témoignant de... ») : couper, ou attribuer le lien à quelqu'un.
- **Autorité vague** (« selon les experts », « des études montrent ») : nommer la source et la date, ou retirer l'affirmation.
- **Intensifs** (crucial, essentiel, incontournable) : en garder un, remplacer les autres par la raison concrète.
- **Fins génériques** (« l'avenir s'annonce prometteur », « en conclusion ») : finir sur le dernier point utile.
- **Mise en forme** : pas de puces qui commencent toutes par un intitulé en gras, pas de titres gabarits (« Les avantages de... », « Pourquoi X est important »), varier les types de H2.

Ne pas remplacer un tic par son synonyme : « crucial » remplacé par « capital » reste le même tic.

### 3. Passe structure (la forme du texte)
La forme trahit plus durablement que les mots. Faire un plan rapide du texte (une ligne par paragraphe), puis vérifier, un point à la fois :
1. **Leçon répétée** : l'idée principale est-elle redite à la fin de chaque section et en conclusion ? La dire une fois, là où elle porte, et laisser au moins un exemple sans commentaire.
2. **Texte trop rangé** : chaque section a-t-elle le même gabarit (affirmation, trois arguments, mini-conclusion) ? Casser au moins une section : commencer par le cas, ou s'arrêter avant la morale.
3. **Références vagues** : remplacer « un outil populaire » par son nom, « récemment » par une date, « des clients » par un cas chiffré. Uniquement avec des faits vérifiés.
4. **Lecteur absent** : le texte parle-t-il à quelqu'un ? Une phrase qui reconnaît le lecteur ou sa situation suffit (« si vous n'ouvrez qu'un rapport cette semaine... »).
5. **Rythme** : alterner phrases courtes et longues ; éviter que trois phrases de suite commencent par un connecteur (de plus, par ailleurs, ainsi).
6. **Même squelette que les textes précédents** : si le client reçoit une série, varier l'ouverture et la fin d'un texte à l'autre.

Choisir une ou deux interventions par texte, pas tout le menu : appliquer partout la même recette crée un nouveau gabarit, tout aussi repérable.

**Ne jamais inventer** pour humaniser : aucun chiffre, nom, date, citation ou anecdote qui ne vienne pas de l'original, de l'utilisateur ou d'une source vérifiée et liée. Une opinion assumée ne doit pas être attribuée au client sans son accord.

### 4. Garde SEO
```bash
python3 scripts/scan.py compare avant.md apres.md -k "mot-clé" --min-rewrite 0.4
```
- `fail` = à corriger avant livraison (mot-clé sorti du H1 ou de l'introduction, lien perdu, tableau perdu, nombre de H1 changé).
- `warn` = à justifier (ancre modifiée, chiffre disparu, moins de Hn avec le mot-clé, longueur changée de plus de 15 %).
- `--min-rewrite 0.4` pour un recyclage de contenu : au moins 40 % du texte réellement réécrit.
- Les ancres et les URL ne changent pas sans demande explicite.

### 5. Contrôle final
Relancer le scanner sur la version finale. Objectif : score de 50 ou plus, aucune règle en dépassement, et garde SEO sans `fail`. Si le score reste mitigé alors que plus aucune règle ne dépasse, regarder la variation des longueurs de phrase et les ouvertures par connecteur, sans forcer le texte.

### 6. Livrer
Le texte final, puis un court rapport : score avant et après, règles corrigées, résultat de la garde SEO (statut, taux de réécriture), et tout point laissé volontairement (par exemple une tournure conservée par choix éditorial). Pour un livrable client, suivre les règles de forme habituelles (tirets courts, liens cliquables, pas de question ouverte au client).

## Limites (à connaître avant de s'appuyer sur le score)

- **Ce que vaut le score** : AUC 0,86 en français comme en anglais pour distinguer des articles de presse humains de réécritures IA (corpus publics : [mMGTD](https://huggingface.co/datasets/C4AI-Community/mMGTD-corpus) en français, [RAID](https://huggingface.co/datasets/liamdugan/raid) en anglais) ; 0,73 et 0,82 sur des questions-réponses jamais vues ([HC3 French](https://huggingface.co/datasets/almanach/hc3_french_ood)). Détail : [benchmark](https://github.com/blackcat-seo/seo-humanizer/tree/main/benchmark).
- **Réglé pour ne pas crier au loup** : sous 30, il classe à tort 1 % des pages web humaines en français et 4 % en anglais ([C4](https://huggingface.co/datasets/allenai/c4), pages d'avant 2020). En contrepartie, il ne marque « IA » qu'environ la moitié des réécritures IA : un score mitigé mérite une lecture, et les problèmes ligne par ligne disent pourquoi.
- **Modèles anciens** : les corpus publics datent de modèles 2023-2024. Les tics récents (`plongeons dans`, antithèses en série) sont dans le catalogue mais peu présents dans ces corpus.
- **Textes courts** : sous 150 mots (avertissement `short_text`), les signaux statistiques ne sont pas fiables ; sous 5 phrases, la variation des longueurs n'est pas comptée.
- **Tirets** : dans la presse française, ils sont plus fréquents chez les humains que chez l'IA. Ils ne comptent donc pas en détection, seulement dans le profil `web` (style maison BlackCat).
- Le scanner ne garantit pas qu'un texte passera un détecteur et ne juge pas la valeur du contenu. Un texte qui passe tous les contrôles mais ne dit rien de concret n'est pas humanisé, il est poncé.

## Fichiers

- `scripts/scan.py` : point d'entrée (Python 3.8+, aucune dépendance).
- `scripts/humscan/` : moteur, règles (`rules/fr.json`, `rules/en.json`) et modèle du score (`rules/model.json`).
- `references/regles.md` : toutes les règles, avec catégorie, sévérité, tolérance et correction.
