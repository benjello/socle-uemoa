"""EDEN probe by year windows, with a cache per window (against the server's instability).

EDEN (edenpub.bceao.int) is unstable: the same request returns the data one time, an empty table
or an error the next. We therefore go by windows (fresh session per window) with the generic
helper `ppg_core.fenetres.extraire_par_fenetres`:

- every **valid** extraction (expected title + at least one number) is cached
  (`<directory>/<idTab>-<country>-<start>-<end>.json`, with its capture date);
- a window already captured is **never** requested again; empty windows are retried on the next
  run.

This probe does NOT detect base changes: EDEN keeps constant series codes and returns the whole
history (1960 to the last year) in the current base. Rebasings are read across vintages: see
`ppg_core_uemoa.dbnomics_bceao` and `ppg_core.millesimes`.

    uv run ppg-uemoa-probe --table 3 --country SN --step 5 --dir corpus/bceao/cache
    uv run ppg-uemoa-probe --table 3 --country SN --report   # cache only, no network
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from pathlib import Path

from ppg_core import fenetres

from . import _legacy
from .connectors import eden

Extractor = Callable[[list[str], str, int, int], list[list[str]]]


def _is_number(c: str) -> bool:
    return eden._value(c) is not None


def summarize(rows: list[list[str]]) -> dict:
    """Title, codes of filled variables and filled years (union) of an EDEN table.

    The keys (`titre`, `codes`, `annees`) are stored in the window cache files: kept as they are.
    """
    header = next((r for r in rows if r and r[0] == "CODE"), None)
    title = " ".join(rows[0]) if rows else ""
    if not header:
        return {"titre": title, "codes": [], "annees": []}
    years = [int(x) for x in header[2:] if x.strip().isdigit()]
    codes, covered = [], set()
    for r in rows[rows.index(header) + 1:]:
        if not r or r[0] == "CODE":
            break
        vals = r[2:2 + len(years)]
        if any(_is_number(v) for v in vals):
            codes.append(r[0])
            covered |= {a for a, v in zip(years, vals) if _is_number(v)}
    return {"titre": title, "codes": codes, "annees": sorted(covered)}


def title_matches(idtab: str, rows: list[list[str]]) -> bool:
    """True if the report title matches the official title of the requested table."""
    expected = eden.TABLE_TITLES.get(idtab, "").lower()[:20]
    title = " ".join(rows[0]).lower() if rows else ""
    return bool(expected) and expected in title


def probe(country: str, idtab: str, *, start: int = 1960, end: int = 2024, step: int = 5,
          directory: str | Path, network: bool = True, pause: float = 4.0,
          extractor: Extractor | None = None, **kw) -> list[fenetres.ResultatFenetre]:
    """Walk `[start, end]` by windows for one country (ISO) and one EDEN table, with a cache.

    `extractor(country_iso, idtab, s, e)`: `eden.extract_countries` by default (network);
    injectable for tests. `kw` is passed to `ppg_core.fenetres.extraire_par_fenetres` (`dormir`,
    `maintenant`…). The cached data are the table rows; `meta` = `summarize`.
    """
    ext = extractor or (lambda p, t, s, e: eden.extract_countries([p], t, s, e))
    return fenetres.extraire_par_fenetres(
        lambda s, e: ext(country.upper(), idtab, s, e),
        cle=f"{idtab}-{country.upper()}", dossier=directory, debut=start, fin=end, pas=step,
        valide=lambda r: eden.has_data(r) and title_matches(idtab, r),
        meta=summarize, reseau=network, pause=pause, **kw)


def report(results: list[fenetres.ResultatFenetre]) -> list[str]:
    """One line per window: covered years, number of variables, provenance."""
    out = []
    for r in results:
        if r.vide:
            state = "(not in cache)" if r.provenance == fenetres.ABSENT else "EMPTY"
            out.append(f"{r.debut}-{r.fin}  {state}")
            continue
        m = r.meta or summarize(r.donnees)
        yrs = m.get("annees", [])
        cov = f"{yrs[0]}-{yrs[-1]} ({len(yrs)} y.)" if yrs else "EMPTY"
        out.append(f"{r.debut}-{r.fin}  {cov:18} {len(m.get('codes', [])):3} var.  "
                   f"[{r.provenance}]")
    return out


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="ppg-uemoa-probe",
                                description="EDEN probe by year windows, with a cache per window.")
    # Former French options kept as aliases (rename of 24/12/2026).
    p.add_argument("--table", "--tableau", dest="table", default="3")
    p.add_argument("--country", "--pays", dest="country", default="SN")
    p.add_argument("--start", "--debut", dest="start", type=int, default=1960)
    p.add_argument("--end", "--fin", dest="end", type=int, default=2024)
    p.add_argument("--step", "--pas", dest="step", type=int, default=5)
    p.add_argument("--pause", type=float, default=4.0)
    p.add_argument("--dir", "--dossier", dest="dir", type=Path,
                   default=Path("corpus/bceao/cache"))
    p.add_argument("--report", "--rapport", dest="report", action="store_true",
                   help="cache only, no request")
    a = p.parse_args(argv)
    res = probe(a.country, a.table, start=a.start, end=a.end, step=a.step, directory=a.dir,
                network=not a.report, pause=a.pause)
    print("\n".join(report(res)))


__getattr__ = _legacy.getattr_for(__name__)


if __name__ == "__main__":
    main()
