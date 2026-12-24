"""ppg_core_uemoa.macro — national accounts: extract a WAEMU macro series from EDEN into the cache.

Bridge between `ppg_core_uemoa.connectors.eden` (BCEAO, 8 WAEMU countries) and `ppg_core.cache`
(generic versioned snapshot). Moved from the former `socle.macro` without behaviour change.
`eden_to_cache` replays the EDEN sequence for one country and one table (idTab), selects ONE row
(one indicator) and writes its snapshot `periode/valeur/base/source` (the `ppg_core.cache` format).

Useful idTabs: 3 = nominal GDP, 17 = real GDP (constant prices), 2 = TOFE, 5 = annual CPI.

EDEN is unstable (the connector already retries); if the series comes back empty we **raise a
clear error** rather than write an empty snapshot.
"""

from __future__ import annotations

from pathlib import Path

from ppg_core import cache

from . import _legacy
from .connectors import eden


def _number(cell: str) -> float | None:
    """EDEN cell -> float, or None if it is not a number ("-", empty…)."""
    c = (cell or "").strip()
    if c in ("", "-"):
        return None
    try:
        return float(c.replace(" ", "").replace("\u202f", "").replace(",", "."))
    except ValueError:
        return None


def _header_index(rows: list[list[str]]) -> int:
    """Index of the header row (the one starting with "CODE")."""
    for i, r in enumerate(rows):
        if r and r[0].strip().upper() == "CODE":
            return i
    raise ValueError("EDEN table without a 'CODE' header row (empty or unexpected report)")


def extract_series(rows: list[list[str]], *, code: str | None = None,
                   label: str | None = None, base: str | None = None,
                   source: str = "EDEN (BCEAO)") -> list[dict]:
    """Turn a parsed EDEN table into cache rows for ONE series. Pure function.

    Row selection: by `code` (first column), or by `label` (case-insensitive substring); failing
    that, if there is a single data row, that one. Raises `ValueError` (listing the available
    rows) if the selection is ambiguous or empty, or if the selected row has no numeric value.
    """
    i = _header_index(rows)
    years = [a.strip() for a in rows[i][2:]]
    data = [r for r in rows[i + 1:] if r and r[0].strip().upper() != "CODE" and len(r) >= 3]
    if not data:
        raise ValueError("EDEN table without a data row")

    def available() -> str:
        return "; ".join(f"{r[0]!r} ({r[1]})" if len(r) > 1 else repr(r[0]) for r in data)

    if code is not None:
        chosen = [r for r in data if r[0].strip() == code.strip()]
    elif label is not None:
        chosen = [r for r in data if len(r) > 1 and label.lower() in r[1].lower()]
    elif len(data) == 1:
        chosen = data
    else:
        raise ValueError(f"several rows in the EDEN table, give code or label: {available()}")
    if len(chosen) != 1:
        raise ValueError(f"selection (code={code!r}, label={label!r}) -> {len(chosen)} "
                         f"row(s) among: {available()}")

    row = chosen[0]
    out: list[dict] = []
    for year, cell in zip(years, row[2:]):
        v = _number(cell)
        if v is None:
            continue
        out.append({"periode": year, "valeur": f"{v:g}", "base": base or "", "source": source})
    if not out:
        raise ValueError(f"selected EDEN row has no numeric value ({row[:2]})")
    return out


def eden_to_cache(country_iso: str, idtab: str, start: int, end: int, series_id: str,
                  directory: str | Path = "data/seriescache", *,
                  base: str | None = None, code: str | None = None,
                  label: str | None = None, source: str = "EDEN (BCEAO)") -> Path:
    """Extract a macro series of a WAEMU country from EDEN and write it as a snapshot.

    `country_iso`: ISO alpha-2 code (e.g. "SN"). `idtab`: 3 (nominal GDP), 17 (real GDP),
    2 (TOFE), 5 (CPI)… `code`/`label` select the indicator row (see `extract_series`).

    Raises `RuntimeError` if EDEN returns nothing (unstable server): an empty snapshot is never
    written. Returns the path of the written CSV.
    """
    rows = eden.extract_countries([country_iso], idtab, start, end)
    if not rows:
        raise RuntimeError(
            f"EDEN returned no table (country={country_iso}, idTab={idtab}, {start}-{end}) — "
            "unstable server: try again later, snapshot not written.")
    cache_rows = extract_series(rows, code=code, label=label, base=base, source=source)
    return cache.ecrire(series_id, cache_rows, directory)


__getattr__ = _legacy.getattr_for(__name__)
