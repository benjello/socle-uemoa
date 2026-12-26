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

**Table 1.2 (prix constants)** : les premières pages n'avaient pas de colonne Value (la sélection `c=` de l'URL
excluait Base Year et Value). Lecteur corrigé (core #198, correspondance par en-tête) ; pages recapturées le 26/12
(Q84 a) : SN 986 lignes, CI 487, ML 853, toutes avec une valeur.

**Constats de la Côte d'Ivoire** (session cote-divoire, 26/12, PR #116, `pib-long-undata-2026-12-26.md`) :
- la série 1000 d'UNdata est la base 2015 ; la rétropolation officielle 1996-2014 est un coefficient constant (1,3823) ;
- avant 1985, la série EDEN du PIB nominal (AAASR1015A0BP) est **décalée dans le temps** : EDEN 1975-1984 = SCN 1968
  (série 10) deux ans plus tôt, 1972-1973 un an plus tôt ; le FMI (SM/86/128) confirme UNdata ;
- le WEO avant 1990 ≈ SCN 1968 × 1,382 ; aucun chevauchement entre les segments UNdata.

**Contrôle d'EDEN au Mali avant 1990** (core-uemoa, 26/12 ; EDEN `DDDSR1015A0BP`, fichier
`WA/corpus/bceao/dbnomics/eden-dbnomics-ci-ml-millesimes.csv`, 19 millésimes du 23/11/2019 au 19/03/2025,
**identiques sur 1965-1989** ; UNdata 1.1, B.1*g, séries 10, 20 et 100). La série d'EDEN avant 1990 n'est pas une
série cohérente :
- **1967-1970 : égale à la série 10 d'UNdata de 1970-1973**, valeur pour valeur (76,3 ; 83,5 ; 94,1 ; 96,4), soit un
  décalage de trois ans vers le passé ; 1966 (67,8) = WDI 1967 ;
- **1982-1984 répètent exactement 1985-1987** (551,4 ; 586,9 ; 590,3) : bloc de trois ans dupliqué ;
- 1985-1989 : proche de la série 20 d'UNdata (rapport de 0,95 à 1,06), sans égalité ;
- 1971-1981 : aucune correspondance avec UNdata (rapport de 1,2 à 2,0 avec la série 10 ou 20) ni avec le WDI ;
- à partir de 1990 : égale à la série 100 (SCN 1993, ancienne base 1997).

En comparaison, le WDI 1968-1979 vaut à peu près la série 10 d'UNdata × 1,30 (rétropolation de la Banque mondiale,
non documentée), et le WDI comme le WEO reprennent l'INSTAT depuis 1980. Comme en Côte d'Ivoire, **EDEN avant 1990
ne doit pas servir de référence pour le Mali** ; la rétropolation INSTAT (1980-2023) fait foi, et UNdata (séries 10
et 20) reste la seule série officielle annuelle connue pour 1970-1979. Relais à la session mali (figure
`pib-nominal-long`, qui trace EDEN depuis 1960).

**Côte d'Ivoire, 2001-2004 : deux « rétropolations » base 2015 qui ne concordent pas** (core-uemoa, 26/12 ; PIB aux
prix du marché, milliards de FCFA ; BDSM `UR.11.05`, `WA/corpus/uemoa/bdsm/bdsm-cn-tidy.csv` ; EDEN `AAASR1015A0BP`,
millésimes du 23/11/2019 et du 19/03/2025 ; UNdata 1.1, séries 10, 100 et 1000) :

| Année | BDSM (base 2015) | EDEN 2025 (base 2015) | EDEN 2019 (base 1996) | UNdata |
|---|---|---|---|---|
| 2000 | 12 089,0 | 10 547,7 | 7 630,3 | 7 605,0 (série 10) |
| 2001 | 12 869,9 | 11 341,7 | 8 204,6 | — |
| 2004 | 13 084,6 | 12 089,3 | 8 745,5 | — |
| 2005 | 13 145,1 | 12 456,8 | 9 011,8 | 9 011,8 (série 100) |
| 2014 | 26 370,6 | 24 137,1 | 17 461,0 | 17 461,0 (série 100) |
| 2015 | 27 086,2 | 27 086,4 | 19 595,3 | 27 086,2 (série 1000) |

