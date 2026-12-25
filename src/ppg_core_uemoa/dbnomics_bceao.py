"""BCEAO via DBnomics: current EDEN series (API) and historical vintages (raw exports).

This module holds what is **specific to the BCEAO**; the generic part is in ppg-core
(`ppg_core.connecteurs.dbnomics` for the API, `ppg_core.millesimes` to compare vintages).

Two accesses:

1. **DBnomics API** (latest version): provider `BCEAO`, one dataset per EDEN table (`DATASETS`),
   series code = country prefix + variable code (`AAASR1015A0BP` = nominal GDP, Côte d'Ivoire).
   → `connector(idtab)` returns a `ppg_core.connecteurs.dbnomics.ConnecteurDBnomics`.

2. **Versioned raw exports** (vintages): the DBnomics fetcher harvests EDEN (1960 → last year in
   one go) and versions every export in the git repository
   `dbnomics-source-data/bceao-source-data` (git.nomics.world). **Each commit = one EDEN
   vintage.** That is where base changes can be read: EDEN replaces the series with the new base
   (backcast over part of the history, silently spliced onto the old one before).
   → `list_vintages`, `download_vintage` (cache per vintage, never downloaded twice),
   `read_raw_export`, `series_by_vintage` (to pass to `ppg_core.millesimes.comparer`).

`BASES` / `base_of`: table of base segments by country and vintage, established by comparing
vintages (analysis of 2026-12-04, repository `sources-afrique-ouest`,
`docs/notes/backlog-stats.md`; Senegal added on 2026-12-25 against the ANSD base 2014 edition).
The "old" base years (CI 1996, ML 1997, SN 1999, all SNA 1993) are not written in EDEN; they were
checked on 2026-12-25 in national sources: CI, DGBF, annex 3 of the DPBEP 2023-2025, PDF p. 39
("Rebasage 2015 (ancienne base1996)"); ML, INSTAT, "Révision des comptes nationaux 2015-2016",
PDF p. 7 ("l'année de base élaborée selon le SCN 93 date de 1997"); SN, ANSD, "Synthèse des
résultats du PRCN", PDF p. 7 (2014 "doit remplacer la base 1999"). An entry may be restricted to some tables (`tables`):
Senegal's GDP at current prices (A_3) and at constant prices (A_17) were not rebased in the
same vintage.

Segment labels, units and `source` strings end up in the published tables: they stay in French,
as do the column names of the tidy export (`TIDY_COLUMNS`, a data contract).
"""

from __future__ import annotations

import re
import warnings
from pathlib import Path
from urllib.parse import quote

import httpx
from ppg_core.connecteurs.dbnomics import ConnecteurDBnomics

from .connectors import eden

PROVIDER = "BCEAO"

# EDEN idTab -> DBnomics dataset code (checked on api.db.nomics.world/v22/datasets/BCEAO,
# 2026-12-04: titles identical to eden.TABLE_TITLES).
DATASETS = {
    "2": "TOFE",
    "3": "PIBN",
    "5": "IHPC",
    "15": "BDP5",
    "17": "PIBC",
    "18": "BDP6",
    "30": "TC_A",
    "38": "DPE",
    "39": "IMECO",
    "46": "PEG",
}

# Useful variable codes (without country prefix).
NOMINAL_GDP = "SR1015A0BP"

# Git repository of the raw exports (vintages).
SOURCE_DATA_API = ("https://git.nomics.world/api/v4/projects/"
                   "dbnomics-source-data%2Fbceao-source-data")
SOURCE_DATA_WEB = "https://git.nomics.world/dbnomics-source-data/bceao-source-data/-/blob"
FILES = {
    "2": "A_2_TABLEAU_DES_OPERATIONS_FINANCIERES_DE_L'ETAT.csv",
    "3": "A_3_PIB_ET_SES_EMPLOIS_EN_VALEUR_NOMINALE.csv",
    "5": "A_5_INDICE_DES_PRIX_A_LA_CONSOMMATION_ANNUEL.csv",
    "17": "A_17_PIB_ET_SES_EMPLOIS_A_PRIX_CONSTANT.csv",
    "39": "A_39_PRINCIPAUX_INDICATEURS_MACROECONOMIQUES.csv",
}
# Tables whose base segments are known (national accounts); for the others, the `base` column of
# the tidy export takes the label in NO_BASE (or "sans objet").
TABLES_WITH_BASE = ("3", "17")
NO_BASE = {"2": "sans objet (TOFE)", "5": "indice (base non écrite dans EDEN)"}
# Years shown by default in the breaks matrix.
BREAK_YEARS = (1985, 1989, 1990, 1995, 1999, 2000, 2005, 2010, 2013, 2014, 2015, 2018, 2020,
               2022, 2023)
