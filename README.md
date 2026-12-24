# socle-uemoa

Couche **régionale UEMOA** des « repères socio-fiscaux ». Elle porte ce qui est commun aux pays de
l'Union (Sénégal, Côte d'Ivoire, Mali, et demain Bénin, Burkina Faso, Niger, Togo, Guinée-Bissau)
et propre à leurs institutions régionales (BCEAO), sans rien de national.

## Trois niveaux

| Niveau | Dépôt / paquet | Contenu |
|---|---|---|
| **Socle** (générique) | `socle-socio-fiscal` / `socle` | tout pays (y compris Tunisie) : cache de séries, plan comptes nationaux conscient des bases, barèmes (unité monétaire fournie par le pays), protocole `ConnecteurSeries`, connecteur DBnomics générique, extraction par fenêtres + cache (`socle.fenetres`), millésimes (`socle.millesimes`), corpus JO, rendu Quarto… |
| **Régional** | `socle-uemoa` / `socle_uemoa` | EDEN (BCEAO) : codes pays, idTab, flux de session ; EDEN → cache ; sondage EDEN par fenêtres ; BCEAO via DBnomics (jeux, codes, exports bruts versionnés, table des bases par pays et millésime) |
| **Pays** | `reperes-socio-fiscaux-<pays>` | registre de sources, catalogue, tableaux utiles, JO, dispositifs, site |

Règle : le socle n'importe jamais `socle_uemoa` ; `socle_uemoa` importe le socle ; un dépôt-pays
UEMOA importe les deux. La Tunisie n'importe que le socle.

## Modules

| Module | Rôle |
|---|---|
| `socle_uemoa.connecteurs.eden` | connecteur EDEN (edenpub.bceao.int : formulaires à état de session), codes pays (`PAYS`, `prefixe_serie`), libellés des tableaux, `ConnecteurEden` (protocole `socle.connecteurs.interface.ConnecteurSeries`, indicateur `"<idTab>:<code>"`) |
| `socle_uemoa.macro` | `extraire_serie`, `eden_vers_cache` (EDEN → snapshot `socle.cache`), à l'identique de l'ancien `socle.macro` |
| `socle_uemoa.sondage` | sondage EDEN par fenêtres d'années avec cache par fenêtre (`socle.fenetres`) : contre l'instabilité du serveur ; une fenêtre capturée n'est jamais re-sollicitée. CLI `socle-uemoa-sonder` |
| `socle_uemoa.aof` | finances de la fédération de l'AOF (Cogneau, Dupraz, Mesplé-Somps, JEH 2021 ; openICPSR 133361, CC BY-SA 4.0) : `lire`, `structure`, `ecarts`, `figure_structure`, `finances_aof(pays_de)` (figure à onglets `#fig-aof-recettes-coloniales`, une par page) ; CSV empaqueté `donnees/aof-cogneau.csv` construit par `scripts/construire_aof_cogneau.py`. Extra `quarto` requis |
| `socle_uemoa.dbnomics_bceao` | BCEAO via DBnomics : `connecteur(idtab)` (API, dernière version, connecteur générique du socle), exports bruts versionnés (`lister_millesimes`, `telecharger_millesime` avec cache par millésime, `lire_export_brut`, `series_par_millesime`), table `BASES` / `base_de`, `ruptures` (matrice millésime × année), `tidy` / `ecrire_tidy` (export multi-tableaux avec base par segment), `ecrire_sha256sums` |
| `socle_uemoa.dbnomics_cli` | CLI `socle-uemoa-dbnomics -c CACHE {millesimes,telecharger,ruptures,tidy}` (cf. ci-dessous) |

### Ce qu'EDEN est, et n'est pas

- Le serveur est **instable** : la même requête rend tantôt les données, tantôt un tableau vide ou
  une erreur. D'où les reprises du connecteur et le cache par fenêtre du sondage. Depuis le
  2026-12-03, `edenpub.bceao.int` répond 404 (à surveiller) : DBnomics est alors la voie de repli.
- Les **codes de série sont constants** et une requête 1960 → dernière année rend tout
  l'historique, **dans la base courante**. Découper par années ne révèle aucun changement de base.
- Les **changements de base se lisent entre millésimes** : DBnomics versionne chaque export EDEN
  (un commit = un millésime). `series_par_millesime` + `socle.millesimes.comparer` font apparaître
  la plage rebasée (révision en bloc, gros écart de niveau) et le point de raccord.

```python
from ppg_core import millesimes
from socle_uemoa import dbnomics_bceao as db

for m in db.lister_millesimes("3"):                       # réseau (git.nomics.world)
    db.telecharger_millesime("3", m["date"], m["sha"], "corpus/bceao/dbnomics")
ms = db.series_par_millesime("corpus/bceao/dbnomics", "3", "CI")   # hors réseau
for r in millesimes.comparer(ms):
    print(r.avant, "->", r.apres, r.revisees, f"{r.ecart_max_rel:.0%}")
```

### CLI `socle-uemoa-dbnomics`

