"""ppg_core_uemoa.undata_pib on synthetic aggregates (no UNdata pages needed).

Equivalence with the guides' former scripts was checked byte for byte on the mali and senegal outputs
(27/12/2026); these tests freeze the generic behaviour.
"""

import csv

from ppg_core_uemoa.undata_pib import (
    IDENTITY,
    Egalite,
    Pays,
    controls,
    normalisation,
    read_cache,
    write_csv,
    write_series,
)

SNA = {"10": "SCN 1968", "1000": "SCN 2008"}


def _cache(path, name, values, base="b"):
    write_csv(path / f"{name}.csv",
              [{"periode": y, "valeur": v, "base": base, "source": "s"} for y, v in values.items()],
              ["periode", "valeur", "base", "source"])


def _ag():
    return {
        ("10", "B.1*g"): {1970: 100.0, 1971: 110.0},
        ("10", "P.3"): {1970: 80.0, 1971: 80.0},
        ("10", "P.5"): {1970: 20.0, 1971: 20.0},
        ("10", "P.6"): {1970: 10.0, 1971: 10.0},
        ("10", "P.7"): {1970: 10.0, 1971: 10.0},
        ("1000", "B.1*g"): {2015: 500.04, 2016: 600.0},
    }


def test_write_series_raw_in_its_base(tmp_path):
    spans = write_series(_ag(), {"10": ("xx-s10", "SCN 1968")}, "table 1.1, série {s} ({sna})", SNA,
                         tmp_path)
    assert spans == {"xx-s10": (1970, 1971)}
    with open(tmp_path / "xx-s10.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert rows[0] == {"periode": "1970", "valeur": "100.0", "base": "SCN 1968",
                       "source": "table 1.1, série 10 (SCN 1968)"}


def test_controls_equalities_then_identity(tmp_path):
    _cache(tmp_path, "officiel", {2015: 500.0, 2016: 590.0})
    pays = Pays(1, "xx", SNA, {}, "",
                equalities=(Egalite("1000 = officiel", "1000", "officiel"),
                            Egalite("1000 = officiel 2016 large", "1000", "officiel",
                                    years=lambda y: y == 2016, tolerance=lambda y, r: 0.02 * r)))
    rows = controls(pays, {101: _ag()}, tmp_path)
    assert [(r["controle"], r["annee"], r["statut"]) for r in rows] == [
        ("1000 = officiel", 2015, "ok"),
        ("1000 = officiel", 2016, "ecart"),
        ("1000 = officiel 2016 large", 2016, "ok"),
        (IDENTITY, 1970, "ok"),
        (IDENTITY, 1971, "ecart"),  # 110 against 100
    ]
    assert rows[-1]["ecart"] == "10.0"


def test_normalisation_most_recent_base_first_without_coefficient(tmp_path):
    _cache(tmp_path, "recent", {2000: "50.0", 2001: "55.0"}, base="x")
    _cache(tmp_path, "ancien", {1999: "40.0", 2000: "45.0"}, base="y")
    spans = normalisation([("recent", "2015"), ("ancien", "1987")], tmp_path, "xx-norm")
    assert spans == {"1987": (1999, 1999), "2015": (2000, 2001)}
    assert read_cache(tmp_path, "xx-norm") == {1999: 40.0, 2000: 50.0, 2001: 55.0}


def test_pays_file_names():
    p = Pays(466, "ml", SNA, {}, "")
    assert p.controls_file == "ml-pib-undata-controles.csv"
    assert p.normalisation_name == "ml-pib-nominal-normalisation"