UA = "ppg-core-uemoa/0.6 (research)"

# Base segments by country and vintage (commit date, YYYY-MM-DD): (first_year, last_year, label).
# GDP at constant prices (A_17) is NOT at base-year prices ("Base 100 = 2008" on DBnomics): only
# use growth rates within one segment. Labels are published as is (French).
BASES: list[dict] = [
    # Côte d'Ivoire: old base up to the vintage of 2020-03-11; transitional vintage of
    # 2020-08-19; from 2020-10-24, base 2015 backcast to 1990, spliced before.
    {"country": "CI", "start": "0000-00-00", "end": "2020-03-11", "segments": [
        (1960, 1989, "ancienne série (avant 1990, base non documentée)"),
        (1990, 2100, "ancienne base 1996")]},
    {"country": "CI", "start": "2020-03-12", "end": "2020-10-23", "segments": [
        (1960, 2100, "millésime transitoire, non fiable")]},
    {"country": "CI", "start": "2020-10-24", "end": "9999-99-99", "segments": [
        (1960, 1989, "ancienne série raccordée (non rebasée)"), (1990, 2100, "base 2015")]},
    # Mali: old base up to 2025-01-18; from 2025-01-30, base 2015 from 2014 onwards, old series
    # kept up to 2013 without backcasting (jump 2013 -> 2014).
    {"country": "ML", "start": "0000-00-00", "end": "2020-03-11", "segments": [
        (1960, 2100, "ancienne base 1997")]},
    {"country": "ML", "start": "2020-03-12", "end": "2020-10-23", "segments": [
        (1960, 2100, "millésime transitoire, non fiable")]},
    {"country": "ML", "start": "2020-10-24", "end": "2025-01-18", "segments": [
        (1960, 2100, "ancienne base 1997")]},
    {"country": "ML", "start": "2025-01-30", "end": "9999-99-99", "segments": [
        (1960, 2013, "ancienne base raccordée (non rebasée)"), (2014, 2100, "base 2015")]},
    # Senegal, A_3 (current prices): 2014 onwards = ANSD base 2014 in every vintage (2014 =
    # 9 775 Md). Up to 2022-02-19, 1990-2013 = old base spliced before 2014; from 2022-05-06,
    # 1999-2013 = ANSD base 2014 backcast (identical to the ANSD edition 1999-2023), 1990-1998
    # also revised (not in the ANSD edition: origin not documented); 1960-1989 never revised.
    # ANSD base 2021 not yet in EDEN (last DBnomics vintage 2025-03-19): update when it appears.
    {"country": "SN", "tables": ("3",), "start": "0000-00-00", "end": "2020-03-11", "segments": [
        (1960, 1989, "ancienne série (avant 1990, base non documentée)"),
        (1990, 2013, "ancienne base 1999 raccordée"), (2014, 2100, "base 2014")]},
    {"country": "SN", "tables": ("3",), "start": "2020-03-12", "end": "2020-10-23", "segments": [
        (1960, 2100, "millésime transitoire, non fiable")]},
    {"country": "SN", "tables": ("3",), "start": "2020-10-24", "end": "2022-05-05", "segments": [
        (1960, 1989, "ancienne série (avant 1990, base non documentée)"),
        (1990, 2013, "ancienne base 1999 raccordée"), (2014, 2100, "base 2014")]},
    {"country": "SN", "tables": ("3",), "start": "2022-05-06", "end": "9999-99-99", "segments": [
        (1960, 1989, "ancienne série raccordée (non rebasée)"),
        (1990, 1998, "série révisée en 2022 (rétropolation non documentée)"),
        (1999, 2100, "base 2014")]},
    # Senegal, A_17 (constant prices): up to 2022-06-16 the series mixes bases without a proper
    # splice (volume "growth" -47 % in 1990, +191 % in 1991); from 2022-07-29 the whole series
    # 1960-2021 is revised: growth rates 2000 onwards = ANSD base 2014 volumes (edition Dec. 2024,
    # identical to 4 decimals up to 2021), 1960-1998 revised too (origin not documented). Levels
    # are not at 2014 prices: use growth rates only.
    {"country": "SN", "tables": ("17",), "start": "0000-00-00", "end": "2022-07-28", "segments": [
        (1960, 2100, "bases mêlées sans raccord (rupture 1990-1991)")]},
    {"country": "SN", "tables": ("17",), "start": "2022-07-29", "end": "9999-99-99", "segments": [
        (1960, 1998, "série révisée en 2022 (rétropolation non documentée)"),
        (1999, 2100, "base 2014")]},
]


