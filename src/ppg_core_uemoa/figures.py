"""Figures shared by the WAEMU country repositories.

`nominal_gdp_long`: "long-run view" of nominal GDP — three publishers side by side, **not
spliced** (BCEAO EDEN cut into base segments, World Bank WDI, IMF WEO), log scale, with the
Sources tab taken from the repository's `catalog.yml`. Factored out on 2026-12-05 from the
"national accounts" annexes of the SN, CI and ML repositories, where the code was duplicated.

The repository provides, in `data/seriescache/`:
`<p>-pib-nominal-eden-long.csv` (column `base` = segment), `<p>-pib-nominal-wdi.csv`,
`<p>-pib-nominal-weo.csv`, and in its catalogue the entries `<p>.pib_nominal_{eden_long,wdi,weo}`
(file names and catalogue ids belong to the repositories: kept as they are).

Labels, captions and the reading note are read by the reader: they stay in French.

Usage in a `.qmd` (cell `output: asis`):

    from ppg_core_uemoa.figures import nominal_gdp_long
    Markdown(nominal_gdp_long("ml", "du Mali"))
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

READING_NOTE = ("Échelle logarithmique. Les traits bleus sont les segments de la série BCEAO, "
                "séparés par un pointillé vertical à chaque rupture de base ; ils ne sont pas reliés. "
                "Les écarts entre diffuseurs viennent de bases et de raccords différents.")
SNAPSHOT = re.compile(r"^Snapshot \S+\.csv\.\s*")
SERIES = (("eden", "eden-long", "eden_long"), ("wdi", "wdi", "wdi"), ("weo", "weo", "weo"))


def _read(cache: Path, prefix: str, suffix: str) -> list[dict]:
    with (cache / f"{prefix}-pib-nominal-{suffix}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def long_table(eden: list[dict], wdi: list[dict], weo: list[dict]) -> tuple[str, int, int]:
    """Markdown table year by year ("–" if missing); also returns the first and last year."""
    by_year: dict[int, dict] = {}
    for name, rows in (("eden", eden), ("wdi", wdi), ("weo", weo)):
        for r in rows:
            d = by_year.setdefault(int(r["periode"]), {})
            d[name] = float(r["valeur"])
            if name == "eden":
                d["segment"] = r["base"]

    def f(d: dict, k: str) -> str:
        return f"{d[k]:,.0f}".replace(",", " ") if k in d else "–"

    body = "\n".join(f"| {a} | {f(d, 'eden')} | {d.get('segment', '–')} | {f(d, 'wdi')} | {f(d, 'weo')} |"
                     for a, d in sorted(by_year.items()))
    header = "| Année | BCEAO EDEN | Segment EDEN | Banque mondiale | FMI WEO |\n|---|---|---|---|---|\n"
    return header + body, min(by_year), max(by_year)


def long_data(eden: list[dict], wdi: list[dict], weo: list[dict]):
    """The three publishers year by year (empty cell if missing): the Data tab and the
    downloadable figdata of the rich figure (French column names: reader-facing)."""
    import pandas as pd

    by_year: dict[int, dict] = {}
    for name, rows in (("BCEAO EDEN", eden), ("Banque mondiale", wdi), ("FMI WEO", weo)):
        for r in rows:
            d = by_year.setdefault(int(r["periode"]), {})
            d[name] = round(float(r["valeur"]), 1)
            if name == "BCEAO EDEN":
                d["Segment EDEN"] = r["base"]
    columns = ["BCEAO EDEN", "Segment EDEN", "Banque mondiale", "FMI WEO"]
    return pd.DataFrame([{"Année": a, **{c: d.get(c) for c in columns}}
                         for a, d in sorted(by_year.items())])


def catalogue_sources(catalogue: Path, prefix: str) -> str:
    """Sources tab: title, sources and caveats of the three catalogue entries ("Snapshot …" prefix trimmed)."""
    from ppg_core.serie import charger_catalogue

    cat = {s.id: s for s in charger_catalogue(catalogue)}
    out: list[str] = []
    for _, _, ident in SERIES:
        e = cat[f"{prefix}.pib_nominal_{ident}"]
        out.append(f"**{e.titre}**\n")
        out += [f"- [{x.nom}]({x.url}), consulté le {x.consulte_le}." if x.url else f"- {x.nom}."
                for x in e.sources]
        out += [f"- ⚠️ {SNAPSHOT.sub('', c)}" for c in e.caveats]
        out.append("")
    return "\n".join(out)


def long_figure(eden: list[dict], wdi: list[dict], weo: list[dict]):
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
    for rows, colour, name in ((wdi, "#c55a11", "Banque mondiale (WDI)"),
                               (weo, "#548235", "FMI (WEO avril 2026)")):
        ax.plot([int(r["periode"]) for r in rows], [float(r["valeur"]) for r in rows],
                color=colour, lw=1.2, alpha=0.8, label=name)
    ax.set_yscale("log")
    ax.set_xlabel("Année")
    ax.set_ylabel("PIB nominal (milliards FCFA, échelle log.)")
    ax.grid(True, alpha=0.3, which="both")
    ax.legend(fontsize=8)
    fig.tight_layout()
    return fig


def cut_eden(eden: list[dict], eden_from: int | None) -> list[dict]:
    """EDEN rows from `eden_from` on (all rows if None)."""
    return eden if eden_from is None else [r for r in eden if int(r["periode"]) >= eden_from]


def nominal_gdp_long(prefix: str, country_of: str, root: Path | None = None,
                     eden_from: int | None = None, eden_cut_reason: str = "") -> str:
    """Markdown of the rich tabbed figure `#fig-pib-nominal-long` (slug "pib-nominal-long"):
    exportable table and sourced figdata (`ppg_core.figtools_riche`). The cell carries no
    `#| label: fig-…` (the component numbers the figure).

    `prefix`: "sn", "ci", "ml"; `country_of`: « du Sénégal », « de la Côte d'Ivoire », « du Mali »
    (French, it goes into the caption).

    `eden_from`: first EDEN year shown (None: all). For the Mali, EDEN before 1990 is not a
    coherent series (core-uemoa `docs/notes/comptes-nationaux-longs.md` § 6). `eden_cut_reason`
    (French) is appended to the reading note when the series is cut.
    """
    from ppg_core import quarto

    root = root or quarto.racine()
    cache = root / "data" / "seriescache"
    eden, wdi, weo = (_read(cache, prefix, suffix) for _, suffix, _ in SERIES)
    eden = cut_eden(eden, eden_from)
    note = READING_NOTE
    if eden_from is not None:
        note += f" La série BCEAO n'est montrée qu'à partir de {eden_from}" + (
            f" : {eden_cut_reason}" if eden_cut_reason else ".")
    _table, a0, a1 = long_table(eden, wdi, weo)
    return quarto.figure_tabs(
        long_figure(eden, wdi, weo), long_data(eden, wdi, weo), slug="pib-nominal-long",
        caption=(f"PIB nominal {country_of} selon trois diffuseurs, {a0}-{a1}, en milliards de FCFA "
                 "(séries non raccordées)"),
        sources_md=catalogue_sources(root / "catalog.yml", prefix),
        note_lecture=note,
    )
