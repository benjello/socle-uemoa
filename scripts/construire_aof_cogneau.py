# /// script
# requires-python = ">=3.11"
# dependencies = ["openpyxl"]
# ///
"""Build src/socle_uemoa/donnees/aof-cogneau.csv from the Cogneau-Dupraz-Mesplé-Somps workbook.

    uv run --script scripts/construire_aof_cogneau.py --xlsx PATH/FrEmpirePubFin.xlsx

Keeps the "West Africa" territory (AOF federation to 1958, the 8 ex-colonies after) and the
useful variables only. Values are written as read (no rounding). Long format:
annee, variable, unite, valeur, code_source.
"""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

TERRITORY = "West Africa"
SOURCE_COL = "Main sources used to build the public finance aggregates"
KEEP = (
    "net_public_revenue", "tax_revenue", "head_taxes", "external_trade_taxes", "export_taxes",
    "import_taxes", "intermediate_taxes", "direct_intermediate_taxes",
    "indirect_intermediate_taxes", "modern_taxes", "direct_modern_taxes",
    "indirect_modern_taxes", "monopoly_revenue", "net_subsidies_from_france", "net_borrowing",
    "gdp", "total_population", "european_population",
    "deflator_base_100_1937", "purchasing_power_parity_adjustor",
)
OUT = Path(__file__).resolve().parent.parent / "src" / "socle_uemoa" / "donnees" / "aof-cogneau.csv"


def variable_and_unit(label: str) -> tuple[str, str]:
    """Normalised variable name and unit from a workbook column label."""
    lab = re.sub(r"\s+", " ", label).strip()
    unit = ""
    m = re.search(r",\s*(1937 PPP.*)$", lab)
    if m:
        unit, lab = m.group(1).strip(), lab[: m.start()].strip()
    lab = re.sub(r" per capita$", "", lab)
    if "per capita" in label and "per head" not in unit:
        unit = (unit + " per head").strip()
    return re.sub(r"[^a-z0-9]+", "_", lab.lower()).strip("_"), unit or "no unit"


def rows(xlsx: Path):
    import openpyxl

    ws = openpyxl.load_workbook(xlsx, read_only=True, data_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True)
    heads = list(next(it))
    isrc = heads.index(SOURCE_COL) if SOURCE_COL in heads else None
    names = {j: variable_and_unit(h) for j, h in enumerate(heads) if j >= 2 and h and j != isrc}
    for line in it:
        if line[0] != TERRITORY:
            continue
        code = line[isrc] if isrc is not None else ""
        for j, (name, unit) in names.items():
            v = line[j]
            if name not in KEEP or v is None or (isinstance(v, str) and v.strip().upper() in {"#N/A", ""}):
                continue
            yield {"annee": int(line[1]), "variable": name, "unite": unit, "valeur": repr(v),
                   "code_source": "" if code in (None, "#N/A") else code}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--xlsx", type=Path, required=True, help="FrEmpirePubFin.xlsx")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    data = sorted(rows(a.xlsx), key=lambda r: (r["annee"], KEEP.index(r["variable"])))
    if not data:
        raise SystemExit(f"no '{TERRITORY}' rows in {a.xlsx}")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    miss = set(KEEP) - {r["variable"] for r in data}
    print(f"{len(data)} values, {len({r['annee'] for r in data})} years -> {a.out}"
          + (f" ; MISSING variables: {sorted(miss)}" if miss else ""))
    return 1 if miss else 0


if __name__ == "__main__":
    raise SystemExit(main())
