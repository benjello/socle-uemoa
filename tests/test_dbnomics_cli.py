"""Ruptures, tidy et CLI `socle-uemoa-dbnomics` (hors réseau, fixtures A_3 minuscules)."""

import csv
import shutil
from pathlib import Path

import pytest

from socle_uemoa import dbnomics_bceao as db
from socle_uemoa import dbnomics_cli as cli

FIX = Path(__file__).parent / "fixtures"


@pytest.fixture
def cache(tmp_path):
    for f in FIX.glob("A_3_*.csv"):
        shutil.copy(f, tmp_path / f.name)
    return tmp_path


def test_fichiers_a5_present():
    assert "A_5_" in db.FICHIERS["5"] and "5" in db.SANS_BASE


def test_ruptures_matrice(cache):
    m = db.ruptures(cache, "3", "CI", annees=[2014, 2015, 1985])
    assert [d for d, _ in m] == ["2020-03-11", "2020-10-24"]
    assert all(set(v) <= {2014, 2015} for _, v in m)  # 1985 absent -> omis
    txt = db.formater_ruptures(m, [1985, 2015])
    assert "1985" in txt.splitlines()[0] and "       -" in txt.splitlines()[1]
    assert [v for _, v in db.ruptures(cache, "3", "SN")] == [{}, {}]
    hors = db.ruptures(cache, "3", "CI", annees=[1985])
    assert [v for _, v in hors] == [{}, {}]


def test_tidy_base_par_segment(cache):
    lignes = db.tidy(cache, ["3"], ["ci"])
    assert {r["millesime_eden"] for r in lignes} == {"2020-10-24"}  # dernier seul
    assert set(lignes[0]) == set(db.COLONNES_TIDY)
    assert {r["base"] for r in lignes} == {"base 2015"}
    assert "39dd35ad" in lignes[0]["source"] and lignes[0]["source"].startswith("BCEAO EDEN")
    tous = db.tidy(cache, ["3"], ["CI", "ML"], tous_millesimes=True)
    assert {r["millesime_eden"] for r in tous} == {"2020-03-11", "2020-10-24"}
    assert any("ancienne base" in r["base"] for r in tous)
    with pytest.raises(FileNotFoundError):
        db.tidy(cache, ["17"], ["CI"])
    with pytest.warns(UserWarning, match="17"):
        assert db.tidy(cache, ["3", "17"], ["CI"])


def test_cli_ruptures_tidy(cache, tmp_path, capsys):
    assert cli.main(["-c", str(cache), "ruptures", "-t", "3", "-p", "CI"]) == 0
    assert "== CI AAASR1015A0BP (tableau 3)" in capsys.readouterr().out
    out = tmp_path / "o" / "x.csv"
    assert cli.main(["-c", str(cache), "tidy", "-t", "3", "-p", "CI,ML", "-o", str(out)]) == 0
    rows = list(csv.DictReader(out.open()))
    assert {r["pays"] for r in rows} == {"CI", "ML"}
    assert cli.main(["-c", str(cache), "tidy", "-t", "17", "-o", str(out)]) == 1
    assert cli.main(["-c", str(cache), "tidy", "-t", "99", "-o", str(out)]) == 2


def test_choisir():
    ms = [{"sha": "c", "date": "2021-05-01"}, {"sha": "b", "date": "2020-10-01"},
          {"sha": "a", "date": "2020-03-01"}]
    assert cli.choisir(ms) == [ms[0]]
    assert cli.choisir(ms, annuel=True) == [ms[0], ms[1]]
    assert cli.choisir(ms, commits="a") == [ms[2]]


def test_sha256sums(cache):
    p = db.ecrire_sha256sums(cache)
    assert len(p.read_text().splitlines()) == 2
