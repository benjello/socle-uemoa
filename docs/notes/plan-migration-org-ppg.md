# Plan — migrer `socle-uemoa` dans l'organisation `public-policy-guides` et passer le code en anglais (24/12/2026)

Statut (24/12, après-midi) : **recommandations du § 6 adoptées par l'utilisateur** (« je suis tes
recommandations ») ; étapes 2 et 3 faites sur la branche `english-code` (voir « État » à la fin) ;
transfert GitHub et dossier local en attente (gestes de l'utilisateur, calés sur ppg-core).

## 1. Faits établis (vérifiés le 24/12)

- **« org ppg » = `github.com/public-policy-guides`** (12 dépôts : 9 guides et le portail, `relations`, `sauvegarde`).
  Le compte GitHub `ppg` appartient à un tiers sans rapport.
- **ppg-core n'est pas encore migré** : dépôt `benjello/socle-socio-fiscal` (**privé**), paquet `socle`, distribution
  `socle-socio-fiscal`. Faits : étapes 1 à 3 du cadrage (commandes `ppg-*`, sous-commandes et options en anglais,
  alias `socle-*` avec avertissement actif depuis le 24/12). Restent : étape 4 (paquet `ppg_core`), 5 (dépôt
  `public-policy-guides/core`, dossier local), 6 (retrait des alias). Source :
  `socle-socio-fiscal/docs/notes/cadrage-renommage-anglais.md`.
- **Règle de langue de ppg-core** (`AGENTS.md` du socle, révision du 20/12) : interface en anglais ; code *nouveau*
  en anglais (identifiants, docstrings, commentaires, messages) ; l'existant reste en français tant qu'il n'est pas
  réécrit ; pas de renommage en masse ; un nom importé par un guide garde un alias. Restent en français : prose des
  `docs/`, noms et consignes des agents, clés de manifestes et de `socle.toml`, contenus des guides.
  → La demande (« tout ce qui a trait au code ») **va plus loin que ppg-core** (qui n'a traduit que l'interface).
  Ici c'est bon marché : ~1 150 lignes de `src`, ~340 de tests, 81 noms publics, 3 consommateurs.
- **Le cadrage du socle a déjà nommé la couche régionale** (§ 6) : `ppg-core-uemoa`, commandes `ppg-uemoa-*`.
- **socle-uemoa aujourd'hui** : `benjello/socle-uemoa` (public), 9 commits, `main` = `origin/main`, propre ; pas de
  CI, pas de `docs/`. Code mixte : `aof.py` est déjà en anglais (constantes, docstrings) ; le reste en français.
  Commandes `socle-uemoa-sonder`, `socle-uemoa-dbnomics` (sous-commandes `millesimes`, `telecharger`, `ruptures`,
  `tidy` ; options `--annuel`, `--tous-millesimes`, `--debut`, `--fin`, `--pays`, `--tableau`, `--dossier`,
  `--sortie`, `--rapport`, `--pas`, `--commits`…). Agent `juriste` (hérite du socle). Marques « généré par
  socle-agents » non migrées (relevé du socle, 24/12).
- **Consommateurs** (hors notes) : `senegal`, `mali`, `cote-divoire` (+ 2 mentions dans `sauvegarde`).
  - `pyproject.toml` : dépendance `socle-uemoa`, source `ssh://git@github.com/benjello/socle-uemoa.git` ;
  - `socle.toml` : `socles`/`voisins = "../../socle-uemoa"` (chemin local : `~/projets/socle-uemoa`) ;
  - code : `from socle_uemoa.figures import pib_nominal_long` (3), `from socle_uemoa.connecteurs import eden`
    (`eden.extraire_pays`, `eden.contient_donnees`, `eden.PAYS` : senegal), `socle_uemoa.aof.finances_aof`
    (cote-divoire), `socle_uemoa.dbnomics_bceao.connecteur` (cité en provenance dans `catalog.yml`, 3) ;
  - agents engendrés (`.claude/`, `.opencode/`, `.pi/agents/juriste.md`) qui citent `../../socle-uemoa`.
- **Hors dépôts** : `~/.claude/plugins/known_marketplaces.json` (`socle-uemoa-local` → chemin du dossier) ;
  `package.json` (paquet pi).

## 2. Périmètre de la traduction

**Passe en anglais** (tout ce qui est code) :

- noms de paquet, modules et sous-paquets (`connecteurs/` → `connectors/`, `sondage.py` → `probe.py`,
  `donnees/` → `data/`), fonctions, classes (`ConnecteurEden` → `EdenConnector`), constantes, paramètres, variables ;
- docstrings, commentaires, messages des commandes et des exceptions ;
- commandes, sous-commandes et options (anciennes conservées en alias, comme à l'étape 3 du socle) ;
- tests (noms de fichiers, fonctions, fixtures), script `construire_aof_cogneau.py` → `build_aof_cogneau.py` ;
- descriptions de `pyproject.toml`, `package.json`, `plugin.json` (dépôt public de l'organisation, dont les
  descriptions sont en anglais) ; exemples de code du README.

**Reste tel quel** (contrats de données et contenus, même garde-fou que le § 3 du cadrage) :

- **libellés lus par le lecteur** (titres de figures, onglets, `NOTE_LECTURE`, notes de source) : langue du volume ;
- **identifiants de figures** (`#fig-pib-nominal-long`, `#fig-aof-recettes-coloniales`) : renvois croisés des guides ;
- **colonnes produites** (`COLONNES_TIDY` : `pays`, `annee`, `valeur`, `millesime_eden`…) et **arborescences de
  cache** (`chemin_millesime`) : fichiers déjà écrits dans les guides (décision D4) ;
- clés de catalogue des guides (`famille: pib_nominal_long`), clés de `socle.toml` ;
- agent `juriste` (nom et consignes en français, règle du socle) ; prose du README (décision D5) ;
- dépendance au socle : `socle-socio-fiscal` / `import socle` jusqu'à l'étape 4 de ppg-core.

## 3. Étapes

| # | Contenu | Validation | Dépôts |
|---|---|---|---|
| 0 | Préalables : aucune autre session sur uemoa/senegal/mali/cote-divoire ; table de correspondance `docs/notes/renommage/correspondance.csv` (ancien, nouveau, type, usages chez les consommateurs) relue | relecture (D3) | uemoa |
| 1 | **Transfert GitHub** `benjello/socle-uemoa` → `public-policy-guides/core-uemoa` (`gh api repos/benjello/socle-uemoa/transfer -f new_owner=public-policy-guides -f new_name=core-uemoa`), `git remote set-url`, description et sujets en anglais | redirection : `uv lock` d'un guide passe encore avec l'ancienne URL ; clone neuf | uemoa |
| 2 | **Code en anglais** (branche `english-code`, worktree, une PR) : `git mv` des modules ; paquet `ppg_core_uemoa` ; **coquille `socle_uemoa`** qui ré-exporte et mappe les anciens noms (`__getattr__` de module, `DeprecationWarning` sous `PPG_WARN_LEGACY` comme le socle) ; distribution `ppg-core-uemoa` ; commandes `ppg-uemoa-probe`, `ppg-uemoa-dbnomics` + alias `socle-uemoa-*` ; sous-commandes/options anglaises (`vintages`, `download`, `breaks`, `tidy` ; `--annual`, `--all-vintages`, `--start`, `--end`, `--country`, `--table`, `--dir`, `--output`, `--report`, `--step`) + alias argparse ; docstrings, messages, tests ; agents régénérés (`ppg-agents --configure .`) | `pytest -q`, `ruff` ; test qui résout chaque ancien nom de la table via la coquille ; sortie `tidy` identique octet pour octet sur les fixtures ; figures identiques (Markdown produit) | uemoa |
| 3 | **CI** : `tests.yml` repris du socle ; accès au socle privé (clé de déploiement ou jeton d'organisation : D6) | CI verte sur la PR | uemoa |
| 4 | **Consommateurs**, une PR chacun (senegal, mali, cote-divoire) : dépendance `ppg-core-uemoa`, source `public-policy-guides/core-uemoa`, `uv lock`, imports et mentions de provenance (`catalog.yml`, `registre.yml`, `pays.py`), agents régénérés | tests du guide, `ppg-assemble --optimize`, `ppg-golden verify` (golden identique), `ppg-acceptance`, CI | 3 guides |
| 5 | **Retrait** de la coquille `socle_uemoa` et des alias `socle-uemoa-*` | `git grep -E 'socle_uemoa\|socle-uemoa-'` = 0 dans les dépôts de l'organisation (notes datées exclues) | uemoa |
| 6 | **Dossier local** `~/projets/socle-uemoa` → nouveau chemin (D2), `socles`/`voisins` des 3 `socle.toml`, marketplace Claude, paquet pi ; à faire **avec l'étape 5 de ppg-core** | `ppg-agents --check` dans les 3 guides ; plugin chargé | uemoa, 3 guides, `~/.claude`, `~/.pi` |
| 7 | Socle : mettre à jour le cadrage (ligne `socle-uemoa`), `consommateurs.csv`, `demarrer-un-pays.md`, backlog | relecture | socle |

Ordre et dépendances : 1 est indépendant et réversible (GitHub redirige) ; 2 avant 4 ; les guides gardent leur
verrou sur l'ancien commit tant que 4 n'est pas fait (uv refuse une source dont le nom de distribution change :
« metadata name does not match », vérifié côté socle le 18/12), donc 2 ne casse rien ; 5 après 4 ; 6 calé sur ppg-core.

Mémoire : seuls les rendus de l'étape 4 sont lourds — un guide à la fois, sous
`systemd-run --user --scope -q -p MemoryMax=14G -p MemorySwapMax=0`.

## 4. Coût estimé

Étape 2 : une session (≈ 81 noms publics, ~150 privés, 5 fichiers de tests). Étape 4 : ~10 lignes de code par guide
plus la régénération et le golden (le rendu domine : ~3 min par guide). Étapes 1, 3, 5, 6, 7 : courtes.

## 5. Risques

- **Contrats de données renommés par mégarde** (colonnes, chemins de cache, slugs de figures) → test d'identité
  des sorties à l'étape 2.
- **Libellés français traduits par erreur** → revue ciblée des chaînes destinées au lecteur (figures, `aof`).
- **CI sans accès au socle privé** → D6 avant l'étape 3.
- **Sessions concurrentes** sur les guides → étape 4 seulement dans une plage libre, sinon noter au backlog du guide.
- **Double renommage** si ppg-core fait son étape 4 (`socle` → `ppg_core`) après : l'import du socle dans uemoa
  changera encore (≈ 15 imports, mécanique, couvert par la coquille `socle` prévue par le cadrage).

## 6. Décisions attendues

**D1 — Noms** (dépôt / distribution / import / commandes).
- **A (recommandée)** : `public-policy-guides/core-uemoa` / `ppg-core-uemoa` / `ppg_core_uemoa` / `ppg-uemoa-*`.
  Suit le cadrage du socle (`ppg-core-uemoa`, `ppg-uemoa-*`) et le futur `public-policy-guides/core` ; import =
  distribution. Inconvénient : import long.
- B : `…/uemoa` / `ppg-uemoa` / `ppg_uemoa` : court ; mais le dépôt se confond avec un guide (les guides portent
  des noms de pays) et rompt le parallèle avec `core`.
- C : sigle anglais `waemu` (WAEMU) : cohérent avec le code anglais ; mais les institutions et les textes
  (UEMOA, BCEAO) sont francophones et les guides concernés sont en français.
  Ce qui ferait changer : un public anglophone visé pour cette couche → C.

**D2 — Dossier local.**
- **Recommandé : attendre l'étape 5 de ppg-core** et déplacer les deux ensemble (une seule reprise des chemins
  `socles`/`voisins`, des agents et des plugins) ; nouveau chemin à choisir alors avec celui du core.
- Alternative : renommer tout de suite (`~/projets/core-uemoa`) : nom cohérent plus tôt, mais deux passes sur les
  `socle.toml` et agents des guides.

**D3 — Profondeur de la traduction.**
- **(a) recommandée : tout le code** (identifiants, docstrings, commentaires, messages), conforme à la demande ; coût
  faible ici et pas de renommage ultérieur.
- (b) comme ppg-core : interface seule (paquet, commandes, options) et anglais au fil de l'eau : moins de diff,
  mais code mixte durable (déjà le cas avec `aof.py`).

**D4 — Colonnes `tidy` et chemins de cache.**
- **Garder (recommandé)** : ce sont des données déjà écrites ; même règle que les clés de manifestes du socle.
- Traduire avec option de compatibilité : homogène, mais oblige à régénérer les fichiers des guides et à les
  relire.

**D5 — README.**
- **Garder la prose en français, exemples en anglais (recommandé)** : comme ppg-core (« la documentation interne
  reste en français »).
- Tout en anglais : le dépôt devient public dans une organisation dont la vitrine est anglaise ; ce qui ferait
  changer : un contributeur non francophone.

**D6 — Accès de la CI au socle privé.**
- **Clé de déploiement en lecture sur le socle + secret dans `core-uemoa` (recommandé)** : portée minimale.
- Jeton d'organisation : sert aussi aux guides, mais portée large. Ou attendre que le core soit public.

**D7 — Visibilité de `core-uemoa`.**
- **Public (recommandé)** : l'est déjà, aucun secret, les guides qui l'importent sont publics.
- Privé : aligné sur le core (privé), mais les CI des guides publics devraient alors y accéder.

**Transfert GitHub (étape 1)** : hors des autorisations permanentes (ce n'est ni un commit, ni un push, ni une PR) :
à confirmer avec D1.

## Reports et lacunes

- Disponibilité de `ppg-core-uemoa` sur PyPI non vérifiée (sans objet tant que la dépendance est une source git).
- `sauvegarde` (2 mentions) non examiné.
- Les mémoires et skills de `~/.pi` et `~/.claude` peuvent citer `socle-uemoa` : à balayer à l'étape 6.

## État (24/12, après-midi)

Contexte : la session ppg-core a fusionné le même jour son commit sur ce dépôt (ac550db : dépendance
`ppg-core`, imports `socle` → `ppg_core`) ; son étape 4 est faite dans le socle (paquet `ppg_core`,
distribution `ppg-core`, coquille `socle`, alias `socle-*` retirés). Elle a l'accord d'écrire dans les guides
et dans ce dépôt pour son chantier ; message de coordination envoyé (WalkyTalky, 24/12).

Fait sur `english-code` (partie de ac550db) :

- paquet **`ppg_core_uemoa`** ; modules `connectors/` (ex-`connecteurs/`), `probe.py` (ex-`sondage.py`),
  `data/` (ex-`donnees/`) ; script `build_aof_cogneau.py` ;
- identifiants, docstrings, commentaires, messages en anglais ; libellés lus par le lecteur, slugs de figures,
  colonnes `tidy`, clés stockées dans les caches de fenêtres, colonnes du CSV AOF empaqueté : inchangés ;
- commandes `ppg-uemoa-probe`, `ppg-uemoa-dbnomics` ; sous-commandes `vintages`, `download`, `breaks`, `tidy` ;
  options anglaises ; anciens noms en alias (commandes, sous-commandes, options) ;
- coquille **`socle_uemoa`** (chercheur `sys.meta_path`, un seul module en mémoire) ; anciens noms de
  fonctions et constantes par `__getattr__` de module, arguments nommés renommés à la volée,
  `DeprecationWarning` seulement si `PPG_WARN_LEGACY=1` (un avertissement par défaut s'imprimerait dans les
  pages rendues : les guides appellent ces noms depuis des cellules Quarto) ; table unique `src/ppg_core_uemoa/_legacy.py`, rendue dans
  `docs/notes/renommage/correspondance.csv` (test de synchronisation) ;
- **nom de distribution inchangé** (`socle-uemoa`) : les guides n'ont rien à changer, et un `uv lock
  --upgrade-package socle-uemoa` de leur côté prend cette version sans erreur de nom ;
- validation : 36 tests (dont `test_legacy.py` qui rejoue les appels relevés dans senegal, mali, cote-divoire,
  sources-afrique-ouest) ; ruff ; sorties identiques à l'ancienne version sur les fixtures (parse EDEN,
  `extract_series`, `summarize`, `tidy`, matrice de ruptures, séries par millésime, tableau AOF, Markdown de la
  figure AOF à l'identifiant aléatoire d'itables près) ; essai sur un clone jetable de senegal (dépendance
  `ppg-core`, `ppg-migrate --package`, cette branche en éditable) : 29 tests verts, figure
  `pib_nominal_long` identique (Markdown et PNG) à celle de l'ancienne version ; agents régénérés (`ppg-agents --check` : 0 écart) ;
- CI GitHub ajoutée (`tests.yml`) : clé de déploiement en lecture « CI socle-uemoa (lecture) » sur le socle,
  secret `SOCLE_DEPLOY_KEY` dans `benjello/socle-uemoa` (D6).

Restent :

1. *(fait le 24/12, accord de l'utilisateur)* **Transfert GitHub** `benjello/socle-uemoa` → `public-policy-guides/core-uemoa` : geste de l'utilisateur
   (la note de la session core dit « transfert GitHub : par l'utilisateur, quand demandé »). Commande :
   `gh api repos/benjello/socle-uemoa/transfer -f new_owner=public-policy-guides -f new_name=core-uemoa`.
   Le secret de CI suit le dépôt ; la clé de déploiement est sur le socle, inchangée.
2. *(fait le 24/12 soir : PR #3 ici, mali #6, cote-divoire #52, senegal #52)* **Distribution `ppg-core-uemoa`** et passage des 3 guides UEMOA aux nouveaux noms (dépendance, source,
   imports `ppg_core_uemoa`, mentions de provenance) : après la fin du chantier ppg-core dans les guides, en une
   PR par guide ; ou à confier à la session core pendant son passage (à lui proposer).
3. *(fait le 24/12 soir : PR #4, 0.3.0 ; sources-afrique-ouest #1 ; guides montés)* **Retrait** de la coquille et des alias quand `git grep -E 'socle_uemoa|socle-uemoa-'` rend 0 dans les guides
   et `sources-afrique-ouest` (qui appelle le CLI avec les sous-commandes françaises).
   Au 24/12 soir : guides à 0 ; bloqué par `sources-afrique-ouest` (dans `~/data`, accord requis) et des
   commentaires du socle (session core).
4. *(fait le 24/12 soir, cible `~/projets/public-policy-guides/core-uemoa`)* **Dossier local** `~/projets/core-uemoa` + lien depuis `~/projets/socle-uemoa`, avec l'étape R3 de ppg-core.
