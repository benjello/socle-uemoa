# Comptes nationaux longs : Sénégal, Mali, Côte d'Ivoire

Note de cadrage du 26/12/2026 (session core-uemoa), à la demande de l'utilisateur : « des comptes nationaux de
qualité, remontant depuis aujourd'hui », pour les trois pays.

Cible : pour chaque pays, des séries annuelles les plus longues possible, de l'année la plus récente vers le passé :
1. PIB nominal et en volume, et emplois du PIB (consommation finale des ménages et des administrations, FBCF,
   exportations, importations) ;
2. valeur ajoutée par branche ;
3. compte des administrations publiques (S13), pour le rapprochement avec le TOFE.

Chaque année porte sa base comptable, son édition et sa source, et chaque raccord entre bases est documenté.

## 1. Ce qui existe (inventaire du 26/12, lecture seule)

Abréviation : WA = `~/data/policy-guides-sources/west-africa`.

| Pays | Base courante (producteur) | Plus longue série officielle déjà extraite | Raccords existants | Trous |
|---|---|---|---|---|
| SN | 2021 / SCN 2008 (ANSD, 2014-2025) ; base 2014 (1999-2023) | ANSD base 2014 : 1999-2023 (`WA/corpus/senegal/ansd/cn-agregats-sn.csv`) ; S1-S2 base 2014 : 2014-2022 | aucun entre les bases 2014 et 2021 (juxtaposées par choix) ; EDEN : 1990-1998 révisé en 2022 sans documentation, 1960-1989 non raccordé (saut de +45 % en 1990) | série base 1999 sur 1980-2014 jamais ouverte (Senegal Data Portal bloqué) ; S13 absent après 2022 et en base 2021 |
| ML | 2015 / SCN 2008 (INSTAT), rétropolée sur 1980-2023 | INSTAT : 1980-2023 et trimestriel 2004T1-2025T4 (`WA/corpus/mali/instat-pib-bases.csv`) | rétropolation INSTAT officielle : ancienne base × 1,18912, sauf 1993, 1995 et 2008 ; méthode avant 1990 non publiée | pas de compte S13 |
| CI | 2015 / SCN 2008 (ANStat) | BDSM : 2000-2023, rétropolation ANStat (`WA/corpus/uemoa/bdsm/bdsm-cn-tidy.csv`) | `ci-pib-nominal` du guide : DBnomics 1990-2017, EDEN 2018-2022, WEO 2023-2024 ; EDEN avant 2015 = ancienne base 1996 × 1,3823 | site ANStat bloqué ; années 1996-1999 ; pas de compte S13 |

Le guide de chaque pays lit ses propres instantanés (`plan-macro.yml`) : SN `sn-pib-nominal` et
`sn-pib-nominal-base2021`, ML `ml-pib-nominal` (1980-2025), CI `ci-pib-nominal`.

## 2. Fait nouveau : UNdata (UNSD, « Official Country Data »)

UNdata publie les comptes que chaque pays transmet à l'UNSD, série par série, avec leur système (SCN 1968, 1993 ou
2008). Le site répond sans blocage. Le lien de téléchargement est cassé, mais la pagination de `Data.aspx` (paramètre
`v`) donne toutes les lignes. Le Mali l'emploie déjà pour 2019-2025 (`mali/scripts/comptes_nationaux.py`, pages
HTML). Relevé du 26/12, fait dans /tmp sans rien écrire sous ~/data :

| Table (groupe) | SN | CI | ML |
|---|---|---|---|
| 1.1 emplois du PIB, prix courants (101) | SCN 1968 : 1970-1980 et 1979-2000 ; SCN 1993 : 1996-2014 ; SCN 2008 : 1999-2024 | SCN 1968 : 1970-2000 ; SCN 1993 : 2005-2014 ; SCN 2008 : 2015-2023 | SCN 1968 : 1970-1980 et 1981-2014 ; SCN 1993 : 1990-2023 ; SCN 2008 : 2004-2025 |
| 1.2 prix constants (102), 1.3 (103), 2.1 et 2.2 valeur ajoutée par branche (201, 202) | 986, 1 318, 920 et 890 lignes | 487, 678, 768 et 615 lignes | 853, 423, 1 251 et 1 181 lignes |
| 4.5 administrations publiques (405) | SCN 1968 : 1990-1998 ; SCN 1993 : 1996-2006 ; SCN 2008 : 2014-2022 | SCN 1968 : 1989-2000 | — (aucune table 4.x) |

