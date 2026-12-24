"""Figures communes aux dépôts-pays UEMOA.

`pib_nominal_long` : « vision longue période » du PIB nominal — trois diffuseurs côte à côte, **sans
raccord** (BCEAO EDEN découpée en segments de base, Banque mondiale WDI, FMI WEO), échelle log., avec
l'onglet Sources tiré du `catalog.yml` du dépôt. Factorisée le 2026-12-05 depuis les annexes
« comptes nationaux » des dépôts SN, CI et ML, où le code était dupliqué.

Le dépôt fournit, dans `data/seriescache/` :
`<p>-pib-nominal-eden-long.csv` (colonne `base` = segment), `<p>-pib-nominal-wdi.csv`,
`<p>-pib-nominal-weo.csv`, et au catalogue les entrées `<p>.pib_nominal_{eden_long,wdi,weo}`.

Usage dans un `.qmd` (cellule `output: asis`) :

    from socle_uemoa.figures import pib_nominal_long
    Markdown(pib_nominal_long("ml", "du Mali"))
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

NOTE_LECTURE = ("Échelle logarithmique. Les traits bleus sont les segments de la série BCEAO, "
                "séparés par un pointillé vertical à chaque rupture de base ; ils ne sont pas reliés. "
                "Les écarts entre diffuseurs viennent de bases et de raccords différents.")
SNAPSHOT = re.compile(r"^Snapshot \S+\.csv\.\s*")
SERIES = (("eden", "eden-long", "eden_long"), ("wdi", "wdi", "wdi"), ("weo", "weo", "weo"))


def _lire(cache: Path, prefixe: str, suffixe: str) -> list[dict]:
    with (cache / f"{prefixe}-pib-nominal-{suffixe}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tableau_long(eden: list[dict], wdi: list[dict], weo: list[dict]) -> tuple[str, int, int]:
    """Tableau Markdown année par année (« – » si absent) ; renvoie aussi la première et la dernière année."""
    par: dict[int, dict] = {}
    for nom, lignes in (("eden", eden), ("wdi", wdi), ("weo", weo)):
        for r in lignes:
            d = par.setdefault(int(r["periode"]), {})
            d[nom] = float(r["valeur"])
            if nom == "eden":
                d["segment"] = r["base"]

    def f(d: dict, k: str) -> str:
        return f"{d[k]:,.0f}".replace(",", " ") if k in d else "–"

    corps = "\n".join(f"| {a} | {f(d, 'eden')} | {d.get('segment', '–')} | {f(d, 'wdi')} | {f(d, 'weo')} |"
                      for a, d in sorted(par.items()))
    entete = "| Année | BCEAO EDEN | Segment EDEN | Banque mondiale | FMI WEO |\n|---|---|---|---|---|\n"
    return entete + corps, min(par), max(par)


def donnees_long(eden: list[dict], wdi: list[dict], weo: list[dict]):
    """Les trois diffuseurs année par année (cellule vide si absent) : l'onglet Données et le
    figdata téléchargeable de la figure riche."""
    import pandas as pd

    par: dict[int, dict] = {}
    for nom, lignes in (("BCEAO EDEN", eden), ("Banque mondiale", wdi), ("FMI WEO", weo)):
        for r in lignes:
            d = par.setdefault(int(r["periode"]), {})
            d[nom] = round(float(r["valeur"]), 1)
            if nom == "BCEAO EDEN":
                d["Segment EDEN"] = r["base"]
    colonnes = ["BCEAO EDEN", "Segment EDEN", "Banque mondiale", "FMI WEO"]
    return pd.DataFrame([{"Année": a, **{c: d.get(c) for c in colonnes}}
                         for a, d in sorted(par.items())])


def sources_catalogue(catalogue: Path, prefixe: str) -> str:
    """Onglet Sources : titre, sources et réserves des trois entrées du catalogue (préfixe « Snapshot … » élagué)."""
    from ppg_core.serie import charger_catalogue

    cat = {s.id: s for s in charger_catalogue(catalogue)}
    out: list[str] = []
    for _, _, ident in SERIES:
        e = cat[f"{prefixe}.pib_nominal_{ident}"]
        out.append(f"**{e.titre}**\n")
        out += [f"- [{x.nom}]({x.url}), consulté le {x.consulte_le}." if x.url else f"- {x.nom}."
                for x in e.sources]
        out += [f"- ⚠️ {SNAPSHOT.sub('', c)}" for c in e.caveats]
        out.append("")
    return "\n".join(out)


def figure_long(eden: list[dict], wdi: list[dict], weo: list[dict]):
    import matplotlib.pyplot as plt

    segments: dict[str, list[tuple[int, float]]] = {}
    for r in eden:
        segments.setdefault(r["base"], []).append((int(r["periode"]), float(r["valeur"])))
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    styles = ["-", "--", "-.", ":"]
    for i, (_, pts) in enumerate(segments.items()):
        ax.plot([a for a, _ in pts], [v for _, v in pts], styles[i % 4], color="#1f4e79", lw=2,
                label=f"BCEAO EDEN {pts[0][0]}-{pts[-1][0]}")
        if i:
            ax.axvline(pts[0][0] - 0.5, color="grey", lw=0.8, ls=":")
    for lignes, couleur, nom in ((wdi, "#c55a11", "Banque mondiale (WDI)"),
                                 (weo, "#548235", "FMI (WEO avril 2026)")):
        ax.plot([int(r["periode"]) for r in lignes], [float(r["valeur"]) for r in lignes],
                color=couleur, lw=1.2, alpha=0.8, label=nom)
    ax.set_yscale("log")
    ax.set_xlabel("Année")
    ax.set_ylabel("PIB nominal (milliards FCFA, échelle log.)")
    ax.grid(True, alpha=0.3, which="both")
    ax.legend(fontsize=8)
    fig.tight_layout()
    return fig


def pib_nominal_long(prefixe: str, pays_de: str, racine: Path | None = None) -> str:
    """Markdown de la figure riche à onglets `#fig-pib-nominal-long` (slug « pib-nominal-long ») :
    tableau exportable et figdata sourcé (`socle.figtools_riche`). La cellule ne porte pas de
    `#| label: fig-…` (la figure est numérotée par le composant).

    `prefixe` : « sn », « ci », « ml » ; `pays_de` : « du Sénégal », « de la Côte d'Ivoire », « du Mali ».
    """
    from ppg_core import quarto

    racine = racine or quarto.racine()
    cache = racine / "data" / "seriescache"
    eden, wdi, weo = (_lire(cache, prefixe, suffixe) for _, suffixe, _ in SERIES)
    _table, a0, a1 = tableau_long(eden, wdi, weo)
    return quarto.figure_tabs(
        figure_long(eden, wdi, weo), donnees_long(eden, wdi, weo), slug="pib-nominal-long",
        caption=(f"PIB nominal {pays_de} selon trois diffuseurs, {a0}-{a1}, en milliards de FCFA "
                 "(séries non raccordées)"),
        sources_md=sources_catalogue(racine / "catalog.yml", prefixe),
        note_lecture=NOTE_LECTURE,
    )
