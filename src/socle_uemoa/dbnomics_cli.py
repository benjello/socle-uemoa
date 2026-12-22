"""CLI `socle-uemoa-dbnomics` : exports EDEN versionnés (DBnomics BCEAO), cache par millésime.

    socle-uemoa-dbnomics -c CACHE millesimes -t 3
    socle-uemoa-dbnomics -c CACHE telecharger -t 3,17,2 [--annuel | --commits sha1,sha2]
    socle-uemoa-dbnomics -c CACHE ruptures -t 3 -p CI,ML [--code SR1015A0BP]
    socle-uemoa-dbnomics -c CACHE tidy -t 3,17,2 -p CI,ML [--tous-millesimes] -o sortie.csv
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import dbnomics_bceao as db


def choisir(ms: list[dict], annuel: bool = False, commits: str | None = None) -> list[dict]:
    """Millésimes à télécharger : sha demandés, dernier de chaque année, ou le plus récent."""
    if commits:
        voulus = set(commits.split(","))
        return [m for m in ms if m["sha"] in voulus]
    if annuel:
        par_an: dict[str, dict] = {}
        for m in ms:  # récent d'abord : le premier vu d'une année est son dernier millésime
            par_an.setdefault(m["date"][:4], m)
        return list(par_an.values())
    return ms[:1]


def _parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="socle-uemoa-dbnomics", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-c", "--cache", type=Path, default=Path("source-data"),
                    help="dossier de cache des exports (défaut : ./source-data)")
    sp = ap.add_subparsers(dest="cmd", required=True)
    for nom in ("millesimes", "telecharger", "ruptures", "tidy"):
        s = sp.add_parser(nom)
        s.add_argument("-t", "--tableau", default="3", help="idTab(s) séparés par des virgules")
        if nom != "millesimes":
            s.add_argument("-p", "--pays", default="CI,ML")
        if nom == "telecharger":
            s.add_argument("--annuel", action="store_true", help="dernier millésime de chaque année")
            s.add_argument("--commits", help="sha courts séparés par des virgules")
        if nom == "ruptures":
            s.add_argument("--code", default=db.PIB_NOMINAL, help="suffixe de code EDEN")
        if nom == "tidy":
            s.add_argument("--tous-millesimes", action="store_true")
            s.add_argument("-o", "--sortie", type=Path, required=True)
    return ap


def main(argv: list[str] | None = None) -> int:
    a = _parser().parse_args(argv)
    tableaux = [t.strip() for t in a.tableau.split(",") if t.strip()]
    inconnus = [t for t in tableaux if t not in db.FICHIERS]
    if inconnus:
        print(f"tableau(x) sans export connu : {inconnus} ({sorted(db.FICHIERS, key=int)})",
              file=sys.stderr)
        return 2
    try:
        if a.cmd in ("millesimes", "telecharger"):
            for t in tableaux:
                ms = db.lister_millesimes(t)
                if a.cmd == "millesimes":
                    print(json.dumps(ms))
                    continue
                for m in choisir(ms, a.annuel, a.commits):
                    p, ecrit = db.telecharger_millesime(t, m["date"], m["sha"], a.cache)
                    if ecrit:
                        print(f"  {p.name} ({p.stat().st_size} o)", file=sys.stderr)
            if a.cmd == "telecharger":
                a.cache.mkdir(parents=True, exist_ok=True)
                db.ecrire_sha256sums(a.cache)
        elif a.cmd == "ruptures":
            for t in tableaux:
                for pa in a.pays.split(","):
                    code = db.code_serie(pa, a.code)
                    print(f"\n== {pa} {code} (tableau {t})")
                    print(db.formater_ruptures(db.ruptures(a.cache, t, pa, a.code)))
        else:
            lignes = db.tidy(a.cache, tableaux, a.pays.split(","), a.tous_millesimes)
            db.ecrire_tidy(lignes, a.sortie)
            print(f"{len(lignes)} lignes -> {a.sortie}", file=sys.stderr)
    except (FileNotFoundError, KeyError) as e:
        print(f"erreur : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
