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
- 24/12 soir : **dossier local** déplacé en `~/projets/public-policy-guides/core-uemoa` (cible de l'utilisateur),
  lien `~/projets/socle-uemoa` → ce dossier (même geste que le socle, `~/projets/socle-socio-fiscal` → `core`).
  `socle.toml` des 3 guides : `socles`/`voisins` = `../core`, `../core-uemoa` ; agents régénérés (mali #8,
  cote-divoire #54, senegal #56 ; `ppg-agents --check` 0, `ppg-session start` trouve les deux,
  `ppg-verify-all --no-render` OK sur main après `uv sync --all-extras`). Leçon : dans un worktree neuf,
  `uv run` sans extras fait échouer `ppg-verify-all` (ModuleNotFoundError) : `uv sync --all-extras` d'abord, et
  ne pas enchaîner la fusion sans contrôler le BILAN.

## À faire (sans décision)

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

- Commun régional non encore versé ici : TEC CEDEAO, directives UEMOA TVA (backlog du socle).
- Table `BASES` : Sénégal non analysé ; anciennes bases CI (1996 ?) et ML (1997 ?) à confirmer.
- Pas encore de fonction « millésimes → snapshots du cache par base ».

## Lacunes

- Disponibilité de `ppg-core-uemoa` sur PyPI non vérifiée (sans objet tant que la source est git).
- `sauvegarde` (2 mentions de socle-uemoa) non examiné.
- Mémoires et skills de `~/.pi`, `~/.claude` qui citent `socle-uemoa` : non balayés.