Conséquences :
- Les trois pays ont des séries officielles depuis 1970, et les bases successives se chevauchent : SN 1999-2000
  et 1996-2014, ML 1990-2014 et 2004-2023. On peut donc mesurer chaque raccord au lieu de le supposer.
- **CI : aucun chevauchement entre le SCN 1968 (fin 2000) et le SCN 1993 (début 2005).** Le trou 2001-2004 se
  comble par la rétropolation ANStat de la BDSM (2000-2014) et par l'ancienne base 1996 d'EDEN.
- **S13** : le Sénégal a un compte des administrations publiques sur 1990-2006 et 2014-2022, la Côte d'Ivoire sur
  1989-2000 seulement, le Mali n'en a aucun.
- UNdata est un **rediffuseur** : la règle de l'auteur du 26/12 sur les données en amont ne vise que les enquêtes.
  Par prudence, chaque série UNdata sera recoupée avec le producteur national là où il est lisible (ANSD base 2014,
  INSTAT 2015, BDSM pour la CI) ; le Mali le fait déjà (2023 identique à l'INSTAT).

## 3. Méthode : options (décision D1)

- **A. Juxtaposer** les segments officiels, chacun dans sa base, sans raccord calculé (c'est l'état actuel au
  Sénégal). Avantage : aucun chiffre fabriqué. Inconvénients : pas de série continue, et les ratios au PIB
  sautent à chaque changement de base.
- **B. Raccorder par chevauchement** : la base la plus récente fait foi. Toute rétropolation officielle passe avant
  (INSTAT 1980-2014, BDSM 2000-2014). Au-delà, l'ancienne base est recalée sur la nouvelle par le rapport mesuré
  sur les années communes, ce qui conserve les taux de croissance de l'ancienne base. Chaque année porte son
  segment, le coefficient appliqué et l'année ou les années de calage. Les segments bruts restent publiés à côté.
  Avantages : série continue, méthode standard (« rétropolation par les taux de croissance »), transparente et
  testable. Inconvénient : ce sont des chiffres calculés par nous, à signaler comme tels.
- **C. Prendre une série internationale continue** (WEO, WDI). Avantage : immédiat. Inconvénients : rétropolations
  non documentées ; pour le Sénégal, le WEO est 31 à 59 % au-dessus d'EDEN avant 1990 ; la règle de `fmi-acces.md`
  écarte déjà le FMI pour le Mali.

**Recommandation : B**, avec A conservé (segments bruts) et C réservé aux contrôles. B deviendrait discutable si
un producteur publiait sa propre rétropolation longue : elle remplacerait alors le raccord calculé.

## 4. Organisation du travail (décisions D2 à D4)

- **D2. Où vivent les séries.** Recommandation :
  - captures UNdata et sorties dans le dépôt de sources régional
    (`WA/corpus/{senegal,cote_ivoire}/undata/`, comme le Mali), produites par un script de ce dépôt ;
  - fonction générique de raccord (segments + chevauchement → série longue avec provenance) dans le socle
    (`core`) ou dans `ppg_core_uemoa` ;
  - les guides lisent des instantanés.

  Alternative : tout dans chaque guide. Moins de coordination, mais trois copies de la même méthode. Écrire sous
  ~/data demande l'accord de l'utilisateur.
- **D3. Ordre.** Recommandation : (1) PIB et emplois, prix courants et constants (tables 1.1, 1.2) ; (2) valeur
  ajoutée par branche (2.1, 2.2) ; (3) S13 (4.5) pour le Sénégal et la Côte d'Ivoire. Le Mali est le plus avancé :
  sa série longue INSTAT sert de banc d'essai du raccord.
- **D4. Qui fait quoi.** Recommandation :
  - core-uemoa : la méthode, l'outil et cette note ;
  - une session sur le dépôt de sources régional : les captures et les séries ;
  - les sessions senegal, mali et cote-divoire : l'intégration dans leur guide (instantanés, annexes PIB).

  Les sessions pays sont actives : ne rien écrire dans leurs dépôts sans leur relais.

## 5. Contrôles prévus

- Identités comptables par année et par segment : PIB = somme des emplois ; P.5 = P.51 + P.52 (+ P.53).
- Égalité du segment UNdata le plus récent avec le producteur national (ANSD, INSTAT, BDSM) aux arrondis près.
- Coefficient de raccord : stabilité sur les années de chevauchement. Une dispersion au-delà de quelques pour cent
  est un signal à documenter, pas un chiffre à lisser.
- Comparaison finale avec EDEN, le WEO et le WDI, avec écarts commentés.

## 6. Décisions et premier résultat (26/12)

L'auteur a retenu toutes les recommandations (Q63 a, par roadmap) : D1 B, D2, D3, D4.

Outils livrés au socle :
- `core` PR #185 : `ppg_core/undata_sna.py`, commande `ppg-undata-sna fetch|tidy|series`.
- `core` PR #186 : `ppg_core/splice.py`, commande `ppg-splice` (ancre par défaut : la plus ancienne année commune ;
  diagnostic par segment : années communes, coefficient, dispersion).

