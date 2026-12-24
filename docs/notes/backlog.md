# Backlog — socle-uemoa (`ppg_core_uemoa`)

Mis à jour le 24/12/2026. Plan de la migration : `plan-migration-org-ppg.md` (section « État »).

## Décisions attendues de l'utilisateur

1. **Transfert GitHub** `benjello/socle-uemoa` → `public-policy-guides/core-uemoa` (geste de l'utilisateur,
   comme pour le core). Commande : `gh api repos/benjello/socle-uemoa/transfer -f new_owner=public-policy-guides
   -f new_name=core-uemoa`, puis `git remote set-url origin git@github.com:public-policy-guides/core-uemoa.git`.
   GitHub redirige les anciennes URL : les `[tool.uv.sources]` des guides continuent de marcher.
   Options : (a) **transférer maintenant (recommandé)** : indépendant du reste, réversible ; (b) attendre le
   transfert du core (R3) pour tout faire d'un coup. Ce qui ferait préférer (b) : vouloir une seule fenêtre de
   changement d'URL pour les guides.

## À faire (sans décision)

- **Après la fin du chantier ppg-core dans les guides** (exception de la session core, voir l'`AGENTS.md` du
  socle) : distribution `ppg-core-uemoa` (pyproject), puis une PR par guide UEMOA (mali, senegal, cote-divoire) :
  dépendance et source, imports `socle_uemoa` → `ppg_core_uemoa` et anciens noms → nouveaux
  (`docs/notes/renommage/correspondance.csv`), mentions de provenance (`catalog.yml`, `pivots.lock.yml`,
  `registre.yml`, `pays.py`), agents régénérés ; tests, golden, recette. Attention : uv refuse une source dont le
  nom de distribution change ; il faut aussi régénérer le verrou si une entrée ancienne épingle la même URL
  (constaté sur un clone de senegal le 24/12).
- `sources-afrique-ouest/scripts/dbnomics_bceao_extraire.py` : passer aux sous-commandes et options anglaises
  (`vintages`, `download`, `breaks` ; `--all-vintages`) et à `db.NOMINAL_GDP`.
- **Retrait** de la coquille `socle_uemoa`, des alias de `_legacy.py` et des commandes `socle-uemoa-*` quand
  `git grep -E 'socle_uemoa|socle-uemoa-'` rend 0 dans les guides et les dépôts de données (notes datées exclues).
- **Dossier local** `~/projets/core-uemoa` + lien depuis `~/projets/socle-uemoa`, avec l'étape R3 de ppg-core ;
  puis `socles`/`voisins` des 3 `socle.toml`, marketplace Claude (`~/.claude/plugins/known_marketplaces.json`),
  paquet pi.
- **Socle** (quand sa session aura fini) : mentions de `socle_uemoa` dans `src/ppg_core/__init__.py`,
  `src/ppg_core/fenetres.py`, `docs/demarrer-un-pays.md`, `docs/notes/cadrage-renommage/consommateurs.csv`.

## Reports antérieurs (README)

- Commun régional non encore versé ici : TEC CEDEAO, directives UEMOA TVA (backlog du socle).
- Table `BASES` : Sénégal non analysé ; anciennes bases CI (1996 ?) et ML (1997 ?) à confirmer.
- Pas encore de fonction « millésimes → snapshots du cache par base ».

## Lacunes

- Disponibilité de `ppg-core-uemoa` sur PyPI non vérifiée (sans objet tant que la source est git).
- `sauvegarde` (2 mentions de socle-uemoa) non examiné.
- Mémoires et skills de `~/.pi`, `~/.claude` qui citent `socle-uemoa` : non balayés.
