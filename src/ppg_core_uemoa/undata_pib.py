"""Old national-accounts GDP series from UNdata (« Official Country Data »), shared by the country guides.

UNdata republishes, series by series, the accounts each statistics office sent to the UN Statistics Division
(table 1.1 = GDP by expenditure at current prices, group 101; table 1.2 = in volume, group 102). Each guide
used to carry the same script (mali and senegal ``scripts/undata_pib.py``); this module holds the generic part,
the guide keeps only its parameters (a :class:`Pays`) and its own extras (e.g. a splice diagnostic).

Pipeline (:func:`run`):

1. **raw series** (:func:`write_series`): one cache file per old UNdata series, each in its own base, never
   spliced (rule Q87 a, 26/12/2026);
2. **controls** (:func:`controls`): declared equalities (series = official base, series = EDEN…) and the
   identity GDP = P.3 + P.5 + P.6 − P.7 for every series and year, one CSV row each, status ``ok``/``ecart``;
3. **normalisation GDP by period** (:func:`normalisation`): each year takes the most recent official base that
   covers it, without coefficient; the ``base`` column carries the break.

Cache files are ``periode,valeur,base,source`` CSVs (the guides' ``data/seriescache`` format); values in
billions of local currency, rounded to 0.1.
"""

from __future__ import annotations

import csv
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path

from ppg_core.undata_sna import tidy

CACHE_FIELDS = ["periode", "valeur", "base", "source"]
CONTROL_FIELDS = ["controle", "serie", "annee", "valeur", "reference", "ecart", "statut"]
IDENTITY = "PIB = P.3 + P.5 + P.6 - P.7"
TOLERANCE = 0.15  # billions: rounding to 0.1 on both sides, plus margin
GDP = "B.1*g"

Aggregates = dict[tuple[str, str], dict[int, float]]


@dataclass(frozen=True)
class Egalite:
    """A declared equality control: UNdata ``serie`` (table ``group``) against the cache file ``reference``.

    ``years`` keeps the years to test (default: all years present on both sides); ``tolerance`` gives the
    allowed absolute gap (billions) from ``(year, reference value)`` (default: :data:`TOLERANCE`).
    """

    label: str
    serie: str
    reference: str
    group: int = 101
    years: Callable[[int], bool] = lambda y: True
    tolerance: Callable[[int, float], float] = lambda y, ref: TOLERANCE


@dataclass(frozen=True)
class Pays:
    """Parameters of one country.

    - ``undata_code``: UNdata country code (466 Mali, 686 Senegal, 384 Côte d'Ivoire);
    - ``prefix``: cache prefix (``ml``, ``sn``…), used for the control and normalisation file names;
    - ``sna``: every UNdata series of table 1.1 → its system (``{"10": "SCN 1968", …}``); the identity is
      checked for each;
    - ``nominal`` / ``volume``: old series to write, series → (cache file, base label);
    - ``source`` / ``source_volume``: source templates, with ``{s}`` (series) and ``{sna}``;
    - ``equalities``: :class:`Egalite` controls;
    - ``normalisation``: (cache file, base) by priority, most recent base first; empty = no file.
    """

    undata_code: int
    prefix: str
    sna: dict[str, str]
    nominal: dict[str, tuple[str, str]]
    source: str
    volume: dict[str, tuple[str, str]] = field(default_factory=dict)
    source_volume: str = ""
    equalities: tuple[Egalite, ...] = ()
    normalisation: tuple[tuple[str, str], ...] = ()
    currency: str = "CFA franc"
    identity_tolerance: Callable[[int, float], float] = lambda y, v: max(TOLERANCE, 0.001 * v)

    @property
    def controls_file(self) -> str:
        return f"{self.prefix}-pib-undata-controles.csv"

    @property
    def normalisation_name(self) -> str:
        return f"{self.prefix}-pib-nominal-normalisation"


def read_cache(cache: Path, name: str) -> dict[int, float]:
    """``{year: value}`` of a cache file ``<cache>/<name>.csv``."""
    with open(Path(cache) / f"{name}.csv", encoding="utf-8") as f:
        return {int(r["periode"]): float(r["valeur"]) for r in csv.DictReader(f)}


