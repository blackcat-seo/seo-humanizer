# Catalogue des règles humscan

Généré depuis `humscan/rules/*.json`. Sévérité : 1 faible, 2 moyenne, 3 forte (pèse 4 points). « Tolérance » = occurrences admises par tranche de 1000 mots avant pénalité.

## Français (67 règles)

| Règle | Catégorie | Sév. | Tolérance | Ce qui est repéré | Correction |
|---|---|---|---|---|---|
| `fr.opener.imaginez` | opener | 2 | 0 | Ouverture en « Imaginez... » : accroche toute faite. | Entrez directement par le fait, le cas ou le chiffre. |
| `fr.opener.deja-demande` | opener | 2 | 0 | Question rhétorique « Vous êtes-vous déjà demandé ». | Posez la vraie question du lecteur, ou supprimez. |
| `fr.opener.saviez-vous` | opener | 2 | 0 | Accroche « Saviez-vous que ». | Donnez le fait, sans le mettre en devinette. |
| `fr.opener.monde-ou` | opener | 3 | 0 | Cadrage « Dans un monde où... ». | Supprimez le décor, commencez au sujet. |
| `fr.opener.ere` | opener | 2 | 0 | Cadrage « À l'ère du... / À l'heure où... ». | Datez précisément ou supprimez. |
| `fr.opener.de-nos-jours` | opener | 1 | 1 | « De nos jours » : repère temporel vague. | Donnez une date ou une période précise. |
| `fr.opener.plus-que-jamais` | opener | 2 | 0 | Emphase « plus que jamais ». | Dites ce qui a changé, et quand. |
| `fr.opener.force-constater` | opener | 2 | 0 | Formule « Force est de constater ». | Énoncez le constat directement. |
| `fr.opener.il-convient` | opener | 3 | 0 | Remplissage « Il est important de noter / Il convient de souligner ». | Supprimez la formule et gardez l'information. |
| `fr.opener.va-sans-dire` | opener | 2 | 0 | « Il va sans dire » : si ça va sans dire, ne le dites pas. |  |
| `fr.opener.sans-plus-tarder` | opener | 2 | 0 | « Sans plus tarder » : transition vide. |  |
| `fr.opener.plongeons` | opener | 3 | 0 | « Plongeons dans... » : l'équivalent français de « delve ». | Commencez simplement par le premier point. |
| `fr.opener.explorons` | opener | 1 | 1 | Ouverture « Explorons / Découvrons ensemble ». |  |
| `fr.opener.que-vous-soyez` | opener | 2 | 0 | Balayage d'audience « Que vous soyez X ou Y ». | Parlez à un lecteur précis. |
| `fr.meta.cet-article` | meta | 2 | 1 | Le texte se commente (« Dans cet article »). | Le titre annonce déjà le sujet : entrez dedans. |
| `fr.meta.nous-allons` | meta | 2 | 0 | Annonce de plan (« nous allons voir »). |  |
| `fr.meta.comme-vu` | meta | 2 | 0 | Renvoi interne (« comme nous l'avons vu »). |  |
| `fr.meta.guide-complet` | meta | 2 | 0 | Auto-qualification « guide complet / ultime ». |  |
| `fr.chat.bien-sur` | chat | 3 | 0 | Ouverture de réponse de chatbot restée dans le texte. |  |
| `fr.chat.espere-aide` | chat | 3 | 0 | « J'espère que cela vous aide ». |  |
| `fr.chat.hesitez` | chat | 1 | 1 | « N'hésitez pas à » : appel à l'action réflexe. | Dites ce que le lecteur gagne à le faire. |
| `fr.chat.voici` | chat | 3 | 0 | Préambule de génération (« Voici un article »). |  |
| `fr.chat.en-tant-que-ia` | chat | 3 | 0 | Avertissement de modèle resté dans le texte. |  |
| `fr.vocab.intensifs` | vocabulary | 1 | 3 | Abus d'intensifs (crucial, essentiel, incontournable...). | Gardez-en un, remplacez les autres par la raison concrète. |
| `fr.vocab.role-cle` | significance | 3 | 0 | Emphase « joue un rôle clé ». | Dites ce que ça fait, concrètement. |
| `fr.vocab.temoigne` | significance | 2 | 0 | « Témoigne de » : emphase sur la portée. |  |
| `fr.vocab.souligne` | significance | 2 | 0 | « Souligne l'importance de... ». |  |
| `fr.vocab.tournant` | significance | 2 | 0 | « Marque un tournant ». |  |
| `fr.vocab.constante-evolution` | significance | 3 | 0 | Cliché « en constante évolution ». |  |
| `fr.vocab.paysage` | vocabulary | 2 | 0 | « Paysage » abstrait (le paysage numérique...). |  |
| `fr.vocab.naviguer` | vocabulary | 2 | 0 | « Naviguer dans » au sens figuré. |  |
| `fr.vocab.meandres` | vocabulary | 2 | 0 | Cliché « les méandres / arcanes / subtilités de ». |  |
| `fr.vocab.potentiel` | vocabulary | 2 | 0 | « Libérer tout le potentiel ». |  |
| `fr.vocab.revolution` | vocabulary | 2 | 0 | Battage « révolutionner / changer la donne ». |  |
| `fr.vocab.eventail` | vocabulary | 2 | 0 | Remplissage « un large éventail de / une myriade de ». |  |
| `fr.vocab.tapisserie` | vocabulary | 3 | 0 | Métaphore « tapisserie / mosaïque / symphonie de ». |  |
| `fr.vocab.pierre-angulaire` | vocabulary | 2 | 0 | Cliché « pierre angulaire / clé de voûte ». |  |
| `fr.vocab.ouvre-voie` | vocabulary | 2 | 0 | « Ouvre la voie à ». |  |
| `fr.vocab.equilibre` | vocabulary | 2 | 0 | « Un subtil équilibre ». |  |
| `fr.vocab.holistique` | vocabulary | 2 | 0 | Jargon de consultant (holistique, synergie, levier de croissance). |  |
| `fr.vocab.atout` | promo | 2 | 0 | Emphase « un véritable atout / allié ». |  |
| `fr.vocab.propulser` | promo | 2 | 0 | Verbe de battage « propulser / booster votre... ». |  |
| `fr.vocab.avant-garde` | promo | 1 | 1 | « À la pointe / d'avant-garde ». |  |
| `fr.promo.niche` | promo | 3 | 0 | Ton de brochure « niché au cœur de ». |  |
| `fr.promo.souffle` | promo | 3 | 0 | Superlatifs « à couper le souffle / véritable joyau ». |  |
| `fr.promo.riche` | promo | 2 | 0 | « Riche patrimoine / histoire ». |  |
| `fr.promo.experience` | promo | 1 | 0 | « Une expérience fluide / optimale ». |  |
| `fr.syntax.pas-x-mais-y` | parallelism | 2 | 1 | Antithèse réflexe « Ce n'est pas X, c'est Y ». | Dites ce que c'est, sans d'abord dire ce que ce n'est pas. |
| `fr.syntax.non-seulement` | parallelism | 2 | 1 | « Non seulement... mais aussi ». |  |
| `fr.syntax.plus-quun` | parallelism | 2 | 0 | « Plus qu'un X, c'est un Y ». |  |
| `fr.syntax.participe-final` | participle | 2 | 0 | Participe présent de fin de phrase qui ajoute une fausse profondeur (« , soulignant... »). | Coupez la phrase, ou dites qui affirme ce lien. |
| `fr.syntax.se-positionne` | copula | 2 | 1 | Évitement de « est » (« se positionne comme »). | Écrivez « est », ou montrez-le. |
| `fr.syntax.constitue` | copula | 1 | 0 | « Constitue un véritable... ». |  |
| `fr.syntax.triplet-gerondif` | parallelism | 1 | 0 | Trois gérondifs empilés (en X-ant, en Y-ant et en Z-ant). |  |
| `fr.vague.experts` | vague | 2 | 0 | Autorité vague (« selon les experts »). | Nommez la source, la date, le chiffre. |
| `fr.vague.etudes` | vague | 2 | 0 | « Des études montrent » sans source. |  |
| `fr.hedge.attenuation` | hedge | 1 | 2 | Accumulation d'atténuations. |  |
| `fr.close.conclusion` | conclusion | 2 | 1 | Conclusion signalée (« En conclusion / En résumé »). | Finissez sur le dernier point utile, pas sur un résumé. |
| `fr.close.avenir` | conclusion | 3 | 0 | Fin générique optimiste (« l'avenir s'annonce prometteur »). |  |
| `fr.close.retenir` | lesson | 2 | 0 | Leçon énoncée (« Ce qu'il faut retenir »). | Énoncez le point une fois, là où il frappe, et ne le répétez pas en conclusion. |
| `fr.close.a-vous` | conclusion | 1 | 0 | Fin « À vous de jouer / toutes les cartes en main ». |  |
| `fr.typo.tiret-cadratin` (profil web) | typography | 2 | 0 | Tiret cadratin (—). Règle de style maison (profil web) : dans la presse française, le tiret est plus fréquent chez les humains que chez l'IA. | Virgule, deux-points, parenthèses ou point. |
| `fr.typo.tiret-demi` (profil web) | typography | 2 | 0 | Demi-cadratin (–) utilisé comme tiret. Règle de style maison (profil web) : dans la presse française, le tiret est plus fréquent chez les humains que chez l'IA. |  |
| `fr.typo.deux-points-titre` | format | 1 | 2 | Titre en « Sujet : sous-titre ». |  |
| `fr.format.gras` | format | 1 | 6 | Abus de gras. |  |
| `fr.format.liste-intitule` | format | 2 | 3 | Puces qui commencent toutes par un intitulé en gras. |  |
| `fr.format.titre-gabarit` | structure | 1 | 1 | Titre gabarit (« Pourquoi X est important », « Les avantages de »). |  |

## Anglais (57 règles)

| Règle | Catégorie | Sév. | Tolérance | Ce qui est repéré | Correction |
|---|---|---|---|---|---|
| `en.opener.imagine` | opener | 1 | 1 | Ouverture en « Imagine... ». |  |
| `en.opener.ever-wondered` | opener | 2 | 0 | Accroche « Have you ever wondered ». |  |
| `en.opener.did-you-know` | opener | 2 | 0 | Accroche « Did you know ». |  |
| `en.opener.world-where` | opener | 3 | 0 | Cadrage « In today's fast-paced world ». |  |
| `en.opener.age-of` | opener | 2 | 0 | Cadrage « In the age of ». |  |
| `en.opener.important-note` | opener | 3 | 0 | Remplissage « It is important to note ». |  |
| `en.opener.goes-without` | opener | 2 | 0 | « It goes without saying ». |  |
| `en.opener.without-ado` | opener | 2 | 0 | « Without further ado ». |  |
| `en.opener.delve` | opener | 3 | 0 | « Delve / dive in ». |  |
| `en.opener.lets-explore` | opener | 1 | 1 | Ouverture « Let's explore ». |  |
| `en.opener.whether-youre` | opener | 2 | 0 | Balayage d'audience « Whether you're X or Y ». |  |
| `en.meta.this-article` | meta | 2 | 1 | Le texte se commente. |  |
| `en.meta.we-will` | meta | 2 | 0 | Annonce de plan. |  |
| `en.meta.as-mentioned` | meta | 2 | 0 | Renvoi interne. |  |
| `en.meta.ultimate-guide` | meta | 2 | 0 | Auto-qualification « ultimate guide ». |  |
| `en.chat.sure` | chat | 3 | 0 | Ouverture de chatbot. |  |
| `en.chat.hope-helps` | chat | 3 | 0 | « I hope this helps ». |  |
| `en.chat.feel-free` | chat | 1 | 1 | « Feel free to ». |  |
| `en.chat.here-is` | chat | 3 | 0 | Préambule de génération. |  |
| `en.chat.as-an-ai` | chat | 3 | 0 | Avertissement de modèle. |  |
| `en.vocab.ai-words` | vocabulary | 2 | 2 | Vocabulaire IA à haute fréquence (tapestry, pivotal, foster...). |  |
| `en.vocab.intensifiers` | vocabulary | 1 | 4 | Abus d'intensifs. |  |
| `en.vocab.key-role` | significance | 3 | 0 | « Plays a key role ». |  |
| `en.vocab.testament` | significance | 2 | 0 | « Is a testament to ». |  |
| `en.vocab.underscores` | significance | 2 | 0 | « Underscores the importance ». |  |
| `en.vocab.landscape` | vocabulary | 2 | 0 | « Landscape » abstrait. |  |
| `en.vocab.navigate` | vocabulary | 2 | 0 | « Navigate » figuré. |  |
| `en.vocab.evolving` | significance | 3 | 0 | Cliché « ever-evolving ». |  |
| `en.vocab.potential` | vocabulary | 2 | 0 | « Unlock the full potential ». |  |
| `en.vocab.revolution` | vocabulary | 2 | 0 | Battage « game-changer ». |  |
| `en.vocab.range` | vocabulary | 1 | 1 | Remplissage « a wide range of ». |  |
| `en.vocab.cornerstone` | vocabulary | 2 | 0 | Cliché « cornerstone ». |  |
| `en.vocab.paves` | vocabulary | 2 | 0 | « Paves the way ». |  |
| `en.vocab.balance` | vocabulary | 2 | 0 | « A delicate balance ». |  |
| `en.vocab.jargon` | vocabulary | 2 | 0 | Jargon de consultant. |  |
| `en.promo.nestled` | promo | 3 | 0 | Ton de brochure (nestled, breathtaking). |  |
| `en.promo.rich` | promo | 2 | 0 | « Rich heritage ». |  |
| `en.promo.boost` | promo | 2 | 0 | « Supercharge your X ». |  |
| `en.promo.cutting-edge` | promo | 1 | 1 | « Cutting-edge ». |  |
| `en.promo.seamless` | promo | 1 | 0 | « Seamless experience ». |  |
| `en.syntax.not-x-but-y` | parallelism | 2 | 1 | Antithèse « It's not X, it's Y ». |  |
| `en.syntax.not-only` | parallelism | 2 | 1 | « Not only... but also ». |  |
| `en.syntax.more-than` | parallelism | 2 | 0 | « More than an X, it's a Y ». |  |
| `en.syntax.ing-tail` | participle | 2 | 0 | Proposition en -ing finale (fausse profondeur). |  |
| `en.syntax.serves-as` | copula | 2 | 1 | Évitement de « is » (« serves as »). |  |
| `en.syntax.false-range` | parallelism | 1 | 0 | Fausse étendue (from X to Y, from A to B). |  |
| `en.vague.experts` | vague | 1 | 1 | Autorité vague. |  |
| `en.hedge.pileup` | hedge | 1 | 2 | Accumulation d'atténuations. |  |
| `en.close.conclusion` | conclusion | 2 | 1 | Conclusion signalée. |  |
| `en.close.future` | conclusion | 3 | 0 | Fin générique optimiste. |  |
| `en.close.lesson` | lesson | 2 | 0 | Leçon énoncée. |  |
| `en.typo.em-dash` (profil web) | typography | 2 | 0 | Tiret cadratin. |  |
| `en.format.title-case` | format | 1 | 2 | Titres en Title Case. |  |
| `en.format.colon-heading` | format | 1 | 2 | Titre « Sujet : sous-titre ». |  |
| `en.format.bold` | format | 1 | 6 | Abus de gras. |  |
| `en.format.bold-bullets` | format | 2 | 3 | Puces à intitulé en gras. |  |
| `en.format.template-heading` | structure | 1 | 1 | Titre gabarit. |  |