- L'ancienne base 1996 d'EDEN (millésime 2019) couvre **sans trou 1996-2015** : elle égale la série 100 d'UNdata sur
  2005-2014 et la série 10 à ±1,5 % sur 1998-2000. Le « trou » 2001-2004 n'existe donc que dans UNdata.
- EDEN 2025 = ancienne base × 1,3823 (constant) : la série saute de 12,2 % entre 2014 et 2015.
- La BDSM donne une autre rétropolation : rapport à l'ancienne base de 1,46 à 1,51 sur 2005-2014 et de 1,59 en 2000 ;
  2014-2015 : +2,7 % seulement. Elle est de 6 à 15 % au-dessus d'EDEN 2025 sur 2000-2014.
- 2015-2021 : BDSM = UNdata 1000 = EDEN ; 2022-2023 : BDSM 1,1 % sous UNdata (millésimes).

Aucune des deux n'est attestée par un document ANStat lu (site bloqué) : on ne sait pas laquelle est « la »
rétropolation officielle. Le profil de la BDSM (pas de saut en 2015, rapport variable) ressemble à une vraie
rétropolation ; celui d'EDEN à un coefficient appliqué par la BCEAO. Selon Q87 a, les deux sont à montrer, sans
raccord, avec l'écart en note. Relais à la session cote-divoire.

### 6 bis. Règle d'usage des séries longues (Q87 a, auteur, 26/12)

La décision Q87 a, prise pour tous les pays, **précise D1** pour l'usage dans les guides :

1. **Affichage** : toutes les séries ensemble, en retenant les séries officielles et leurs rétropolations
   officielles, **sans raccord calculé** ; les écarts sur les années communes sont donnés en note (modèle : senegal
   #100). EDEN, WDI et WEO figurent en comparaison.
2. **Ratios au PIB** : normalisation **par période** : chaque année prend la base officielle la plus récente qui la
   couvre ; les ruptures sont marquées ; **aucun coefficient calculé** n'est appliqué.
3. Un relevé documentaire garde le PIB de son propre document.

Conséquences ici :
- `ppg-splice` reste un **outil de contrôle** (stabilité du rapport entre bases, comparaison avec les rétropolations
  officielles, détection de décalages comme celui d'EDEN en CI) ; il ne fournit pas la série de normalisation des
  guides, et le tableau du banc d'essai du Mali ci-dessus est un contrôle, pas une série à publier ;
- la méthode B (§ 3) n'est plus la règle de publication : seules les rétropolations **officielles** (INSTAT
  1980-2023, coefficient ANStat 1996-2014, ANSD base 2014 depuis 1999) prolongent une base ;
- l'intégration reste aux guides pays (D4).

**Captures du 26/12 (suite)** : tables 2.1, 2.2 (CITI 3), 2.4, 2.5 (CITI 4) et 4.5 (S13) d'UNdata, par
`ppg-undata-sna fetch` puis `ppg-capture --local-list` (provenance dans le `provenance.csv` du dossier pays), sous
`WA/corpus/<pays>/undata/`. 200 pages, toutes lues avec une valeur :

| Table | SN | CI | ML |
|---|---|---|---|
| 2.1 (CITI 3, courants) | 1970-2014, séries 20, 30, 100 | 1970-2014, 10, 100 | 1981-2023, 20, 100 |
| 2.2 (CITI 3, constants) | 1970-2014, 20, 30, 100 | 1975-2014, 10, 100 | 1987-2023, 20, 100 |
| 2.4 (CITI 4, courants) | 1999-2024, 1000 | 2015-2023, 1000 | 2004-2025, 1000 |
| 2.5 (CITI 4, constants) | 1999-2024, 1000 | 2016-2023, 1000 | 2005-2025, 1000 |
| 4.5 (S13) | 1990-2022, 30, 100, 1000 | 1989-2000, 10 | aucune donnée |
| 1.3 (agrégats, RNB) | 1970-2023, 20, 30, 100, 1000 | 1970-2013, 10, 100 | déjà capturée (22/12) |

**Contrôles des branches** (26/12, 1 018 contrôles, tables 2.1, 2.2, 2.4, 2.5) : (a) somme des grandes branches =
B.1g ; (b) B.1g − SIFIM (quand la ligne P.119 dit « Less ») + impôts nets sur les produits (+ écart statistique) =
PIB ; (c) PIB de 2.1 et 2.4 = PIB de la table 1.1, même série. Seuil : 0,1 %.
- **SCN 2008 (série 1000) et SCN 1993 (série 100) : identités vérifiées** dans les trois pays (rares exceptions :
  ML 2.5 en 2024-2025, 0,6 % ; SN 2.4 en 2023, 0,15 % ; SN 2.1 série 100 en 1999, PIB 4,3 % au-dessus de la table 1.1).
  Au Mali et en Côte d'Ivoire, B.1g est avant déduction des SIFIM.
- **SCN 1968 (séries 10, 20, 30) : identités souvent fausses** : CI série 10, somme des branches jusqu'à 18 % de B.1g
  (1991) et 25 % en volume (1989) ; ML série 20, jusqu'à 16 % (2014) ; SN série 30 en volume, jusqu'à 10 % (1984).
  Ces séries anciennes ne sont pas utilisables par branche sans relecture des pages.

**S13 (table 4.5) contre les TOFE d'EDEN** (26/12 ; milliards de FCFA ; impôts S13 = D.2 + D.5 du compte d'affectation
et de distribution secondaire ; TOFE = recettes fiscales, salaires, solde global base caisse) :

