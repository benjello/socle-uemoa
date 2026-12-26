# `ppg_core_uemoa.undata_pib` : paramètres des guides (27/12/2026)

Module commun (0.8.0) issu des scripts `scripts/undata_pib.py` de mali et senegal (proposition de mali du 26/12).
Les deux jeux de paramètres ci-dessous ont été rejoués le 27/12 sur le corpus UNdata
(`west-africa/corpus/<pays>/undata`) : sorties **identiques octet par octet** à celles des scripts des guides
(séries brutes, contrôles, PIB de normalisation). La montée de chaque guide se fait à sa session.

Usage dans un guide :

```python
from ppg_core_uemoa.undata_pib import run
res = run(PAYS, DEFAUT, CACHE, CONTROLES)   # res.tables[101], res.gaps, res.normalisation
```

Paramètres (avec `from ppg_core_uemoa.undata_pib import Pays, Egalite, TOLERANCE as T`) :

```python
ML = Pays(466, "ml", {"10": "SCN 1968", "20": "SCN 1968", "100": "SCN 1993", "1000": "SCN 2008"},
  {"10": ("ml-pib-nominal-undata-scn68-s10", "SCN 1968, année de base non indiquée (série UNdata 10)"),
   "20": ("ml-pib-nominal-undata-scn68-s20", "SCN 1968, base 1987 (série UNdata 20)"),
   "100": ("ml-pib-nominal-undata-scn93", "SCN 1993, base 1997 (série UNdata 100)")},
  "UNdata, National Accounts Official Country Data, table 1.1, Mali, série {s} ({sna}), capture du 2026-12-22",
  equalities=(Egalite("serie 1000 = INSTAT base 2015", "1000", "ml-pib-nominal",
                      tolerance=lambda y, r: T if y <= 2023 else 0.005 * r),
              Egalite("serie 100 = EDEN ancienne base", "100", "ml-pib-nominal-eden-long",
                      years=lambda y: y <= 2013, tolerance=lambda y, r: max(T, 0.001 * r))),
  normalisation=(("ml-pib-nominal", "2015"), ("ml-pib-nominal-undata-scn93", "1997"),
                 ("ml-pib-nominal-undata-scn68-s20", "1987"), ("ml-pib-nominal-undata-scn68-s10", "SCN 1968")))
SN = Pays(686, "sn", {"20": "SCN 1968", "30": "SCN 1968", "100": "SCN 1993", "1000": "SCN 2008"},
  {"20": ("sn-pib-nominal-undata-scn68-s20", "SCN 1968, base 1977 (série UNdata 20)"),
   "30": ("sn-pib-nominal-undata-scn68-s30", "SCN 1968, base 1987 (série UNdata 30)"),
   "100": ("sn-pib-nominal-undata-scn93", "SCN 1993, base 1999 (série UNdata 100)")},
  "UNdata, National Accounts Official Country Data, table 1.1, Sénégal, série {s} ({sna}), capture du 2026-12-26",
  volume={"20": ("sn-pib-volume-undata-scn68-s20", "SCN 1968, prix de 1977 (série UNdata 20)"),
   "30": ("sn-pib-volume-undata-scn68-s30", "SCN 1968, prix de 1987 (série UNdata 30)"),
   "100": ("sn-pib-volume-undata-scn93", "SCN 1993, prix de 1999 (série UNdata 100)")},
  source_volume="UNdata, National Accounts Official Country Data, table 1.2, Sénégal, série {s} ({sna}), capture du 2026-12-26",
  equalities=(Egalite("serie 1000 = ANSD base 2014", "1000", "sn-pib-nominal"),
              Egalite("volume serie 1000 = ANSD base 2014", "1000", "sn-pib-volume", group=102,
                      tolerance=lambda y, r: T if y < 2022 else max(T, 0.0002 * r)),
              *(Egalite("SCN 1968 face a EDEN avant 1990", s, "sn-pib-nominal-eden-long",
                        years=lambda y: y < 1990, tolerance=lambda y, r: max(T, 0.01 * r)) for s in ("20", "30"))),
  normalisation=(("sn-pib-nominal-base2021", "2021"), ("sn-pib-nominal", "2014"),
                 ("sn-pib-nominal-undata-scn93", "1999"), ("sn-pib-nominal-undata-scn68-s30", "1987"),
                 ("sn-pib-nominal-undata-scn68-s20", "1977")))
```