# --- 1. DBnomics API (latest version) ------------------------------------------------------

def series_code(country_iso: str, variable_code: str) -> str:
    """('CI', 'SR1015A0BP') -> 'AAASR1015A0BP'."""
    return eden.series_prefix(country_iso) + variable_code


def connector(idtab: str, *, base: str | None = None,
              client: httpx.Client | None = None) -> ConnecteurDBnomics:
    """DBnomics connector (generic, from ppg-core) for an EDEN table; indicator = series code."""
    if idtab not in DATASETS:
        raise KeyError(f"EDEN table {idtab!r} has no known DBnomics dataset ({sorted(DATASETS)})")
    return ConnecteurDBnomics(PROVIDER, DATASETS[idtab], base=base, client=client,
                              source=f"BCEAO, base EDEN, via DBnomics ({PROVIDER}/{DATASETS[idtab]})")


# --- 2. versioned raw exports (vintages) ---------------------------------------------------

def _client() -> httpx.Client:
    return httpx.Client(timeout=60, headers={"User-Agent": UA}, follow_redirects=True)


def list_vintages(idtab: str, client: httpx.Client | None = None) -> list[dict]:
    """Commits of the source-data repository touching the table's export: [{sha, date}], newest first."""
    c = client or _client()
    res, page = [], 1
    try:
        while True:
            r = c.get(f"{SOURCE_DATA_API}/repository/commits",
                      params={"path": FILES[idtab], "per_page": 100, "page": page})
            r.raise_for_status()
            batch = r.json()
            if not batch:
                break
            res += [{"sha": x["short_id"], "date": x["committed_date"][:10]} for x in batch]
            page += 1
    finally:
        if client is None:
            c.close()
    return res


def vintage_path(directory: str | Path, idtab: str, date: str, sha: str) -> Path:
    return Path(directory) / f"A_{idtab}_{date}_{sha}.csv"


def download_vintage(idtab: str, date: str, sha: str, directory: str | Path,
                     client: httpx.Client | None = None) -> tuple[Path, bool]:
    """Download the raw export of a vintage unless cached. Returns (path, written?).

    A cached vintage is NEVER downloaded again (a git commit is immutable).
    """
    p = vintage_path(directory, idtab, date, sha)
    if p.exists():
        return p, False
    c = client or _client()
    try:
        r = c.get(f"{SOURCE_DATA_API}/repository/files/{quote(FILES[idtab], safe='')}/raw",
                  params={"ref": sha})
        r.raise_for_status()
    finally:
        if client is None:
            c.close()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(r.content)
    return p, True


def vintage_url(idtab: str, sha: str) -> str:
    """Web link (provenance) to the raw export of a vintage."""
    return f"{SOURCE_DATA_WEB}/{sha}/{quote(FILES[idtab])}"


def read_raw_export(text: str) -> list[dict]:
    """Parse a raw EDEN export (`;`, decimal `,`, `-` = empty), one block per country. Pure.

    Returns one row per (code, year): `{code, country, variable, unit, national_source, year,
    value, title}`.
    """
    prefixes = {eden.series_prefix(p): p for p in eden.COUNTRIES}
    title, header, res = "", None, []
    for line in text.splitlines():
        cell = line.split(";")
        if not title and line.strip():
            title = line.strip()
        if cell[0] == "CODE":
            header = cell
            continue
        if header and len(cell) > 7 and cell[0][:3] in prefixes:
            d = dict(zip(header, cell))
            unit = f"{d.get('MAGNITUDE', '').strip()} {d.get('UNITE DE MESURE', '').strip()}"
            for col, val in d.items():
                if re.fullmatch(r"\d{4}", col):
                    v = eden._value(val)
                    if v is not None:
                        res.append({"code": cell[0], "country": prefixes[cell[0][:3]],
                                    "variable": cell[1].strip(), "unit": unit.strip(),
                                    "national_source": d.get("SOURCE", "").strip(),
                                    "year": int(col), "value": v, "title": title})
    return res


