"""CLI `ppg-uemoa-dbnomics`: versioned EDEN exports (DBnomics BCEAO), cache per vintage.

    ppg-uemoa-dbnomics -c CACHE vintages -t 3
    ppg-uemoa-dbnomics -c CACHE download -t 3,17,2 [--annual | --commits sha1,sha2]
    ppg-uemoa-dbnomics -c CACHE breaks -t 3 -p CI,ML [--code SR1015A0BP]
    ppg-uemoa-dbnomics -c CACHE tidy -t 3,17,2 -p CI,ML [--all-vintages] -o output.csv

Former French sub-commands and options (`millesimes`, `telecharger`, `ruptures`; `--tableau`,
`--pays`, `--annuel`, `--tous-millesimes`, `--sortie`) are kept as aliases.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import _legacy
from . import dbnomics_bceao as db

# Sub-command -> former French name (alias).
SUBCOMMANDS = {"vintages": "millesimes", "download": "telecharger", "breaks": "ruptures",
               "tidy": None}


def select_vintages(vintages: list[dict], annual: bool = False,
                    commits: str | None = None) -> list[dict]:
    """Vintages to download: the requested shas, the last one of each year, or the latest."""
    if commits:
        wanted = set(commits.split(","))
        return [m for m in vintages if m["sha"] in wanted]
    if annual:
        by_year: dict[str, dict] = {}
        for m in vintages:  # newest first: the first one seen for a year is its last vintage
            by_year.setdefault(m["date"][:4], m)
        return list(by_year.values())
    return vintages[:1]


def _parser(prog: str = "ppg-uemoa-dbnomics") -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog=prog, description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-c", "--cache", type=Path, default=Path("source-data"),
                    help="cache directory of the exports (default: ./source-data)")
    sp = ap.add_subparsers(dest="subcommand", required=True)
    for name, old in SUBCOMMANDS.items():
        s = sp.add_parser(name, aliases=[old] if old else [])
        s.set_defaults(cmd=name)
        s.add_argument("-t", "--table", "--tableau", dest="table", default="3",
                       help="comma-separated idTab(s)")
        if name != "vintages":
            s.add_argument("-p", "--countries", "--pays", dest="countries", default="CI,ML")
        if name == "download":
            s.add_argument("--annual", "--annuel", dest="annual", action="store_true",
                           help="last vintage of each year")
            s.add_argument("--commits", help="comma-separated short shas")
        if name == "breaks":
            s.add_argument("--code", default=db.NOMINAL_GDP, help="EDEN code suffix")
        if name == "tidy":
            s.add_argument("--all-vintages", "--tous-millesimes", dest="all_vintages",
                           action="store_true")
            s.add_argument("-o", "--output", "--sortie", dest="output", type=Path, required=True)
    return ap


def main(argv: list[str] | None = None) -> int:
    a = _parser().parse_args(argv)
    tables = [t.strip() for t in a.table.split(",") if t.strip()]
    unknown = [t for t in tables if t not in db.FILES]
    if unknown:
        print(f"table(s) without a known export: {unknown} ({sorted(db.FILES, key=int)})",
              file=sys.stderr)
        return 2
    try:
        if a.cmd in ("vintages", "download"):
            for t in tables:
                vintages = db.list_vintages(t)
                if a.cmd == "vintages":
                    print(json.dumps(vintages))
                    continue
                for m in select_vintages(vintages, a.annual, a.commits):
                    p, written = db.download_vintage(t, m["date"], m["sha"], a.cache)
                    if written:
                        print(f"  {p.name} ({p.stat().st_size} B)", file=sys.stderr)
            if a.cmd == "download":
                a.cache.mkdir(parents=True, exist_ok=True)
                db.write_sha256sums(a.cache)
        elif a.cmd == "breaks":
            for t in tables:
                for country in a.countries.split(","):
                    code = db.series_code(country, a.code)
                    print(f"\n== {country} {code} (table {t})")
                    print(db.format_breaks(db.breaks(a.cache, t, country, a.code)))
        else:
            rows = db.tidy(a.cache, tables, a.countries.split(","), a.all_vintages)
            db.write_tidy(rows, a.output)
            print(f"{len(rows)} rows -> {a.output}", file=sys.stderr)
    except (FileNotFoundError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


__getattr__ = _legacy.getattr_for(__name__)


if __name__ == "__main__":
    sys.exit(main())