| Pays, série | Années | Impôts S13 / recettes fiscales TOFE | D.1 / salaires TOFE | B.9 / solde global TOFE |
|---|---|---|---|---|
| SN, 1000 | 2014-2022 | 1,01 à 1,10 | 1,33 à 1,52 | 0,33 à 1,49 |
| SN, 30 et 100 | 1990-2006 | — (TOFE EDEN sans recettes fiscales avant 2014) | 1,13 à 1,36 | — |
| CI, 10 | 1989-2000 | 0,95 à 1,20 | — | — (pas de B.9) |

- Les impôts du S13 suivent les recettes fiscales du TOFE à 10 % près au Sénégal (1 % en 2021-2022) ; l'écart a le
  signe attendu (le S13 couvre aussi les collectivités et la sécurité sociale), mais n'est pas expliqué ligne à ligne.
- La rémunération des salariés (D.1) dépasse les salaires du TOFE d'un tiers à la moitié : D.1 inclut les cotisations
  patronales et d'autres administrations que l'État central (même définition que la décision 02/2022, voir
  `pacte-convergence-uemoa.md`) ; aucune décomposition publiée n'a été lue.
- **Le besoin de financement du S13 (B.9) ne suit pas le solde global du TOFE** au Sénégal : rapport de 0,33 (2020 :
  −296 contre −903) à 1,49 (2017 : −538 contre −362). **Partiellement expliqué** (comptable-national, 26/12) :
  - verifie : la table 4.5 d'UNdata reprend exactement le compte des administrations publiques de l'ANSD (note sur les
    comptes des secteurs institutionnels 2021-2022, p. 16-18, `WA/corpus/senegal/ansd/Note-nalyse-comptes-secteurs_institutionnels_20212022.pdf`) ;
  - verifie : le solde caisse d'EDEN 2019-2022 est le « déficit base TOFE » d'avant l'audit (Cour des comptes, rapport
    de février 2025, tableau n° 39, p. 43 imprimée :
    https://www.courdescomptes.sn/wp-content/uploads/2025/02/Rapport-de%CC%81finitif-sur-la-situation-des-finances-exercice-2019-au-31-mars-2024.pdf ;
    déficits recalculés 1 351, 1 295, 1 750, 2 192 et 2 291 Md pour 2019-2023) ; les comptes de l'ANSD sont eux aussi
    d'avant l'audit (même PIB que la Cour) : **l'audit n'explique pas l'écart** et le creuserait ;
  - verifie : le tableau 2 d'EDEN (millésime 2025-03-19) n'est pas cohérent en interne après 2018 (D1 > D2 de 572 à
    1 173 Md avec des prêts nets nuls ; lignes 2023 recopiées de 2022 ; solde base engagement 2022-2023 proche des
    déficits recalculés) : mélange de millésimes probable, à confirmer auprès de la BCEAO ;
  - hypothèse non sourcée : périmètre (TOFE = administration centrale budgétaire ; S13 = plus sécurité sociale,
    collectivités, établissements publics) et dépenses en capital du TOFE très au-dessus de la FBCF (776 Md en 2022) ;
  - indécidable sans table de passage TOFE → comptes des administrations publiques (introuvable le 26/12). Seuls les
    impôts et les intérêts se comparent de façon robuste.