def write_csv(path: Path, rows: Iterable[dict], fields: list[str]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def aggregates(folder: Path, undata_code: int, group: int = 101,
               currency: str = "CFA franc") -> Aggregates:
    """``{(series, SNA code): {year: billions}}`` for UNdata table ``group`` of one country.

    P.3 keeps only « Final consumption expenditure » (the code also tags its components).
    """
    out: Aggregates = {}
    for r in tidy(folder, group, undata_code):
        if r["value"] is None or r["currency"] != currency:
            continue
        if r["code"] == "P.3" and r["item"] != "Final consumption expenditure":
            continue
        out.setdefault((r["series"], r["code"]), {})[int(r["year"])] = r["value"] / 1e9
    return out


def write_series(ag: Aggregates, series: dict[str, tuple[str, str]], source: str,
                 sna: dict[str, str], cache: Path) -> dict[str, tuple[int, int]]:
    """Write each old series (GDP) raw in its base; returns ``{file: (first, last year)}``."""
    spans = {}
    for s, (name, base) in series.items():
        gdp = ag[(s, GDP)]
        write_csv(Path(cache) / f"{name}.csv",
                  [{"periode": y, "valeur": f"{v:.1f}", "base": base,
                    "source": source.format(s=s, sna=sna[s])} for y, v in sorted(gdp.items())],
                  CACHE_FIELDS)
        spans[name] = (min(gdp), max(gdp))
    return spans


def _row(label: str, serie: str, year: int, value: float, ref: float, tol: float) -> dict:
    gap = value - ref
    return {"controle": label, "serie": serie, "annee": year, "valeur": f"{value:.1f}",
            "reference": f"{ref:.1f}", "ecart": f"{gap:.1f}",
            "statut": "ok" if abs(gap) <= tol else "ecart"}


def controls(pays: Pays, tables: dict[int, Aggregates], cache: Path) -> list[dict]:
    """Rows of the declared equalities, then the GDP identity for every series of ``pays.sna``."""
    rows = []
    for eq in pays.equalities:
        ref = read_cache(cache, eq.reference)
        for y, v in sorted(tables[eq.group].get((eq.serie, GDP), {}).items()):
            if y in ref and eq.years(y):
                rows.append(_row(eq.label, eq.serie, y, v, ref[y], eq.tolerance(y, ref[y])))
    ag = tables[101]
    for s in pays.sna:
        for y, v in sorted(ag.get((s, GDP), {}).items()):
            try:
                total = ag[(s, "P.3")][y] + ag[(s, "P.5")][y] + ag[(s, "P.6")][y] - ag[(s, "P.7")][y]
            except KeyError:
                continue
            rows.append(_row(IDENTITY, s, y, v, total, pays.identity_tolerance(y, v)))
    return rows


def normalisation(priority: Iterable[tuple[str, str]], cache: Path, name: str) -> dict[str, tuple[int, int]]:
    """Write ``<name>.csv``: for each year, the first file of ``priority`` that covers it, value unchanged.

    Returns ``{base: (first, last year)}`` (in priority order of appearance by year).
    """
    rows: dict[int, dict] = {}
    for file, base in priority:
        with open(Path(cache) / f"{file}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                y = int(r["periode"])
                if y not in rows:
                    rows[y] = {"periode": y, "valeur": r["valeur"], "base": base, "source": r["source"]}
    write_csv(Path(cache) / f"{name}.csv", [rows[y] for y in sorted(rows)], CACHE_FIELDS)
    spans: dict[str, list[int]] = {}
    for y in sorted(rows):
        spans.setdefault(rows[y]["base"], []).append(y)
    return {b: (min(a), max(a)) for b, a in spans.items()}


@dataclass
class Resultat:
    tables: dict[int, Aggregates]
    controls: list[dict]
    series: dict[str, tuple[int, int]]
    normalisation: dict[str, tuple[int, int]]

    @property
    def gaps(self) -> list[dict]:
        return [r for r in self.controls if r["statut"] == "ecart"]


def run(pays: Pays, folder: Path, cache: Path, controls_dir: Path, *, echo: bool = True) -> Resultat:
    """Steps 1-3 for one country; short output (one line per file) when ``echo``."""
    say = print if echo else (lambda *a, **k: None)
    tables = {101: aggregates(folder, pays.undata_code, 101, pays.currency)}
    if pays.volume or any(eq.group == 102 for eq in pays.equalities):
        tables[102] = aggregates(folder, pays.undata_code, 102, pays.currency)
    spans = write_series(tables[101], pays.nominal, pays.source, pays.sna, cache)
    if pays.volume:
        spans |= write_series(tables[102], pays.volume, pays.source_volume, pays.sna, cache)
    for name, (a, b) in spans.items():
        say(f"{name}: {a}-{b}")
    rows = controls(pays, tables, cache)
    write_csv(Path(controls_dir) / pays.controls_file, rows, CONTROL_FIELDS)
    say(f"contrôles : {len(rows)} lignes, {sum(r['statut'] == 'ecart' for r in rows)} écarts")
    norm = {}
    if pays.normalisation:
        norm = normalisation(pays.normalisation, cache, pays.normalisation_name)
        say(f"{pays.normalisation_name} : "
            + " ; ".join(f"base {b} {a}-{z}" for b, (a, z) in norm.items()))
    return Resultat(tables, rows, spans, norm)