Captures : tables 1.1 et 1.2 (groupes 101, 102) des trois pays, par `ppg-collect` (écrivain déclaré du corpus),
sous `WA/corpus/{senegal,cote_ivoire,mali}/undata/` (fichiers `undata-sna-g{G}-c{C}-p{NN}.html` et
`catalogue.csv`). Pages : SN 41, CI 23, ML 39.

**Banc d'essai du Mali, PIB nominal** (table 1.1, B.1*g, ordre SCN 2008 série 1000 → SCN 1993 série 100 → SCN
1968 série 20 → SCN 1968 série 10) :

| Segment | Années | Chevauchement | Coefficient | Dispersion |
|---|---|---|---|---|
| SCN 2008, série 1000 | 2004-2025 | — | 1 | — |
| SCN 1993, série 100 | 1990-2023 | 20 ans | 1,18912 | 1,54 % |
| SCN 1968, série 20 | 1981-2014 | 22 ans | 1,29433 | 12,75 % |
| SCN 1968, série 10 | 1970-1980 | aucun | — | — |

- **1990-2023 : la série raccordée est identique à la rétropolation INSTAT** (écart nul à l'arrondi ; coefficient
  1,18912 = celui de `instat-mali-rebasage.md`). La méthode B retrouve la rétropolation officielle là où elle existe.
- 2024-2025 : +0,02 % et −0,20 % par rapport à l'INSTAT (millésimes différents, déjà signalé par le guide Mali).
- **1981-1989 : écarts de −19 % à +6 %** avec l'INSTAT, dont la méthode avant 1990 n'est pas publiée. Le rapport entre
  le SCN 1968 et la nouvelle base varie de 12,75 % sur les années communes : le raccord est fragile. Pour le
  Mali, la série INSTAT (rétropolation officielle 1980-2023) passe avant, conformément à D1 ; le raccord UNdata ne
  sert qu'au contrôle.
- 1970-1980 : la série 10 ne chevauche pas la série 20 ; un pont reste à trouver (EDEN, WDI en contrôle).

**Constats du Sénégal** (session senegal, 26/12, table 1.1) :
- la série 1000 (SCN 2008) est égale à la base 2014 de l'ANSD, à l'arrondi près, sur 1999-2023 ;
- la série 30 (SCN 1968) est égale à EDEN sur 1979-1989 à ±0,4 près : la « base non identifiée » d'EDEN avant 1990 en
  vient ;
- la série 20 est égale à EDEN sur 1970-1978 à 0,6 % près.

**Table 1.2 (prix constants)** : les pages capturées le 26/12 n'ont pas de colonne Value, car la sélection `c=` de l'URL
excluait les colonnes Base Year et Value. Le lecteur est corrigé (core #198). La recapture attend l'accord de l'auteur
pour écraser les pages.

Prochaines étapes (ralenties : priorité de l'auteur aux outils et au nettoyage, 26/12) : SN et CI avec le même
gabarit (CI : pont 2001-2004 par la BDSM) ; emplois du PIB et volumes (1.2) ; relais aux sessions pays.

## 7. Reports et lacunes

- Senegal Data Portal (`senegal.opendataforafrica.org`), ANStat (`anstat.ci`) et `ansd.sn` : toujours bloqués par
  Cloudflare le 26/12 (403 ou délai dépassé) ; EDEN en 404 depuis le 04/12.
- UNdata : contenu de 1.2, 1.3, 2.x et 4.5 non lu (comptage seulement). Unités à vérifier : le Mali signale
  que la colonne « 1000 CFA franc » contient des FCFA.
- Les séries SCN 1968 de UNdata pour la CI (1970-2000) et le SN (1979-2000) sont les seules sources officielles
  annuelles connues d'avant 1990 hors EDEN ; leur base de prix n'est pas encore identifiée.
