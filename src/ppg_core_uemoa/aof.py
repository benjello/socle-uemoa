"""Public finances of French West Africa (AOF federation), 1905-1967, from Cogneau et al.

Written once, called by the SN, CI and ML repos. The AOF is a federation: never a country
figure. Values per head in 1937 PPP francs (as read); shares and tax/GDP ratio are computed.
No nominal amount is published (monetary unit after 1945 not established).

    from ppg_core_uemoa.aof import aof_finances
    Markdown(aof_finances("du Sénégal"))

Data: `data/aof-cogneau.csv`, built by `scripts/build_aof_cogneau.py` (its column names,
`annee, variable, unite, valeur, code_source`, are those of the packaged file: kept).
Labels, captions and the reading note are reader-facing: French.
"""

from __future__ import annotations

import csv
from pathlib import Path

from . import _legacy

DATA = Path(__file__).parent / "data" / "aof-cogneau.csv"
SLUG = "aof-recettes-coloniales"
LAST_DETAIL_YEAR = 1958          # fiscal detail is empty after this year
COMPONENTS = {"head_taxes": "Impôts de capitation",
              "external_trade_taxes": "Taxes sur le commerce extérieur",
              "intermediate_taxes": "Taxes intermédiaires",
              "modern_taxes": "Taxes « modernes »"}
COLORS = ("#7f6000", "#1f4e79", "#548235", "#c55a11")
TOTAL = "tax_revenue"
GDP = "gdp"
SUM_TOLERANCE = 0.005            # relative: sum of components vs total (stored in single precision)
CITATION = ("Cogneau, D., Dupraz, Y. et Mesplé-Somps, S. (2021), « Fiscal Capacity and Dualism in "
            "Colonial States: The French Empire 1830-1962 », *Journal of Economic History* 81(2).")
DATASET = ("Données : openICPSR, projet 133361 (« FrEmpirePubFin »), licence CC BY-SA 4.0 "
           "accordée par D. Cogneau le 2026-12-08.")
READING_NOTE = (
    "Il s'agit de la fédération de l'AOF, pas du pays. Valeurs par tête, en francs de 1937 en "
    "parité de pouvoir d'achat (lues dans la source). Les parts et le rapport recettes "
    "fiscales/PIB sont calculés à partir de ces valeurs. Les années sont espacées de trois ans "
    "(points) ; les aires les relient. Le détail fiscal s'arrête en 1958."
)


def read(path: Path | None = None) -> dict[int, dict[str, float]]:
    """`{year: {variable: value}}` from the packaged CSV (`code_source` under `_code_source`)."""
    path = path or DATA
    if not path.exists():
        raise FileNotFoundError(f"{path} missing: run scripts/build_aof_cogneau.py --xlsx …")
    out: dict[int, dict[str, float]] = {}
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = out.setdefault(int(r["annee"]), {})
            d[r["variable"]] = float(r["valeur"])
            if r["code_source"]:
                d["_code_source"] = float(r["code_source"])
    return out


def structure(path: Path | None = None):
    """DataFrame by year ≤ 1958 with the four components: values, shares of tax revenue,
    unallocated remainder (`remainder`, total − sum) and tax revenue / GDP (`gdp_ratio`,
    fraction)."""
    import pandas as pd

    rows = []
    for year, d in sorted(read(path).items()):
        if year > LAST_DETAIL_YEAR or TOTAL not in d or any(c not in d for c in COMPONENTS):
            continue
        total = d[TOTAL]
        parts_sum = sum(d[c] for c in COMPONENTS)
        row = {"year": year, TOTAL: total, **{c: d[c] for c in COMPONENTS},
               "sum": parts_sum, "remainder": total - parts_sum,
               "relative_remainder": (total - parts_sum) / total}
        row.update({f"share_{c}": d[c] / total for c in COMPONENTS})
        row["gdp_ratio"] = total / d[GDP] if d.get(GDP) else float("nan")
        rows.append(row)
    return pd.DataFrame(rows)


def gaps(df=None) -> list[int]:
    """Years where components differ from the total by more than the tolerance (1958 is known)."""
    df = structure() if df is None else df
    return [int(a) for a, r in zip(df["year"], df["relative_remainder"]) if abs(r) > SUM_TOLERANCE]


MAX_STEP = 3  # regular step of the series (years); a longer gap breaks the lines


def structure_figure(df=None):
    """Two panels: stacked areas of the four components (1937 PPP F per head), and tax revenue/GDP."""
    import matplotlib.pyplot as plt

    df = structure() if df is None else df
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(7.5, 6.5), sharex=True,
                                 gridspec_kw={"height_ratios": [2, 1]})
    # Wartime gap (no observation between 1940 and 1946): one segment per side, never joined.
    seg = (df["year"].diff() > MAX_STEP).cumsum()
    for i, (_, part) in enumerate(df.groupby(seg)):
        ax.stackplot(part["year"], *[part[c] for c in COMPONENTS], colors=COLORS, alpha=0.85,
                     labels=list(COMPONENTS.values()) if i == 0 else ["_"] * len(COMPONENTS))
        bx.plot(part["year"], part["gdp_ratio"] * 100, "o-", color="#1f4e79", lw=1.5, ms=3)
    top = df[list(COMPONENTS)].sum(axis=1)
    ax.plot(df["year"], top, "o", color="black", ms=3)
    ax.set_ylabel("F 1937 PPA par habitant")
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(True, alpha=0.3)
    bx.set_ylabel("Recettes fiscales / PIB (%)")
    bx.set_xlabel("Année")
    bx.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def data_table(df=None):
    """Table for the data tab (French column names: reader-facing)."""
    df = structure() if df is None else df
    out = {"Année": df["year"], "Recettes fiscales (F 1937 PPA/hab.)": df[TOTAL].round(2)}
    for c, lib in COMPONENTS.items():
        out[f"{lib} (F 1937 PPA/hab.)"] = df[c].round(2)
    for c, lib in COMPONENTS.items():
        out[f"Part : {lib} (%)"] = (df[f"share_{c}"] * 100).round(1)
    out["Reste non ventilé (%)"] = (df["relative_remainder"] * 100).round(1)
    out["Recettes fiscales / PIB (%)"] = (df["gdp_ratio"] * 100).round(1)
    import pandas as pd
    return pd.DataFrame(out)


def aof_finances(country_of: str, root: Path | None = None) -> str:
    """Markdown of the rich tabbed figure `#fig-aof-recettes-coloniales`.

    `root` is unused (kept for symmetry with `figures.nominal_gdp_long`).
    `country_of`: « du Sénégal », « de la Côte d'Ivoire », « du Mali » (context of the caption:
    the series is the federation's, not the country's)."""
    from ppg_core import quarto

    df = structure()
    a0, a1 = int(df["year"].min()), int(df["year"].max())
    return quarto.figure_tabs(
        structure_figure(df), data_table(df), slug=SLUG,
        caption=(f"Recettes fiscales de l'AOF (fédération, dont le territoire {country_of} faisait "
                 f"partie), {a0}-{a1} : structure par tête et rapport au PIB"),
        sources_md=f"- {CITATION}\n- {DATASET}\n",
        note_lecture=READING_NOTE,
    )


__getattr__ = _legacy.getattr_for(__name__)
