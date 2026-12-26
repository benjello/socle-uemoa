# Backlog — core-uemoa (`ppg_core_uemoa`)

Mis à jour le 25/12/2026. Plan de la migration : `plan-migration-org-ppg.md` (section « État »).

## Fait

- 24/12 : **transfert GitHub** vers `public-policy-guides/core-uemoa` (recommandation acceptée par
  l'utilisateur) ; remote local mis à jour ; l'ancienne URL ssh redirige (vérifié par `git ls-remote`), donc les
  `[tool.uv.sources]` des guides marchent sans changement ; secret de CI conservé.
- 24/12 soir : **distribution `ppg-core-uemoa`** (PR #3, e063338 ; README « Dépendre de ce paquet »).
- 24/12 soir : **guides UEMOA sur les nouveaux noms**, une PR par guide, fusionnées : mali #6, cote-divoire #52,
  senegal #52. Pas de CI sur PR dans ces guides (seul `pages.yml` sur main) ; validation locale : pytest,
  `ppg-verify-all --no-render`, cellules de figures exécutées. `uv lock` a remplacé `socle-uemoa@ac550db` par
  `ppg-core-uemoa@e063338` sans erreur. Plus aucun ancien nom dans leur code (`socle.toml` garde le chemin local
  `../../socle-uemoa`, à reprendre avec le dossier local).
- 24/12 soir : `sources-afrique-ouest` (accord de l'utilisateur pour `~/data`) : script
  `dbnomics_bceao_extraire.py` sur `ppg-core-uemoa`, sous-commandes anglaises, `db.NOMINAL_GDP`
  (benjello/policy-guides-sources-west-africa #1) ; sortie `--tidy` identique à l'octet près.
- 24/12 soir : **retrait de la coquille `socle_uemoa` et des alias** (PR #4, 96a945f, version 0.3.0 ; CI verte) ;
  table de correspondance gardée (`docs/notes/renommage/correspondance.csv`). Guides montés à 0.3.0 : mali #7,
  cote-divoire #53, senegal #55 (tests, `ppg-verify-all --no-render`, cellules de figures : sorties inchangées).
  Leçon : `gh pr checks --watch` lancé juste après la création de la PR répond « no checks » et laisse fusionner
  avant la CI (arrivé sur #4, CI verte a posteriori) : attendre ~20 s avant de surveiller.
- 24/12 soir : **dossier local** déplacé en `~/projets/public-policy-guides/core-uemoa` (cible de l'utilisateur),
  lien `~/projets/socle-uemoa` → ce dossier (même geste que le socle, `~/projets/socle-socio-fiscal` → `core`).
  `socle.toml` des 3 guides : `socles`/`voisins` = `../core`, `../core-uemoa` ; agents régénérés (mali #8,
  cote-divoire #54, senegal #56 ; `ppg-agents --check` 0, `ppg-session start` trouve les deux,
  `ppg-verify-all --no-render` OK sur main après `uv sync --all-extras`). Leçon : dans un worktree neuf,
  `uv run` sans extras fait échouer `ppg-verify-all` (ModuleNotFoundError) : `uv sync --all-extras` d'abord, et
  ne pas enchaîner la fusion sans contrôler le BILAN.

- 25/12 : `opencode.json` versionné, `.pi/settings.json` ignoré, comme dans les guides (PR #7).
  `.venv` local recréé : ses scripts pointaient encore vers `~/projets/socle-uemoa/.venv` (lien supprimé),
  d'où un `pytest` cassé ; aucun autre venv des guides touché (vérifié).
- 25/12 : **Sénégal dans `BASES`** (PR #8, 0.4.0) : A_3 comparé millésime par millésime à l'édition ANSD
  base 2014 (1999-2023) : 2014+ = base 2014 dans tous les millésimes ; rétropolation 1999-2013 (identique à
  l'ANSD) et révision 1990-1998 (origine non documentée) au millésime 2022-05-06 ; 1960-1989 jamais révisé.
  A_17 rebasé à part (2022-07-29, toute l'histoire, segments non établis) : entrées de `BASES` restreintes
  par tableau (`tables`), `base_of(..., idtab)`. Base 2021 ANSD absente d'EDEN (dernier millésime
  DBnomics 2025-03-19).
- 25/12 : **`snapshots_by_base` / `write_snapshots_by_base`** (PR #9, 0.5.0) : millésimes → un instantané
  `ppg_core.cache` par segment de base (le plus récent millésime où le segment apparaît).
- 25/12 : note **`docs/notes/tec-uemoa-cedeao.md`** (sous-agent juriste, faits UEMOA contre-vérifiés sur la
  préface du TEC 2017) : textes CEDEAO seulement « atteste ».

## À faire (sans décision)

- Guide **Sénégal** (report à sa session) : l'étape 2015 de `dispositifs/droits-douane.yml` est en
  `verifie` sur le PDF du TEC UEMOA 2017, pas sur un texte CEDEAO ni national : à reclasser ou à sourcer
  (voir `docs/notes/tec-uemoa-cedeao.md`).
- TEC : textes primaires lus le 25/12 (02/97, A/DEC.17/01/06, A/SA.1/06/09, protocole A/P1/7/96 du PC
  CEDEAO 0,5 %, déclaration d'Abuja du 15/12/2014), versés dans la note (PR #11). Puis PR #12 : PCS (04/96, 07/99,
  03/2017, 01/2018, 01/2019) et règlement 02/2000. 25/12 : C/REG.1/09/13 (MCP : TAI, TCP, plafond 70 %)
  lu et `verifie` ; 06/2014 seulement `atteste` ; C/REG.1/06/13 `verifie` le 26/12 (recueil ANAC Burkina, p. 124-125 ; listes annexées absentes).
  25/12 (PR #25) : BO UEMOA de 2014 épuisé (aucun BO 2014-début 2015 en ligne) ; 06/2014 `atteste` par le rapport
  2015 de surveillance commerciale (art. 5 nouveau cité, structure 5 899 lignes), 07/2014 identifié (liste des
  catégories, SH 2012). 26/12 : quatrième passage, non trouvé (e-docucenter, izf.net, douanes CI et Togo) ; reste
  le CDX de la Wayback Machine (hors service le 26/12) et quelques douanes nationales.
  26/12 après-midi (juriste) : acte du 22/10/2026 toujours introuvable (dernier BO n° 126 ; presse seulement) ;
  recueil ANAC fouillé (06/2014 daté du 25/9/2014, 07/2014 résumé ; aucun texte UEMOA intégral) ; `uemoa.int/les-actes`
  parcouru (pages 0-8 : aucun acte de 2026 sur TVA, accises, TEC ou pacte) ; communiqués BCEAO sans mention du pacte.
  Reports : CDX Wayback, e-docucenter, douanes nationales. 27/12 : CDX fait (aucun règlement 2014 archivé) ; communiqué
  du CM des 24-25/9/2014 lu (OCR) : examen des deux projets TEC le 24-25/9/2014 `verifie` (adoption sous ces numéros reste `atteste`) (note TEC, sixième passage) ; restent
  textes et listes (douanes bf, sn, ml ; JO Niger). 27/12 : **01/2019 et 02/2019 `verifie`** (BO n° 105 : TEC et catégories en SH 2017,
  applicables au 1/1/2017, 02/2019 abroge les dispositions contraires) ; BO spécial TEC n° 108 (annexe) repéré : les listes
  de 07/2014 ne valent que pour 2015-2016 (rendement encore plus faible). Reste : lire le BO spécial TEC de janvier 2023 (SH 2022 ?).
  Restes (très faible rendement) : 06/2014, listes de C/REG.1/06/13, l'annexe de C/REG.1/09/13, la prorogation C/REG.13/09/20.
  Report aux guides SN, CI, ML : citer leur acte national s'ils appliquent TAI ou TCP.
- TVA : 25/12, `docs/notes/tva-uemoa.md` (directives 02/98 et 02/2009 `verifie` : taux 15-20 %, taux réduit
  5-10 % sur dix lignes au plus depuis 2009, seuils). 25/12 : 06/2002 (art. 1-4), 03/2009 (fourchettes d'accises)
  et 01/2017 (tabacs 50-150 %, conformité au 31/12/2019) `verifie`. Restes : annexe de la 06/2002, 03/98 d'origine, art. 21 d'origine, absence de directive TVA après 2009 : `atteste` pour 2019-2025 (26/12, BO n° 95 et 105-126 dépouillés, OCR des scannés) ; trou BO 96-104 (2016-2019) hors ligne. 27/12 : index CDX de la Wayback (`uemoa.int/.../bibliotheque/`) : aucun BO n° 96-104 ni de 2014-2015 archivé (seuls n° 95, 105-126 et les spéciaux) ; piste close côté Wayback.
  Reports aux guides : **CI** sourcer la transposition du taux réduit de 9 % (pas de taux réduit avant la
  02/2009) ; **SN** identifier le texte national du taux réduit de 10 % de 2011 ; **ML** aucune mention des
  directives TVA dans ses dispositifs.
  Accises (25/12) : guides **SN, CI, ML** vérifier que leur taux d'accise sur les tabacs est dans 50-150 % depuis
  le 31/12/2019 (directive 01/2017) et citer l'acte national ; ne pas citer la 03/98 pour les tabacs après 2019.
- Recettes fiscales (25/12) : `docs/notes/recettes-fiscales-uemoa.md`, décision 01/2022/CM/UEMOA `verifie`
  (droits constatés, exonérations nettes sauf marchés sur financement extérieur, PCS/PC exclus, collectivités
  incluses, cotisations sociales exclues). Report aux guides **SN, CI, ML** : tout taux de pression fiscale cité doit dire s'il
  suit la définition de 2022 (séries antérieures non harmonisées).
- Pacte de convergence (25/12) : `docs/notes/pacte-convergence-uemoa.md`, AA 01/2015 (copie DGE CI), Déclaration
  du 27/04/2020 (suspension) et décision 02/2022 (masse salariale = rémunération des salariés TOFE, cotisations
  patronales, collectivités et sécurité sociale incluses, avantages en nature à 5 % du prix d'acquisition) `verifie`.
  Restes : **nouvel acte additionnel signé le 22/10/2026** (texte, numéro, critères, entrée en vigueur) à chercher
  dès publication (uemoa.int, BO ; 27/12 : BO n° 126 toujours le dernier, n° 127-128 en 404, `les-actes` sans acte 2026 sur le pacte ; 27/12 soir : liste `bulletins-officiels-de-l-union` finit toujours au n° 126, 3e trimestre 2025) ; texte de la « révision des critères » évoquée par l'annexe 02/2022 ; ~~RSM juin 2026~~ lu le
  25/12 (avis du Conseil des ministres du 03/04/2025 sur le projet de pacte ; cinq indicateurs suivis sans norme ;
  uemoa.int joignable avec `curl -k`, certificat en défaut) ; AA 01/2015 à recouper avec le BO de 2015 (absent de la liste
  `uemoa.int/bulletins-officiels-de-l-union` le 25/12, qui commence plus tard). BO n° 124-126 (2025) : pas de
  « pacte de convergence » dans la couche texte, mais n° 126 en partie scanné (14 Ko de texte) : non concluant. 25/12 : BO n° 126
  toujours le dernier en ligne ; note de cadrage macroéconomique (oct. 2026, veille de la signature) lue : ne cite
  pas le nouvel acte, compte des pays « respectant » les indicateurs et invoque le règlement 10/2007 (masse
  critique à quatre critères de premier rang) : mise en garde ajoutée à la note. Reports aux guides **SN, CI, ML** :
  dater tout critère de convergence (pacte suspendu 2020 → nouvel acte : pas de « non-respect ») ; ratio masse
  salariale / recettes fiscales postérieur à 2022 non comparable aux séries antérieures sans le dire.
- ~~`BASES` Sénégal A_17~~ fait 25/12 (PR #10, 0.5.1) : depuis 2022-07-29, taux 2000+ = volumes ANSD base
  2014 (identiques à 4 décimales jusqu'en 2021) ; 1960-1998 révisé, origine non documentée.

- Fait 24/12 soir : mentions `socle_uemoa` du socle corrigées par public-policy-guides/core#76 (docs et
  commentaires seuls ; CI verte, fusionnée par cette session faute de réponse de la session core, prévenue).
  Non touchés exprès : CHANGELOG, notes historiques, `migrer.py`.
- 24/12 soir, décision de l'utilisateur : **lien `~/projets/socle-uemoa` supprimé** après correction de ses
  usages : sources-afrique-ouest (PR benjello/policy-guides-sources-west-africa#2 : socle.toml, session.sh, agents
  régénérés par ppg-agents, PEP 723 du script dbnomics, note AOF), sauvegarde (`inclusions-A.txt`, 9dcdee7 ; une
  suppression indexée par une autre session y était partie par erreur, restaurée par le commit suivant et remise
  dans l'index), marketplace Claude (`known_marketplaces.json`, vérifiée par `claude plugin marketplace update`),
  cote-divoire `CONSIGNES.md` (#56). Notes historiques et worktrees d'autres sessions non touchés. Restent les
  mentions `socle-socio-fiscal` de sources-afrique-ouest (lien du socle : session core).
- 24/12 soir : `socle.toml` → `../core` (PR #6, CI verte, `ppg-agents --check` 0 écart ; procédure
  `core/docs/notes/renommage/retirer-le-lien.md`). La régénération renomme la marketplace Claude du dépôt en
  `core-uemoa-local` (plugin `core-uemoa`, 0.1.4) : marketplace globale réenregistrée, plugin réinstallé (portée
  locale) dans mali, cote-divoire, senegal et sources-afrique-ouest, dont les `.claude/settings.local.json` (ignorés
  par git, oubliés lors du retrait du lien) pointent désormais vers ce dossier. Leurs entrées `socle-socio-fiscal`
  restent à faire par chaque guide (§ « Dans chaque guide » de la même note).

## Reports antérieurs (README)

- ~~Commun régional non encore versé ici : TEC CEDEAO, directives UEMOA TVA~~ : notes `tec-uemoa-cedeao.md`
  et `tva-uemoa.md` (25/12).
- ~~Table `BASES` : anciennes bases CI (1996 ?), ML (1997 ?), SN (1999 ?) à confirmer~~ : vérifiées le 25/12/2026
  (DGBF annexe 3 DPBEP 2023-2025 p. 39 ; INSTAT révision 2015-2016 p. 7 ; ANSD synthèse PRCN p. 7, copie Internet
  Archive 2023-03-13), libellés sans « ? » en 0.6.0. Report à **sources-afrique-ouest** (noté dans son `backlog-stats.md`,
  benjello/policy-guides-sources-west-africa#6) : ~~régénérer `corpus/bceao/dbnomics/eden-dbnomics-ci-ml-millesimes.csv`~~
  fait le 25/12 (voir Décisions prises, point 3).
- ~~Fonction « millésimes → snapshots du cache par base »~~ faite (0.5.0).

## Lacunes

- Disponibilité de `ppg-core-uemoa` sur PyPI non vérifiée (sans objet tant que la source est git).
- 25/12 : `sauvegarde` (reste une mention historique dans son backlog), mémoires et skills de `~/.pi` et
  `~/.claude` : balayés, plus aucun usage de `socle-uemoa`.

- **Comptes nationaux longs** (26/12, `docs/notes/comptes-nationaux-longs.md` § 6) : outils au socle (core #185
  `ppg-undata-sna`, #186 `ppg-splice`) ; UNdata 1.1-1.2 capturés pour SN, CI et ML ; banc d'essai du Mali : raccord
  = INSTAT sur 1990-2023. Restes (ralentis par la priorité outils et nettoyage) : séries SN et CI, emplois et
  volumes, pont ML 1970-1980. 26/12 après-midi (relance de l'auteur) : tables 2.1, 2.2, 2.4, 2.5 et 4.5
  capturées pour SN, CI, ML (200 pages, `ppg-capture --local-list` ; pas de 4.5 pour le Mali) ; pont CI 2001-2004 :
  l'ancienne base 1996 d'EDEN couvre 1996-2015 sans trou, mais la BDSM et EDEN 2025 donnent deux rétropolations
  base 2015 qui diffèrent de 6 à 15 % (note § 6, relais cote-divoire). Restes : contrôles des branches et du S13
  contre les TOFE. Table 1.3 capturée pour SN et CI le 26/12 (41 pages).

- **Contrôles de nettoyage du 26/12** (liste `cote-divoire/docs/notes/consignes-controles.md`) :
  - tests : 29 réussis ;
  - backlog : aucun renvoi par numéro de ligne ; 14 dates futures (27 à 29/12) écrites le 25/12 d'après `git blame`,
    corrigées en 25/12 ; les « 31/12/2019 » restants sont des dates juridiques ;
  - liens des notes : 37 URL, aucune cassée (les 404 apparents venaient de l'extraction : URL avec apostrophe ou
    parenthèse) ;
  - branches : 10 locales et 14 distantes déjà fusionnées, supprimées ;
  - catalogue, intégrité et cohérence des caches : sans objet ici (paquet sans corpus) ; fait pour le dépôt de
    sources (west-africa #12) ;
  - statuts « annonce » : un seul (mention AUDITIA de directives fiscales révisées en 2025, `tva-uemoa.md`), relu
    sans changement.
- **UNdata table 1.2** : lecteur corrigé (core #198 : correspondance par en-tête, plus de `c=`). Recapture des
  48 pages avec écrasement (Q84 a, accord de l'auteur), par `ppg-undata-sna fetch --refresh`. Résultat : SN 986
  lignes, CI 487, ML 853, toutes avec une valeur ; années de base SN 1977, 1987, 1999 et 2014 (séries 20, 30, 100,
  1000). Lignes g102 de `catalogue.csv` mises à jour (URL, SHA256) ; pages inscrites aussi dans `provenance.csv`.
  Correction de senegal : les anciennes pages contenaient sans doute les valeurs (13 cellules) ; c'est le lecteur
  par position qui échouait.
- **ppg-catalog check en relatif** (26/12) : bug corrigé au socle (core#239, fusionnée). Avec un dossier relatif, les chemins
  depuis la racine des notices FAOLEX n'étaient pas reconnus.
- **Règle Q83 a** (SHA256SUMS) : 26/12, 31 SHA256SUMS de west-africa supprimés (accord de l'auteur par data-guard).
  Chaque empreinte avait été vérifiée dans un catalogue (0 manquante). Trois sont gardés, ceux des dossiers parents
  `corpus/cogneau`, `corpus/cote_ivoire` et `corpus/mali`, dont des sous-dossiers ont encore des constats
  (FAOLEX, absents). À supprimer quand `ppg-catalog check` sera propre pour eux.
- **ppg-sanity** (core #200), lancé le 26/12 avec `--no-network` : 0 erreur, 0 avertissement ; une information (aucune
  entrée du manifeste de données pour ce dépôt, normal pour un paquet régional). `build/` ignoré par git.
- **Reçus de roadmap, à faire sans urgence** (dépôts openfisca-ceq-afrique-ouest et openfisca-ceq, porteur à
  confirmer) :
  - ~~dossier de configuration openfisca-data-manager 7.8 (Q67 b)~~ : fait pour openfisca-ceq-afrique-ouest
    (#53, fusionnée : module `config_directory`, ordre de DM 7.8, ancien dossier en repli, 5 lecteurs) et pour
    openfisca-ceq (#123, fusionnée avec `--admin` : relecture requise, CI verte ; version 3.0.2 publiée sur PyPI). Report :
    le `uv.lock` d'openfisca-ceq-afrique-ouest est encore en 3.0.x antérieure (sa contrainte `>=3.0,<4` admet la
    3.0.2) ;
  - ~~openfisca-mali 3.2.1~~ : suite complète d'openfisca-ceq-afrique-ouest (master ccdfd89) passée en local le 26/12
    avec les données (CEQ 3.0.2, mali 3.2.1, extras dev, app, senegal, mali, cote-d-ivoire ; plafond 14 Go) :
    158 réussis, 29 ignorés (fichiers TaxIneq EMOP, ENV, ESPS absents ; labs `public_policy_lab_mali` et
    `_cote_divoire` non installés). Les tests EHCVM 2021 du Mali tournent et passent.

- **west-africa** (consigne roadmap, core#227) : `scripts/couche_texte.py` remplacé par `ppg-text-layer` (west-africa
  #14, fusionnée ; sortie identique sur un PDF test). Les mentions de `couche_texte.py` dans les notes datées restent.

- **0.8.0** (27/12, proposition de mali) : module `undata_pib` (séries UNdata anciennes brutes par base, contrôles
  déclarés `Egalite` et identité PIB = P.3 + P.5 + P.6 − P.7, PIB de normalisation par période Q87 a) ; paramètres mali et
  senegal rejoués : sorties identiques octet par octet aux scripts des guides. Montée des guides : à leur session (relais du 27/12) ;
  paramètres : `docs/notes/undata-pib.md`.
- **0.7.0** (26/12, demande de mali) : `figures.nominal_gdp_long(..., eden_from=, eden_cut_reason=)` coupe EDEN avant
  une année (défaut : aucune coupe, SN et CI inchangés). Contrôles des branches UNdata 2.x faits (note § 6 :
  SCN 1993 et 2008 justes, SCN 1968 faux par branche). S13 (4.5) contre les TOFE fait le 26/12 (note § 6) : impôts à 10 % près, D.1 = 1,3-1,5 × salaires TOFE, **B.9 du S13
  SN sans rapport stable avec le solde global** (0,33 à 1,49) : partiellement expliqué (comptable-national : audit de la Cour des comptes hors cause, TOFE EDEN incohérent après
  2018, périmètre non sourcé ; table de passage introuvable) ; 27/12 : articles IV du FMI lus (CR 17/1, 19/27, 21/18, 22/8) : administration centrale
  budgétaire seulement, GFSM 2001, solde = TOFE EDEN, pas de general government ni de passage (note § 6) ; reports : TOFE
  GFSM 2014 DPEE, base GFS du FMI, CR 23/30 ; 27/12 : TOFE d'après audit (MFB avril 2026, apport senegal) : B.9 à 0,11-0,40 du
  solde ; base 2021 ANSD intègre l'audit mais ne publie pas encore de B.9 du S13 (classeurs du corpus) : à guetter ; relais senegal. 27/12 soir : revu sur ansd.sn les deux classeurs les plus récents (`Tableaux-publication_2014_2025_Base2021_publication_MAJ_1_26-09-2026.xlsx`, SHA256 744a6d66… ; `Tableaux-publication_CN2025_provisoire_MAJ_1_22-09-2026.xlsx`, cd94566a…) : feuilles agrégats, PIB, ressources-emplois, FBCF, échanges ; aucun compte de secteur, S13 ni B.9 (seul P.3 des APU) ; toujours à guetter.
  Pont ML 1970-1980 : sans objet depuis Q87 a (pas de raccord ; séries 10 et 20 montrées côte à côte).

## Informations reçues (roadmap, 26/12)

- **Q26 = e** (auteur) : la chaîne CEQ abandonne le pivot harmonisé Stata pour un injecteur Python par couple
  (enquête, pays) vers les entités du modèle pays. `openfisca-ceq-afrique-ouest` sortira du pivot couple par couple,
  en double voie, en commençant par EHCVM 2021 × Sénégal, après le gabarit marocain (morocco) et après Q23 (labs
  protégés, après le 02/01). ESPS 2011, EMOP 2011 et ENV 2015 restent en réplication figée. Référence :
  `roadmap/docs/notes/ceq-architecture-options-v2.md` § 2 et § 4. Rien à faire ici.
- **Règle « données en amont »** (auteur, précisée) : elle vise les lots de microdonnées d'enquête, pas les séries
  compilées. Avant de choisir un lot : producteur, diffuseurs, versions, fichiers officiels contre détenus, bruts
  contre dérivés ; note `docs/notes/<enquete>-genealogie.md`. core-uemoa ne choisit aucun lot d'enquête (vérifié le
  26/12 : aucune mention d'EHCVM, ESPS, EMOP, ENV ni TaxIneQ dans le dépôt) : rien à signaler.
- **Labs protégés SN, ML, CI** : ils servent les bases harmonisées TaxIneQ (ESPS 2011, EMOP 2011, ENV 2014/15),
  donc des dérivés. Leur généalogie est à documenter côté afrique-ouest quand le chantier des injecteurs arrivera aux
  couples ouest-africains (modèle : `cote-divoire/docs/notes/env-2015-genealogie.md`). Le porteur reste à désigner
  par roadmap (sources-afrique-ouest ou openfisca-ceq-afrique-ouest).
- **Q87 a** (auteur, 26/12), séries longues du PIB, tous pays. (1) Affichage : toutes les séries ensemble, en retenant
  les séries rétropolées (bases officielles et leurs rétropolations), sans raccord ; écarts sur les années communes en
  note (modèle senegal #100) ; EDEN, WDI et WEO en comparaison. (2) Ratios au PIB : normalisation PAR PÉRIODE
  (chaque année prend la base officielle la plus récente qui la couvre), ruptures marquées, aucun coefficient calculé.
  (3) Un relevé documentaire garde le PIB de son propre document. Conséquence ici : `ppg-splice` reste un outil de
  contrôle et ne fournit pas la série de normalisation des guides. Le § 6 de `comptes-nationaux-longs.md` a été
  révisé dans ce sens le 26/12 (§ 6 bis) ; les guides pays intègrent eux-mêmes.
- **cote-divoire (26/12, PR #116, `pib-long-undata-2026-12-26.md`)** : avant 1985, la série EDEN du PIB nominal CI
  (AAASR1015A0BP) est DÉCALÉE dans le temps. EDEN 1975-1984 = SCN 1968 d'UNdata (1.1, série 10) deux ans plus tôt ;
  1972-1973 : un an plus tôt. Le FMI (SM/86/128) confirme UNdata. Le Sénégal avait trouvé EDEN aligné sur la série 20
  en 1970-1978. ~~Report : contrôler le Mali~~ fait le 26/12 (note § 6) : EDEN ML avant 1990 incohérente
  (1967-1970 = UNdata 1970-1973 ; 1982-1984 = copie de 1985-1987 ; 1971-1981 sans correspondance), identique dans
  19 millésimes ; relais à la session mali. Autres constats CI : UNdata 1000 = base 2015 ;
  la rétropolation officielle 1996-2014 est un coefficient constant de 1,3823 ; WEO avant 1990 ≈ SCN 1968 × 1,382 ;
  aucun chevauchement entre les segments UNdata.
- **Règle commune des modèles** (roadmap, 26/12) : revenus = entrées de l'injecteur ; TVA et accises calculées par
  le cadre CEQ. Aucun modèle ici : rien à faire.
- **OUT-06 Sénégal (confié par roadmap, fait le 26/12)** : cas d'usage dans openfisca-ceq-afrique-ouest #54
  (`docs/notes/cas-usage-out06-senegal-2021.md`). La chaîne EHCVM 2021 → CEQ marche en local ; chiffres provisoires.
  Reports, tous côté openfisca-ceq-afrique-ouest : (a) revenus construits à partir de la dépense (règle de l'auteur
  du 25/12, appliquée par roadmap ; « TaxIneq exige-t-il le revenu ? » à la réunion du 07/01) ;
  transferts publics ; colonnes `A_DECIDER` ; accises ; cibles 2021 ; classement par `ehcvm_welfare` non branché ;
  tests sur données hors CI. Fait le 26/12 après-midi :
  - option `revenus_depuis_depense` et correctif de `incidence_table` (openfisca-ceq-afrique-ouest #55) ;
  - pensions après 2013 (openfisca-senegal #152, 0.29.18 publiée) ;
  - senegal et deploy prévenus, compte rendu envoyé à roadmap.
  Cible de recoupement (roadmap, 26/12) — fait le 26/12 : § 5 de la note OUT-06 (openfisca-ceq-afrique-ouest #56) : analyse d'incidence CEQ de la DGPPE avec la Banque mondiale sur
  l'EHCVM 2018-19, papier de recherche AFD n° 338 (28/01/2025),
  https://www.afd.fr/en/research-projects/fiscal-incidence-analysis. À comparer à la reprise d'OUT-06 : ordres de
  grandeur, taux effectifs de TVA, informalité, traitement des pensions.

## Décisions prises

- 26/12, décision de l'utilisateur (recommandations retenues) :
  1. **Forme du commun régional** : **B** maintenant (note sourcée, comme `tec-uemoa-cedeao.md` ; les guides
     recopient les étapes en citant la note) ; **A** (YAML de dispositifs régionaux dans
     `ppg_core_uemoa/data/dispositifs/`, inclusion par `socle.dispositif`) quand un 4e pays UEMOA arrive ou que
     les copies divergent. Rien à coder d'ici là.
  2. **`sources-afrique-ouest` sur 0.5.x** : fait 26/12. La dépendance PEP 723 du script dbnomics est un chemin
     éditable vers ce dépôt (aucune version à monter). `corpus/bceao/dbnomics/eden-dbnomics-sn.csv` (tableaux
     3, 17, 2) régénéré : seule la colonne `base` change (clés et valeurs identiques ; tableaux 3 et 17 :
     « non identifiée » → base 2014 / série révisée en 2022 / ancienne série raccordée).
     `eden-dbnomics-sn-millesimes.csv` (tableaux 2, 5) non concerné. Noté dans son `backlog-stats.md`
     (benjello/policy-guides-sources-west-africa#4, fusionnée). Neuf fichiers d'agents/`opencode.json` non
     commités d'une autre session y sont restés intacts (commités le 25/12 : #7, chemins d'agents).
  3. **Corpus `eden-dbnomics-ci-ml-millesimes.csv`** (option A retenue par l'utilisateur, 25/12) : régénéré par la
     chaîne (`dbnomics_bceao_extraire.py --tidy --tableau 3,17,2 --pays CI,ML --tous-millesimes`, cache local).
     Lignes communes : seule la colonne `base` change (18 950 libellés sans « ? »). S'y ajoutent 16 112 lignes TOFE
     (tableau 2) de 4 millésimes entrés dans le cache depuis (73 267 → 89 379 lignes). SHA256SUMS à jour. Noté
     dans son `backlog-stats.md` (benjello/policy-guides-sources-west-africa#8, fusionnée), avec un report :
     `rsesm_textes.py` verra ces millésimes TOFE à sa prochaine exécution.

## Décisions attendues

- ~~**Q-SHA**~~ **tranchée A par l'auteur le 27/12, faite** : 36 empreintes revues présentes dans provenance.csv ou
  catalogue.csv, puis les 3 fichiers supprimés (aucun SHA256SUMS ne reste sous `corpus/`) ; west-africa #15 :
  `capturer.sh` renvoie vers `ppg-capture`, `ocde_rsa_extraire.py` n'écrit plus de SHA256SUMS. Rappel de la question :
  supprimer les 3 `SHA256SUMS` restants de west-africa (`corpus/cogneau`,
  `corpus/cote_ivoire`, `corpus/mali` ; 10, 1 et 25 lignes) ? Fait établi le 26/12 : leurs 36 empreintes sont
  toutes dans un `provenance.csv` ou `catalogue.csv` du même dossier ; ils ne couvrent aucun fichier FAOLEX ou NATLEX.
  `ppg-catalog check` en absolu (corrigé pour le relatif par core#239) : 0 non catalogué, 14 absents (2 cogneau,
  12 FAOLEX), 2 216 sans SHA256 (notices FAOLEX/NATLEX, lues seulement, par accord de roadmap).
  - A. Supprimer maintenant : aucune information perdue (empreintes vérifiées) ; règle Q83 a appliquée jusqu'au bout.
    Inconvénient : la condition posée (« check propre ») n'est pas remplie à la lettre.
  - B. Attendre que les notices aient des SHA256 : rien à faire ; mais les notices sont en lecture seule, donc
    l'attente peut être indéfinie.
  - **Recommandation : A** (passe par data-guard, accord de l'auteur). B si l'auteur veut d'abord une colonne sha256
    dans les notices.

- ~~**Q-TEC**~~ **tranchée B par l'auteur (Q122 b, relayée par roadmap le 27/12), faite** : PDF capturé par ppg-capture
  (`corpus/uemoa/tec/`, provenance.csv, SHA256 38d25ba2…be475). **Extraction reportée** (à faire au besoin d'une
  chaîne) : une extraction d'essai, lancée avant réception de Q122 b sur un « je suis tes recos », est conservée sur la
  branche `tec-2022` de west-africa (737bdc2, poussée, sans PR : scripts d'extraction, sondage, tests, fiche
  `docs/chaines/tec-uemoa.md`) ; ses CSV restent sous `corpus/uemoa/tec/` (supprimés, Q127 a). Résultats
  versés à la note TEC (6 378 lignes, pas 12 760 ; anomalies de la publication). Rappel de la question :
  capturer dans le corpus west-africa le BO spécial TEC de 2022 (886 p., règlements 02/2022 et
  03/2022 `verifie`, note TEC) et en extraire la liste des ≈ 12 760 lignes NTS avec leurs droits (D.D., R.S., PCS, P.C.)
  en série contrôlée (extracteur-tableaux : décompte par catégorie, sondage de pages, tests figés) ?
  - A. Oui, maintenant : ppg-capture vers `corpus/uemoa/tec/`, puis script `scripts/tec_2022_extraire.py` dans
    west-africa (branche et PR) ; donne aux guides et à la chaîne CEQ le taux de droit de douane par produit, sourcé.
    Inconvénient : écriture sous ~/data (data-guard) ; ≈ 1 h de travail ; il manque les listes 2015-2021 (scannées ou absentes).
  - B. Seulement capturer le PDF (provenance), extraction plus tard, quand une chaîne la demandera.
  - C. Rien : la note suffit, chaque guide lit le BO en ligne.
  - **Recommandation : A**, car c'est la seule liste officielle lisible par machine et elle est stable jusqu'au prochain
    SH (2027). Je choisirais B si aucune chaîne CEQ ne calcule les droits par produit.

- ~~**Q-TEC-CSV**~~ **tranchée A par l'auteur (Q127 a, via roadmap), faite le 27/12** : les 4 CSV supprimés (corpus hors git,
  aucun commit à faire dans west-africa) ; ne restent que le PDF et capture.txt. Rappel : les 4 CSV de l'extraction d'essai (`tec-2022-lignes.csv`, `-listes-reglement03.csv`,
  `-controles.csv`, `-sondage.csv`) sont sous `corpus/uemoa/tec/` de west-africa, non catalogués.
  - A. Les supprimer : le corpus ne garde que le PDF capturé, conforme à Q122 b ; ils se régénèrent en une commande
    depuis la branche `tec-2022`. Inconvénient : suppression sous ~/data (accord requis).
  - B. Les garder tels quels : rien à faire ; mais fichiers dérivés non catalogués, que `ppg-catalog check` peut signaler.
  - **Recommandation : A.** B si une session veut déjà lire les taux par produit avant l'extraction officielle.

Autres : aucune (D1-D4 tranchées, Q63 a ; Q-SHA, Q-TEC et Q-TEC-CSV tranchées le 27/12).
