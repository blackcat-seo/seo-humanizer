# Rules / Règles

Generated from `humscan/rules/*.json` by `scripts/build_site.py`. Do not edit by hand.
Généré depuis `humscan/rules/*.json` par `scripts/build_site.py`. Ne pas modifier à la main.

Severity 1, 2, 3 weighs 1, 2, 4 points. Allowance = occurrences per 1000 words before any penalty. Rules marked *web* only apply with `--profile web` (house style, not detection).

Sévérité 1, 2, 3 = 1, 2, 4 points. Tolérance = occurrences admises par tranche de 1000 mots avant pénalité. Les règles *web* ne s'appliquent qu'avec `--profile web` (style maison, pas détection).

## Français (67)

| Rule | Category | Sev. | Allow. | EN | FR |
|---|---|---|---|---|---|
| `fr.opener.imaginez` | opener | 2 | 0 | Opens on 'Imagine...': a stock hook. | Ouverture en « Imaginez... » : accroche toute faite. |
| `fr.opener.deja-demande` | opener | 2 | 0 | Rhetorical 'Have you ever wondered' hook. | Question rhétorique « Vous êtes-vous déjà demandé ». |
| `fr.opener.saviez-vous` | opener | 2 | 0 | 'Did you know' hook. | Accroche « Saviez-vous que ». |
| `fr.opener.monde-ou` | opener | 3 | 0 | 'In a world where...' framing. | Cadrage « Dans un monde où... ». |
| `fr.opener.ere` | opener | 2 | 0 | 'In the age of...' framing. | Cadrage « À l'ère du... / À l'heure où... ». |
| `fr.opener.de-nos-jours` | opener | 1 | 1 | Vague 'nowadays'. | « De nos jours » : repère temporel vague. |
| `fr.opener.plus-que-jamais` | opener | 2 | 0 | 'More than ever' inflation. | Emphase « plus que jamais ». |
| `fr.opener.force-constater` | opener | 2 | 0 | 'One must acknowledge' filler. | Formule « Force est de constater ». |
| `fr.opener.il-convient` | opener | 3 | 0 | 'It is important to note' filler. | Remplissage « Il est important de noter / Il convient de souligner ». |
| `fr.opener.va-sans-dire` | opener | 2 | 0 | 'It goes without saying'. | « Il va sans dire » : si ça va sans dire, ne le dites pas. |
| `fr.opener.sans-plus-tarder` | opener | 2 | 0 | 'Without further ado'. | « Sans plus tarder » : transition vide. |
| `fr.opener.plongeons` | opener | 3 | 0 | 'Let's dive into' (the French 'delve'). | « Plongeons dans... » : l'équivalent français de « delve ». |
| `fr.opener.explorons` | opener | 1 | 1 | 'Let's explore' opener. | Ouverture « Explorons / Découvrons ensemble ». |
| `fr.opener.que-vous-soyez` | opener | 2 | 0 | 'Whether you are X or Y' audience sweep. | Balayage d'audience « Que vous soyez X ou Y ». |
| `fr.meta.cet-article` | meta | 2 | 1 | Text describes itself ('In this article'). | Le texte se commente (« Dans cet article »). |
| `fr.meta.nous-allons` | meta | 2 | 0 | Announces what the text will do. | Annonce de plan (« nous allons voir »). |
| `fr.meta.comme-vu` | meta | 2 | 0 | Back-reference to earlier text. | Renvoi interne (« comme nous l'avons vu »). |
| `fr.meta.guide-complet` | meta | 2 | 0 | 'Ultimate guide' self-labelling. | Auto-qualification « guide complet / ultime ». |
| `fr.chat.bien-sur` | chat | 3 | 0 | Chatbot reply opener left in the text. | Ouverture de réponse de chatbot restée dans le texte. |
| `fr.chat.espere-aide` | chat | 3 | 0 | 'I hope this helps'. | « J'espère que cela vous aide ». |
| `fr.chat.hesitez` | chat | 1 | 1 | 'Don't hesitate to' call to action. | « N'hésitez pas à » : appel à l'action réflexe. |
| `fr.chat.voici` | chat | 3 | 0 | Generation preamble ('Here is an article'). | Préambule de génération (« Voici un article »). |
| `fr.chat.en-tant-que-ia` | chat | 3 | 0 | Model disclaimer left in the text. | Avertissement de modèle resté dans le texte. |
| `fr.vocab.intensifs` | vocabulary | 1 | 3 | Intensifier overuse (crucial, essential...). | Abus d'intensifs (crucial, essentiel, incontournable...). |
| `fr.vocab.role-cle` | significance | 3 | 0 | 'Plays a key role' inflation. | Emphase « joue un rôle clé ». |
| `fr.vocab.temoigne` | significance | 2 | 0 | 'Is a testament to'. | « Témoigne de » : emphase sur la portée. |
| `fr.vocab.souligne` | significance | 2 | 0 | 'Underscores the importance' inflation. | « Souligne l'importance de... ». |
| `fr.vocab.tournant` | significance | 2 | 0 | 'Marks a turning point'. | « Marque un tournant ». |
| `fr.vocab.constante-evolution` | significance | 3 | 0 | 'Ever-evolving' cliché. | Cliché « en constante évolution ». |
| `fr.vocab.paysage` | vocabulary | 2 | 0 | Abstract 'landscape'. | « Paysage » abstrait (le paysage numérique...). |
| `fr.vocab.naviguer` | vocabulary | 2 | 0 | Figurative 'navigate'. | « Naviguer dans » au sens figuré. |
| `fr.vocab.meandres` | vocabulary | 2 | 0 | 'The intricacies of' cliché. | Cliché « les méandres / arcanes / subtilités de ». |
| `fr.vocab.potentiel` | vocabulary | 2 | 0 | 'Unlock the full potential'. | « Libérer tout le potentiel ». |
| `fr.vocab.revolution` | vocabulary | 2 | 0 | Revolution/game-changer hype. | Battage « révolutionner / changer la donne ». |
| `fr.vocab.eventail` | vocabulary | 2 | 0 | 'A wide range of' filler. | Remplissage « un large éventail de / une myriade de ». |
| `fr.vocab.tapisserie` | vocabulary | 3 | 0 | Tapestry-style metaphor. | Métaphore « tapisserie / mosaïque / symphonie de ». |
| `fr.vocab.pierre-angulaire` | vocabulary | 2 | 0 | 'Cornerstone' cliché. | Cliché « pierre angulaire / clé de voûte ». |
| `fr.vocab.ouvre-voie` | vocabulary | 2 | 0 | 'Paves the way for'. | « Ouvre la voie à ». |
| `fr.vocab.equilibre` | vocabulary | 2 | 0 | 'A delicate balance'. | « Un subtil équilibre ». |
| `fr.vocab.holistique` | vocabulary | 2 | 0 | Consulting jargon (holistic, synergy, lever). | Jargon de consultant (holistique, synergie, levier de croissance). |
| `fr.vocab.atout` | promo | 2 | 0 | 'A real asset' puffery. | Emphase « un véritable atout / allié ». |
| `fr.vocab.propulser` | promo | 2 | 0 | 'Boost your X' hype verb. | Verbe de battage « propulser / booster votre... ». |
| `fr.vocab.avant-garde` | promo | 1 | 1 | 'Cutting-edge' puffery. | « À la pointe / d'avant-garde ». |
| `fr.promo.niche` | promo | 3 | 0 | 'Nestled in the heart of' travel-brochure tone. | Ton de brochure « niché au cœur de ». |
| `fr.promo.souffle` | promo | 3 | 0 | Breathtaking/jewel puffery. | Superlatifs « à couper le souffle / véritable joyau ». |
| `fr.promo.riche` | promo | 2 | 0 | 'Rich heritage' puffery. | « Riche patrimoine / histoire ». |
| `fr.promo.experience` | promo | 1 | 0 | 'Seamless experience' copy. | « Une expérience fluide / optimale ». |
| `fr.syntax.pas-x-mais-y` | parallelism | 2 | 1 | Negate-then-assert ('It's not X, it's Y'). | Antithèse réflexe « Ce n'est pas X, c'est Y ». |
| `fr.syntax.non-seulement` | parallelism | 2 | 1 | 'Not only... but also'. | « Non seulement... mais aussi ». |
| `fr.syntax.plus-quun` | parallelism | 2 | 0 | 'More than a X, it's a Y'. | « Plus qu'un X, c'est un Y ». |
| `fr.syntax.participe-final` | participle | 2 | 0 | Trailing participle that adds fake depth (', highlighting...'). | Participe présent de fin de phrase qui ajoute une fausse profondeur (« , soulignant... »). |
| `fr.syntax.se-positionne` | copula | 2 | 1 | Copula avoidance ('positions itself as'). | Évitement de « est » (« se positionne comme »). |
| `fr.syntax.constitue` | copula | 1 | 0 | 'Constitutes a true...'. | « Constitue un véritable... ». |
| `fr.syntax.triplet-gerondif` | parallelism | 1 | 0 | Three stacked gerunds. | Trois gérondifs empilés (en X-ant, en Y-ant et en Z-ant). |
| `fr.vague.experts` | vague | 2 | 0 | Vague authority ('experts say'). | Autorité vague (« selon les experts »). |
| `fr.vague.etudes` | vague | 2 | 0 | Unsourced 'studies show'. | « Des études montrent » sans source. |
| `fr.hedge.attenuation` | hedge | 1 | 2 | Hedging pile-up. | Accumulation d'atténuations. |
| `fr.close.conclusion` | conclusion | 2 | 1 | Signposted conclusion. | Conclusion signalée (« En conclusion / En résumé »). |
| `fr.close.avenir` | conclusion | 3 | 0 | Generic upbeat closer. | Fin générique optimiste (« l'avenir s'annonce prometteur »). |
| `fr.close.retenir` | lesson | 2 | 0 | Stated lesson / takeaway. | Leçon énoncée (« Ce qu'il faut retenir »). |
| `fr.close.a-vous` | conclusion | 1 | 0 | 'Over to you' closer. | Fin « À vous de jouer / toutes les cartes en main ». |
| `fr.typo.tiret-cadratin` *web* | typography | 2 | 0 | Em dash. House-style rule (web profile): in French news, dashes are more frequent in human text than in AI text. | Tiret cadratin (—). Règle de style maison (profil web) : dans la presse française, le tiret est plus fréquent chez les humains que chez l'IA. |
| `fr.typo.tiret-demi` *web* | typography | 2 | 0 | En dash used as a dash. House-style rule (web profile): in French news, dashes are more frequent in human text than in AI text. | Demi-cadratin (–) utilisé comme tiret. Règle de style maison (profil web) : dans la presse française, le tiret est plus fréquent chez les humains que chez l'IA. |
| `fr.typo.deux-points-titre` | format | 1 | 2 | Heading built as 'Topic: subtitle'. | Titre en « Sujet : sous-titre ». |
| `fr.format.gras` | format | 1 | 6 | Bold overuse. | Abus de gras. |
| `fr.format.liste-intitule` | format | 2 | 3 | Bullets that all start with a bold label. | Puces qui commencent toutes par un intitulé en gras. |
| `fr.format.titre-gabarit` | structure | 1 | 1 | Template heading ('Why X matters', 'The benefits of'). | Titre gabarit (« Pourquoi X est important », « Les avantages de »). |

## English (57)

| Rule | Category | Sev. | Allow. | EN | FR |
|---|---|---|---|---|---|
| `en.opener.imagine` | opener | 1 | 1 | Opens on 'Imagine...': a stock hook. | Ouverture en « Imagine... ». |
| `en.opener.ever-wondered` | opener | 2 | 0 | 'Have you ever wondered' hook. | Accroche « Have you ever wondered ». |
| `en.opener.did-you-know` | opener | 2 | 0 | 'Did you know' hook. | Accroche « Did you know ». |
| `en.opener.world-where` | opener | 3 | 0 | 'In today's fast-paced world' framing. | Cadrage « In today's fast-paced world ». |
| `en.opener.age-of` | opener | 2 | 0 | 'In the age of' framing. | Cadrage « In the age of ». |
| `en.opener.important-note` | opener | 3 | 0 | 'It is important to note' filler. | Remplissage « It is important to note ». |
| `en.opener.goes-without` | opener | 2 | 0 | 'It goes without saying'. | « It goes without saying ». |
| `en.opener.without-ado` | opener | 2 | 0 | 'Without further ado'. | « Without further ado ». |
| `en.opener.delve` | opener | 3 | 0 | 'Delve / dive in'. | « Delve / dive in ». |
| `en.opener.lets-explore` | opener | 1 | 1 | 'Let's explore' opener. | Ouverture « Let's explore ». |
| `en.opener.whether-youre` | opener | 2 | 0 | 'Whether you're X or Y' audience sweep. | Balayage d'audience « Whether you're X or Y ». |
| `en.meta.this-article` | meta | 2 | 1 | Text describes itself. | Le texte se commente. |
| `en.meta.we-will` | meta | 2 | 0 | Announces what the text will do. | Annonce de plan. |
| `en.meta.as-mentioned` | meta | 2 | 0 | Back-reference to earlier text. | Renvoi interne. |
| `en.meta.ultimate-guide` | meta | 2 | 0 | 'Ultimate guide' self-labelling. | Auto-qualification « ultimate guide ». |
| `en.chat.sure` | chat | 3 | 0 | Chatbot reply opener. | Ouverture de chatbot. |
| `en.chat.hope-helps` | chat | 3 | 0 | 'I hope this helps'. | « I hope this helps ». |
| `en.chat.feel-free` | chat | 1 | 1 | 'Feel free to' reflex CTA. | « Feel free to ». |
| `en.chat.here-is` | chat | 3 | 0 | Generation preamble. | Préambule de génération. |
| `en.chat.as-an-ai` | chat | 3 | 0 | Model disclaimer. | Avertissement de modèle. |
| `en.vocab.ai-words` | vocabulary | 2 | 2 | High-frequency AI vocabulary. | Vocabulaire IA à haute fréquence (tapestry, pivotal, foster...). |
| `en.vocab.intensifiers` | vocabulary | 1 | 4 | Intensifier overuse. | Abus d'intensifs. |
| `en.vocab.key-role` | significance | 3 | 0 | 'Plays a key role'. | « Plays a key role ». |
| `en.vocab.testament` | significance | 2 | 0 | 'Is a testament to'. | « Is a testament to ». |
| `en.vocab.underscores` | significance | 2 | 0 | 'Underscores the importance'. | « Underscores the importance ». |
| `en.vocab.landscape` | vocabulary | 2 | 0 | Abstract 'landscape'. | « Landscape » abstrait. |
| `en.vocab.navigate` | vocabulary | 2 | 0 | Figurative 'navigate'. | « Navigate » figuré. |
| `en.vocab.evolving` | significance | 3 | 0 | 'Ever-evolving' cliché. | Cliché « ever-evolving ». |
| `en.vocab.potential` | vocabulary | 2 | 0 | 'Unlock the full potential'. | « Unlock the full potential ». |
| `en.vocab.revolution` | vocabulary | 2 | 0 | Revolution/game-changer hype. | Battage « game-changer ». |
| `en.vocab.range` | vocabulary | 1 | 1 | 'A wide range of' filler. | Remplissage « a wide range of ». |
| `en.vocab.cornerstone` | vocabulary | 2 | 0 | 'Cornerstone' cliché. | Cliché « cornerstone ». |
| `en.vocab.paves` | vocabulary | 2 | 0 | 'Paves the way'. | « Paves the way ». |
| `en.vocab.balance` | vocabulary | 2 | 0 | 'A delicate balance'. | « A delicate balance ». |
| `en.vocab.jargon` | vocabulary | 2 | 0 | Consulting jargon. | Jargon de consultant. |
| `en.promo.nestled` | promo | 3 | 0 | Travel-brochure puffery. | Ton de brochure (nestled, breathtaking). |
| `en.promo.rich` | promo | 2 | 0 | 'Rich heritage' puffery. | « Rich heritage ». |
| `en.promo.boost` | promo | 2 | 0 | 'Supercharge your X' hype verb. | « Supercharge your X ». |
| `en.promo.cutting-edge` | promo | 1 | 1 | 'Cutting-edge' puffery. | « Cutting-edge ». |
| `en.promo.seamless` | promo | 1 | 0 | 'Seamless experience' copy. | « Seamless experience ». |
| `en.syntax.not-x-but-y` | parallelism | 2 | 1 | Negate-then-assert ('It's not X, it's Y'). | Antithèse « It's not X, it's Y ». |
| `en.syntax.not-only` | parallelism | 2 | 1 | 'Not only... but also'. | « Not only... but also ». |
| `en.syntax.more-than` | parallelism | 2 | 0 | 'More than an X, it's a Y'. | « More than an X, it's a Y ». |
| `en.syntax.ing-tail` | participle | 2 | 0 | Trailing -ing clause that adds fake depth. | Proposition en -ing finale (fausse profondeur). |
| `en.syntax.serves-as` | copula | 2 | 1 | Copula avoidance ('serves as'). | Évitement de « is » (« serves as »). |
| `en.syntax.false-range` | parallelism | 1 | 0 | False range ('from X to Y, from A to B'). | Fausse étendue (from X to Y, from A to B). |
| `en.vague.experts` | vague | 1 | 1 | Vague authority. | Autorité vague. |
| `en.hedge.pileup` | hedge | 1 | 2 | Hedging pile-up. | Accumulation d'atténuations. |
| `en.close.conclusion` | conclusion | 2 | 1 | Signposted conclusion. | Conclusion signalée. |
| `en.close.future` | conclusion | 3 | 0 | Generic upbeat closer. | Fin générique optimiste. |
| `en.close.lesson` | lesson | 2 | 0 | Stated lesson / takeaway. | Leçon énoncée. |
| `en.typo.em-dash` *web* | typography | 2 | 0 | Em dash. | Tiret cadratin. |
| `en.format.title-case` | format | 1 | 2 | Title Case headings. | Titres en Title Case. |
| `en.format.colon-heading` | format | 1 | 2 | Heading built as 'Topic: subtitle'. | Titre « Sujet : sous-titre ». |
| `en.format.bold` | format | 1 | 6 | Bold overuse. | Abus de gras. |
| `en.format.bold-bullets` | format | 2 | 3 | Bullets that all start with a bold label. | Puces à intitulé en gras. |
| `en.format.template-heading` | structure | 1 | 1 | Template heading. | Titre gabarit. |