```bash
socle-uemoa-dbnomics -c corpus/bceao/dbnomics/source-data millesimes -t 3     # réseau
socle-uemoa-dbnomics -c … telecharger -t 3,17,2 --annuel                       # ou --commits sha,sha
socle-uemoa-dbnomics -c … ruptures -t 3 -p CI,ML [--code SR1015A0BP]           # hors réseau
socle-uemoa-dbnomics -c … tidy -t 3,17,2 -p CI,ML [--tous-millesimes] -o x.csv # hors réseau
```

## Développement

```bash
uv run --extra dev pytest -q        # hors réseau (fixtures HTML / exports bruts / transport simulé)
uv run --extra dev ruff check src tests
```

`pyproject.toml` tire le socle par git (`branch = "main"`, figé dans `uv.lock`) ; après un push
du socle : `uv lock --upgrade-package socle-socio-fiscal`. Pour développer contre un socle local :
`uv run --with-editable ../socle-socio-fiscal …`.

## Bascule des dépôts-pays

Les dépôts-pays tirent le socle par git ; `socle.macro` et `socle.connecteurs.eden` y restent
**provisoirement**, avec un `DeprecationWarning` pointant ici. Procédure :

1. *(fait le 2026-12-04)* Commiter/pousser `socle-socio-fiscal` ; créer le dépôt `socle-uemoa` (`git init`, remote
   `ssh://git@github.com/benjello/socle-uemoa.git`), passer son `[tool.uv.sources]` à la source
   git du socle, commiter/pousser.
2. Dans chaque dépôt UEMOA (`reperes-socio-fiscaux-senegal`, `-cote-ivoire`, `-mali`) :
   - `pyproject.toml` : ajouter `"socle-uemoa"` aux `dependencies` et, dans `[tool.uv.sources]`,
     `socle-uemoa = { git = "ssh://git@github.com/benjello/socle-uemoa.git", branch = "main" }` ;
   - `uv lock --upgrade-package socle-socio-fiscal && uv sync`.
3. Changer les imports :

   | Fichier | Avant | Après |
   |---|---|---|
   | `reperes_senegal/eden_sn.py` | `from socle.connecteurs import eden` | `from socle_uemoa.connecteurs import eden` |
   | `reperes_senegal/pays.py` | commentaire `socle.connecteurs.eden.PAYS["SN"]` | `socle_uemoa.connecteurs.eden.PAYS["SN"]` (ou dériver `CODE_EDEN = eden.PAYS[ISO]`) |
   | `reperes_cote_ivoire/pays.py` | docstring « cf. socle.connecteurs.eden » | « cf. socle_uemoa.connecteurs.eden » |
   | `tests/test_reperes_senegal.py` | câblage via `reperes_senegal.eden_sn` (ok une fois `eden_sn` basculé) | idem ; ajouter `-W error::DeprecationWarning` pour garantir qu'aucun import déprécié ne subsiste |
   | tout script `from socle import macro` / `socle.macro.eden_vers_cache` | `socle.macro` | `socle_uemoa.macro` |

   Vérifier : `grep -rn "socle.connecteurs.eden\|socle.macro\|from socle import.*macro\|connecteurs import eden" src tests scripts site`.
4. Tests verts dans chaque pays (`uv run pytest -W error::DeprecationWarning`), rendu inchangé.
5. Retirer du socle `socle/macro.py`, `socle/connecteurs/eden.py`, leurs `__getattr__` de
   compatibilité dans `socle/__init__.py` et `socle/connecteurs/__init__.py`, et les tests de shim
   (`tests/test_generique.py::test_modules_uemoa_deprecies`, `test_shims_toujours_fonctionnels`).

Autres impacts pour les pays, indépendants de la bascule :

- `socle.bareme.tranches_markdown` / `figure` n'ont plus de défaut `unite="FCFA"` : passer
  `unite=` ou `config=Config(unite_monetaire="FCFA")`. Les trois appels actuels
  (`site/fr/fiscalite/_impot_revenu.qmd` SN, CI, ML) passent déjà `unite="FCFA"` : rien à changer.
- `plan-macro.yml` : `serie_pib` reste accepté. Le Sénégal, qui a deux PIB en cache
  (`sn-pib-nominal` base 2014, `sn-pib-nominal-base2021`), peut passer à
  `series_pib: {2014: sn-pib-nominal, 2021: sn-pib-nominal-base2021}` (+ `base_pib`) ; les lignes
  de `ratios_prelevements_pib` portent désormais une clé `base`.

## Reports

- Commun régional non encore versé ici : TEC CEDEAO, directives UEMOA TVA (backlog du socle).
- Table `BASES` : Sénégal non analysé ; années des anciennes bases CI (1996 ?) et ML (1997 ?) à
  confirmer par l'ANStat / l'INSTAT ; table à tenir à jour quand un nouveau millésime apparaît.
- Pas encore de fonction « millésimes → snapshots du cache par base » (un CSV par segment de base) :
  à écrire quand la table des bases sera stabilisée.
