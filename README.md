# ppg-core-uemoa (paquet `ppg_core_uemoa`, dépôt `public-policy-guides/core-uemoa`)

Couche **régionale UEMOA** des guides de politiques publiques (*Public Policy Guides*). Elle porte ce qui est commun aux pays de
l'Union (Sénégal, Côte d'Ivoire, Mali, et demain Bénin, Burkina Faso, Niger, Togo, Guinée-Bissau)
et propre à leurs institutions régionales (BCEAO), sans rien de national.

## Trois niveaux

| Niveau | Dépôt / paquet | Contenu |
|---|---|---|
| **Socle** (générique) | `ppg-core` / `ppg_core` | tout pays (y compris Tunisie) : cache de séries, plan comptes nationaux conscient des bases, barèmes (unité monétaire fournie par le pays), protocole `ConnecteurSeries`, connecteur DBnomics générique, extraction par fenêtres + cache (`ppg_core.fenetres`), millésimes (`ppg_core.millesimes`), corpus JO, rendu Quarto… |
| **Régional** | `ppg-core-uemoa` / `ppg_core_uemoa` | EDEN (BCEAO) : codes pays, idTab, flux de session ; EDEN → cache ; sondage EDEN par fenêtres ; BCEAO via DBnomics (jeux, codes, exports bruts versionnés, table des bases par pays et millésime) |
| **Pays** | `reperes-socio-fiscaux-<pays>` | registre de sources, catalogue, tableaux utiles, JO, dispositifs, site |

Règle : le socle n'importe jamais `ppg_core_uemoa` ; `ppg_core_uemoa` importe le socle ; un dépôt-pays
UEMOA importe les deux. La Tunisie n'importe que le socle.

## Langue du code

Le code est en anglais (identifiants, docstrings, messages, commandes et options), depuis le
24/12/2026 ; la prose de ce README reste en français, comme la documentation du socle. Restent en
français, parce qu'ils sont lus par le lecteur ou écrits dans des fichiers des dépôts-pays : les
libellés des figures, les identifiants de figures (`#fig-pib-nominal-long`…), les colonnes de
l'export « tidy », les clés stockées dans les caches.

Les anciens noms français (paquet `socle_uemoa`, modules `connecteurs` et `sondage`, fonctions,
constantes, arguments nommés, commandes `socle-uemoa-sonder` et `socle-uemoa-dbnomics`, sous-commandes
et options) ont été **retirés en 0.3.0**, une fois les guides et `sources-afrique-ouest` passés aux
nouveaux noms. Table de correspondance, pour migrer un code resté en arrière :
`docs/notes/renommage/correspondance.csv`.

## Dépendre de ce paquet

La distribution s'appelle `ppg-core-uemoa` (ex-`socle-uemoa`, renommée le 24/12/2026). Dans un
dépôt-pays :

```toml
[project]
dependencies = ["ppg-core-uemoa"]

[tool.uv.sources]
ppg-core-uemoa = { git = "ssh://git@github.com/public-policy-guides/core-uemoa.git", branch = "main" }
```

Un verrou `uv.lock` qui épingle encore `socle-uemoa` à la même URL doit être régénéré : uv refuse
deux noms pour une même source.

## Modules

| Module | Rôle |
|---|---|
| `ppg_core_uemoa.connectors.eden` | connecteur EDEN (edenpub.bceao.int : formulaires à état de session), codes pays (`COUNTRIES`, `series_prefix`), libellés des tableaux (`TABLE_TITLES`), `EdenConnector` (protocole `ppg_core.connecteurs.interface.ConnecteurSeries`, indicateur `"<idTab>:<code>"`) |
| `ppg_core_uemoa.macro` | `extract_series`, `eden_to_cache` (EDEN → snapshot `ppg_core.cache`) |
| `ppg_core_uemoa.probe` | sondage EDEN par fenêtres d'années avec cache par fenêtre (`ppg_core.fenetres`) : contre l'instabilité du serveur ; une fenêtre capturée n'est jamais re-sollicitée. CLI `ppg-uemoa-probe` |
| `ppg_core_uemoa.figures` | `nominal_gdp_long(prefix, country_of)` : figure riche à onglets `#fig-pib-nominal-long` (trois diffuseurs, sans raccord) |
| `ppg_core_uemoa.aof` | finances de la fédération de l'AOF (Cogneau, Dupraz, Mesplé-Somps, JEH 2021 ; openICPSR 133361, CC BY-SA 4.0) : `read`, `structure`, `gaps`, `structure_figure`, `aof_finances(country_of)` (figure à onglets `#fig-aof-recettes-coloniales`, une par page) ; CSV empaqueté `data/aof-cogneau.csv` construit par `scripts/build_aof_cogneau.py`. Extra `quarto` requis |
| `ppg_core_uemoa.dbnomics_bceao` | BCEAO via DBnomics : `connector(idtab)` (API, dernière version, connecteur générique du socle), exports bruts versionnés (`list_vintages`, `download_vintage` avec cache par millésime, `read_raw_export`, `series_by_vintage`), table `BASES` / `base_of`, `snapshots_by_base` / `write_snapshots_by_base` (millésimes → un instantané `ppg_core.cache` par segment de base), `breaks` (matrice millésime × année), `tidy` / `write_tidy` (export multi-tableaux avec base par segment), `write_sha256sums` |
| `ppg_core_uemoa.dbnomics_cli` | CLI `ppg-uemoa-dbnomics -c CACHE {vintages,download,breaks,tidy}` (cf. ci-dessous) |