Articles IV du FMI (27/12, chercheur-sources, relu sur les textes extraits) : **pas de solde des administrations
publiques ni de table de passage**. verifie : CR 19/27 (annexe, « data for this coverage have only been reported for
2015 », couverture general government) ; CR 22/8, tableau 4 « Budgetary Central Government Operations, GFSM 2001 Classification » : net
lending/borrowing −528 (2019) et −903 (2020), soit **exactement le solde TOFE** d'EDEN ; CR 19/27, tableau 4 : −362
(2017). Le FMI reprend donc le TOFE de l'administration centrale budgétaire (GFSM 2001, pas 2014) ; l'écart au B.9
(−176 en 2017, +607 en 2020) n'y est pas expliqué. L'acquisition nette d'actifs non financiers de l'administration
centrale (1 317 Md en 2020, CR 22/8) est la ligne à confronter à la FBCF du S13, sans décomposition ANSD lue.
Copies lues : web.archive.org (CR 22/8 du 9/2/2026, CR 19/27 du 26/9/2026) ; imf.org en 403 ; CR 23/30 introuvable.

Apport de senegal (27/12, relu ici sur le PDF) : les deux lignes de dépenses d'EDEN ne viennent pas du même millésime. La
ligne D2 (KKKFP1024A0AP) est le TOFE d'avant l'audit (recettes − D2 = solde caisse = Cour, tab. 39 = FMI). La ligne D1
(KKKFP1023A0AP) mêle des millésimes. Source cohérente d'après l'audit : MFB/MEPC, « Développements économiques
récents », avril 2026, tableau 14 « Opérations financières de l'État 2019-2031 », p. 56
(`WA/corpus/senegal/sn-developpements-economiques-recents-2026-04.pdf`, verifie). Son solde budgétaire global vaut
−1 870, −1 359, −2 067, −2 788 et −2 749 Md pour 2019-2023. Rapporté à ce solde, le B.9 de l'ANSD (d'avant l'audit :
−211, −296, −835, −638 Md pour 2019-2022) ne fait plus que 0,11 à 0,40. **L'écart s'élargit**, ce qui confirme que les
comptes des administrations publiques de la base 2014 n'intègrent pas l'audit.

Base 2021 de l'ANSD (27/12, sous-agent et relecture ici) :
- verifie : elle intègre l'audit. La note synthétique des comptes rénovés (nov. 2025,
  `WA/corpus/senegal/ansd/Note-synthetique-resultats-comptes-nationaux-renoves-base2021.pdf`) attribue « +0,7 point » de
  la réévaluation du PIB 2021 à « la prise en compte des données révisées du Tableau des Opérations financières de
  l'État […] à la suite des travaux d'audit sur les finances publiques » ;
- verifie : aucun compte S13 avec B.9 n'y est publié. Les trois classeurs du corpus (30/06/2026, version corrigée, et
  MAJ du 26/09/2026) ne donnent pour le S13 que la consommation finale (P.3) et la valeur ajoutée (onglet « Partage de
  la VA », 2021-2024).

La question reste donc ouverte jusqu'à la publication des comptes des secteurs institutionnels en base 2021.

Reports : comptes des secteurs institutionnels en base 2021 (à guetter) ; TOFE GFSM 2014 de la DPEE ; base GFS du FMI (general government 2015 et suivantes, déclaré à STA) ; nouvelle
base 2021 de l'ANSD (note du 30/06/2026, qui pourrait intégrer l'audit) ; CR 23/30 et revues 2023-2024.

## 7. Reports et lacunes

- Senegal Data Portal (`senegal.opendataforafrica.org`), ANStat (`anstat.ci`) et `ansd.sn` : toujours bloqués par
  Cloudflare le 26/12 (403 ou délai dépassé) ; EDEN en 404 depuis le 04/12.
- UNdata : 1.2, 2.1, 2.2, 2.4, 2.5 et 4.5 capturés et lus le 26/12 (§ 6) . Unités à vérifier : le Mali signale
  que la colonne « 1000 CFA franc » contient des FCFA.
- Les séries SCN 1968 de UNdata pour la CI (1970-2000) et le SN (1979-2000) sont les seules sources officielles
  annuelles connues d'avant 1990 hors EDEN ; leur base de prix n'est pas encore identifiée.