def cached_vintages(directory: str | Path, idtab: str) -> list[tuple[str, str, Path]]:
    """[(date, sha, path)] of the cached exports of a table, by increasing date."""
    res = []
    for p in sorted(Path(directory).glob(f"A_{idtab}_*.csv")):
        m = re.fullmatch(rf"A_{idtab}_(\d{{4}}-\d\d-\d\d)_(\w+)\.csv", p.name)
        if m:
            res.append((m.group(1), m.group(2), p))
    return res


def series_by_vintage(directory: str | Path, idtab: str, country_iso: str,
                      variable_code: str = NOMINAL_GDP) -> dict[str, dict[str, float]]:
    """{vintage: {year: value}} of one series across the cached exports (offline).

    Vintage key: `YYYY-MM-DD_<sha>` (chronological order). To pass to
    `ppg_core.millesimes.comparer` / `matrice_md` to reveal rebasings and splices.
    """
    code = series_code(country_iso, variable_code)
    out: dict[str, dict[str, float]] = {}
    for date, sha, p in cached_vintages(directory, idtab):
        text = p.read_bytes().decode("utf-8", errors="replace")
        v = {str(r["year"]): r["value"] for r in read_raw_export(text) if r["code"] == code}
        if v:
            out[f"{date}_{sha}"] = v
    return out


def base_of(country_iso: str, vintage: str, year: int, idtab: str | None = None) -> str:
    """Label of the base segment of an observation (country, vintage YYYY-MM-DD, year).

    An entry restricted to some `tables` only matches when `idtab` is one of them.
    """
    m = vintage[:10]
    for b in BASES:
        if "tables" in b and idtab not in b["tables"]:
            continue
        if b["country"] == country_iso.upper() and b["start"] <= m <= b["end"]:
            for lo, hi, lab in b["segments"]:
                if lo <= year <= hi:
                    return lab
    return "non identifiée"


# --- 3. breaks matrix and tidy export (pure, offline) ----------------------------------------

def breaks(directory: str | Path, idtab: str, country_iso: str, variable_code: str = NOMINAL_GDP,
           years: tuple[int, ...] | list[int] = BREAK_YEARS
           ) -> list[tuple[str, dict[int, float]]]:
    """Vintage × year matrix of an aggregate: [(date, {year: value})], increasing date.

    Only the requested `years` are kept; every cached vintage is listed (empty values if the
    series is missing from it: a visible gap). This is where a base change "jumps out" (level
    changing from one vintage to the next). For the revised ranges, see `series_by_vintage` +
    `ppg_core.millesimes.comparer`.
    """
    wanted = set(years)
    code = series_code(country_iso, variable_code)
    out = []
    for date, _sha, p in cached_vintages(directory, idtab):
        text = p.read_bytes().decode("utf-8", errors="replace")
        series = {r["year"]: r["value"] for r in read_raw_export(text) if r["code"] == code}
        out.append((date, {a: v for a, v in series.items() if a in wanted}))
    return out


def format_breaks(rows: list[tuple[str, dict[int, float]]],
                  years: tuple[int, ...] | list[int] = BREAK_YEARS) -> str:
    """Aligned text of the matrix ("-" if missing)."""
    head = "millesime  " + " ".join(f"{a:>8}" for a in years)
    body = [f"{d} " + " ".join(f"{v[a]:8.0f}" if a in v else f"{'-':>8}" for a in years)
            for d, v in rows]
    return "\n".join([head, *body])


# Column names of the tidy export: a data contract with the country repositories, kept in French.
TIDY_COLUMNS = ("pays", "tableau", "code", "variable", "base", "annee", "valeur", "unite",
                "millesime_eden", "source")