### Ce qu'EDEN est, et n'est pas

- Le serveur est **instable** : la même requête rend tantôt les données, tantôt un tableau vide ou
  une erreur. D'où les reprises du connecteur et le cache par fenêtre du sondage. Depuis le
  2026-12-03, `edenpub.bceao.int` répond 404 (à surveiller) : DBnomics est alors la voie de repli.
- Les **codes de série sont constants** et une requête 1960 → dernière année rend tout
  l'historique, **dans la base courante**. Découper par années ne révèle aucun changement de base.
- Les **changements de base se lisent entre millésimes** : DBnomics versionne chaque export EDEN
  (un commit = un millésime). `series_by_vintage` + `ppg_core.millesimes.comparer` font apparaître
  la plage rebasée (révision en bloc, gros écart de niveau) et le point de raccord.

```python
from ppg_core import millesimes
from ppg_core_uemoa import dbnomics_bceao as db

for m in db.list_vintages("3"):                            # réseau (git.nomics.world)
    db.download_vintage("3", m["date"], m["sha"], "corpus/bceao/dbnomics")
ms = db.series_by_vintage("corpus/bceao/dbnomics", "3", "CI")   # hors réseau
for r in millesimes.comparer(ms):
    print(r.avant, "->", r.apres, r.revisees, f"{r.ecart_max_rel:.0%}")
```

### CLI `ppg-uemoa-dbnomics`

```bash
ppg-uemoa-dbnomics -c corpus/bceao/dbnomics/source-data vintages -t 3          # réseau
ppg-uemoa-dbnomics -c … download -t 3,17,2 --annual                             # ou --commits sha,sha
ppg-uemoa-dbnomics -c … breaks -t 3 -p CI,ML [--code SR1015A0BP]                # hors réseau
ppg-uemoa-dbnomics -c … tidy -t 3,17,2 -p CI,ML [--all-vintages] -o x.csv       # hors réseau
```

## Développement

```bash
uv run --extra dev pytest -q        # hors réseau (fixtures HTML / exports bruts / transport simulé)
uv run --extra dev ruff check src tests
```

`pyproject.toml` tire le socle par git (`ppg-core`, `branch = "main"`, figé dans `uv.lock`) ;
après un push du socle : `uv lock --upgrade-package ppg-core`. Pour développer contre un socle
local : `uv run --with-editable ../socle-socio-fiscal …`.

Historique : `socle.macro` et `socle.connecteurs.eden` ont été déplacés ici le 2026-12-04 (bascule
des trois dépôts UEMOA faite) ; passage du socle à `ppg_core` le 24/12/2026 ; code de cette couche
en anglais le même jour (plan : `docs/notes/plan-migration-org-ppg.md`).

## Reports

- Commun régional, TVA et accises : `docs/notes/tva-uemoa.md` (02/98, 02/2009, 06/2002, 03/2009, 01/2017 lues ;
  annexe de la 06/2002 et 03/98 d'origine non lues).
- Commun régional, agrégat recettes fiscales de la surveillance multilatérale (décision 01/2022) :
  `docs/notes/recettes-fiscales-uemoa.md`. Pacte de convergence (AA 01/2015, suspension du 27/04/2020, nouvel acte
  signé le 22/10/2026 non publié) et agrégat masse salariale (décision 02/2022) : `docs/notes/pacte-convergence-uemoa.md`.
- Table `BASES` : anciennes bases CI 1996, ML 1997, SN 1999 (SCN 1993) vérifiées le 25/12/2026 (DGBF, INSTAT,
  ANSD ; libellés sans « ? » depuis 0.6.0) ; Sénégal (ajouté en 0.4.0) : origine de la révision 1990-1998 du PIB
  nominal (millésime 2022-05-06) non documentée, origine de la révision 1960-1998 du PIB à prix constants
  (A_17, millésime 2022-07-29 ; 2000+ = volumes ANSD base 2014), base 2021 de l'ANSD pas encore dans EDEN ; table à
  tenir à jour quand un nouveau millésime apparaît.
- Commun régional, TEC : textes repérés dans `docs/notes/tec-uemoa-cedeao.md` (textes primaires
  lus en partie) ; forme du commun régional : note sourcée (décision du 26/12).
