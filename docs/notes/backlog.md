# Backlog — socle-uemoa (`ppg_core_uemoa`)

Mis à jour le 24/12/2026 (soir). Plan de la migration : `plan-migration-org-ppg.md` (section « État »).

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

## À faire (sans décision)

- **EN ATTENTE (accord : écriture dans `~/data`)** `sources-afrique-ouest/scripts/dbnomics_bceao_extraire.py`
  (`~/projets/sources-afrique-ouest` → `~/data/policy-guides-sources/west-africa`) : dépendance
  `ppg-core-uemoa`, import `ppg_core_uemoa`, passer aux sous-commandes et options anglaises
  (`vintages`, `download`, `breaks` ; `--all-vintages`) et à `db.NOMINAL_GDP`.
- **Retrait** de la coquille `socle_uemoa`, des alias de `_legacy.py` et des commandes `socle-uemoa-*` quand
  `git grep -E 'socle_uemoa|socle-uemoa-'` rend 0 dans les guides et les dépôts de données (notes datées exclues).
  État du 24/12 soir : 0 dans les 3 guides ; restent le script de `sources-afrique-ouest` (seul usage réel) et des
  commentaires du socle.
- **Dossier local** `~/projets/core-uemoa` + lien depuis `~/projets/socle-uemoa`, avec l'étape R3 de ppg-core ;
  puis `socles`/`voisins` des 3 `socle.toml`, marketplace Claude (`~/.claude/plugins/known_marketplaces.json`),
  paquet pi.
- **Socle** (quand sa session aura fini ; question posée par WalkyTalky, sans réponse au 24/12 soir) : mentions de `socle_uemoa` dans `src/ppg_core/__init__.py`,
  `src/ppg_core/fenetres.py`, `connecteurs/{__init__,dbnomics,interface}.py`, `millesimes.py`, `README.md`, `docs/demarrer-un-pays.md`, `docs/notes/cadrage-renommage/consommateurs.csv`.

## Reports antérieurs (README)

- Commun régional non encore versé ici : TEC CEDEAO, directives UEMOA TVA (backlog du socle).
- Table `BASES` : Sénégal non analysé ; anciennes bases CI (1996 ?) et ML (1997 ?) à confirmer.
- Pas encore de fonction « millésimes → snapshots du cache par base ».

## Lacunes

- Disponibilité de `ppg-core-uemoa` sur PyPI non vérifiée (sans objet tant que la source est git).
- `sauvegarde` (2 mentions de socle-uemoa) non examiné.
- Mémoires et skills de `~/.pi`, `~/.claude` qui citent `socle-uemoa` : non balayés.
