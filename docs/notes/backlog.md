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
- 24/12 soir : `sources-afrique-ouest` (accord de l'utilisateur pour `~/data`) : script
  `dbnomics_bceao_extraire.py` sur `ppg-core-uemoa`, sous-commandes anglaises, `db.NOMINAL_GDP`
  (benjello/policy-guides-sources-west-africa #1) ; sortie `--tidy` identique à l'octet près.
- 24/12 soir : **retrait de la coquille `socle_uemoa` et des alias** (PR #4, 96a945f, version 0.3.0 ; CI verte) ;
  table de correspondance gardée (`docs/notes/renommage/correspondance.csv`). Guides montés à 0.3.0 : mali #7,
  cote-divoire #53, senegal #55 (tests, `ppg-verify-all --no-render`, cellules de figures : sorties inchangées).
  Leçon : `gh pr checks --watch` lancé juste après la création de la PR répond « no checks » et laisse fusionner
  avant la CI (arrivé sur #4, CI verte a posteriori) : attendre ~20 s avant de surveiller.

## À faire (sans décision)

- **EN ATTENTE R3 de ppg-core — Dossier local** `~/projets/core-uemoa` + lien depuis `~/projets/socle-uemoa`, avec l'étape R3 de ppg-core ;
  puis `socles`/`voisins` des 3 `socle.toml`, marketplace Claude (`~/.claude/plugins/known_marketplaces.json`),
  paquet pi.
- **EN ATTENTE session core — Socle** (WalkyTalky wt_pkx3v7d6cji6, non lu au 24/12 soir ; défaut : à la fin de son chantier) : mentions de `socle_uemoa` dans `src/ppg_core/__init__.py`,
  `src/ppg_core/fenetres.py`, `connecteurs/{__init__,dbnomics,interface}.py`, `millesimes.py`, `README.md`, `docs/demarrer-un-pays.md`, `docs/notes/cadrage-renommage/consommateurs.csv`.

## Reports antérieurs (README)

- Commun régional non encore versé ici : TEC CEDEAO, directives UEMOA TVA (backlog du socle).
- Table `BASES` : Sénégal non analysé ; anciennes bases CI (1996 ?) et ML (1997 ?) à confirmer.
- Pas encore de fonction « millésimes → snapshots du cache par base ».

## Lacunes

- Disponibilité de `ppg-core-uemoa` sur PyPI non vérifiée (sans objet tant que la source est git).
- `sauvegarde` (2 mentions de socle-uemoa) non examiné.
- Mémoires et skills de `~/.pi`, `~/.claude` qui citent `socle-uemoa` : non balayés.