def tidy(directory: str | Path, idtabs: list[str], countries: list[str],
         all_vintages: bool = False) -> list[dict]:
    """Multi-table tidy rows (columns `TIDY_COLUMNS`), base per segment.

    By default the latest cached vintage of each table; `all_vintages`: all of them.
    `source` holds the commit URL. A table without a cached export is skipped (the CLI says so);
    `FileNotFoundError` if none of the tables has an export.
    """
    wanted = {p.upper() for p in countries}
    rows, missing = [], []
    for t in idtabs:
        batches = cached_vintages(directory, t)
        if not batches:
            missing.append(t)
            continue
        for date, sha, p in (batches if all_vintages else batches[-1:]):
            text = p.read_bytes().decode("utf-8", errors="replace")
            for r in read_raw_export(text):
                if r["country"] not in wanted:
                    continue
                base = (base_of(r["country"], date, r["year"], t) if t in TABLES_WITH_BASE
                        else NO_BASE.get(t, "sans objet"))
                rows.append({
                    "pays": r["country"], "tableau": int(t), "code": r["code"],
                    "variable": r["variable"], "base": base, "annee": r["year"],
                    "valeur": r["value"],
                    "unite": r["unit"] or ("indice" if t == "5" else "milliards FCFA"),
                    "millesime_eden": date,
                    "source": f"BCEAO EDEN via DBnomics, {vintage_url(t, sha)}"})
    if missing and len(missing) == len(idtabs):
        raise FileNotFoundError(f"no cached export for {missing} in {directory}")
    if missing:
        warnings.warn(f"tables without a cached export, skipped: {missing}", stacklevel=2)
    return rows


def write_tidy(rows: list[dict], output: str | Path) -> Path:
    """Write the rows as CSV (fixed header `TIDY_COLUMNS`, even when empty)."""
    import csv
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(TIDY_COLUMNS))
        w.writeheader()
        w.writerows(rows)
    return output


# Base labels never turned into a snapshot (no usable base).
UNUSABLE_BASES = ("millésime transitoire, non fiable", "non identifiée")


def _slug(s: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def snapshots_by_base(directory: str | Path, idtab: str, country_iso: str,
                      variable_code: str = NOMINAL_GDP) -> dict[str, list[dict]]:
    """Vintages -> one snapshot per base segment: {base label: rows periode/valeur/base/source}.

    For each base label of `BASES`, the rows come from the **latest** cached vintage in which
    that label appears, restricted to the years of that segment: the current base from the last
    vintage, an abandoned base from the last vintage before the rebasing. Unusable labels
    (`UNUSABLE_BASES`) are skipped. Rows follow the `ppg_core.cache` format. Pure, offline.
    """
    code = series_code(country_iso, variable_code)
    out: dict[str, list[dict]] = {}
    for date, sha, p in reversed(cached_vintages(directory, idtab)):
        text = p.read_bytes().decode("utf-8", errors="replace")
        by_label: dict[str, list[dict]] = {}
        for r in read_raw_export(text):
            if r["code"] != code:
                continue
            lab = base_of(country_iso, date, r["year"], idtab)
            if lab in UNUSABLE_BASES or lab in out:
                continue
            by_label.setdefault(lab, []).append({
                "periode": str(r["year"]), "valeur": r["value"], "base": lab,
                "source": f"BCEAO EDEN via DBnomics, millésime {date}, {vintage_url(idtab, sha)}"})
        for lab, rows in by_label.items():
            out[lab] = sorted(rows, key=lambda x: int(x["periode"]))
    return out


def write_snapshots_by_base(directory: str | Path, idtab: str, country_iso: str, prefix: str,
                            output: str | Path = "data/seriescache",
                            variable_code: str = NOMINAL_GDP) -> list[Path]:
    """Write `snapshots_by_base` with `ppg_core.cache.ecrire`, as `<prefix>-<slug(label)>.csv`."""
    from ppg_core import cache
    return [cache.ecrire(f"{prefix}-{_slug(lab)}", rows, output)
            for lab, rows in snapshots_by_base(directory, idtab, country_iso,
                                               variable_code).items()]


def write_sha256sums(directory: str | Path) -> Path:
    """`SHA256SUMS` of the cached exports (integrity fingerprint of the corpus)."""
    import hashlib
    d = Path(directory)
    lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}"
             for p in sorted(d.glob("A_*.csv"))]
    out = d / "SHA256SUMS"
    out.write_text("\n".join(lines) + "\n")
    return out
