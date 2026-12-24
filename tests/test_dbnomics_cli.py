"""Breaks, tidy and the `ppg-uemoa-dbnomics` CLI (offline, tiny A_3 fixtures)."""

import csv
import shutil
from pathlib import Path

import pytest

from ppg_core_uemoa import dbnomics_bceao as db
from ppg_core_uemoa import dbnomics_cli as cli

FIX = Path(__file__).parent / "fixtures"


@pytest.fixture
def cache(tmp_path):
    for f in FIX.glob("A_3_*.csv"):
        shutil.copy(f, tmp_path / f.name)
    return tmp_path


def test_a5_file_present():
    assert "A_5_" in db.FILES["5"] and "5" in db.NO_BASE


def test_breaks_matrix(cache):
    m = db.breaks(cache, "3", "CI", years=[2014, 2015, 1985])
    assert [d for d, _ in m] == ["2020-03-11", "2020-10-24"]
    assert all(set(v) <= {2014, 2015} for _, v in m)  # 1985 missing -> left out
    txt = db.format_breaks(m, [1985, 2015])
    assert "1985" in txt.splitlines()[0] and "       -" in txt.splitlines()[1]
    assert [v for _, v in db.breaks(cache, "3", "SN")] == [{}, {}]
    outside = db.breaks(cache, "3", "CI", years=[1985])
    assert [v for _, v in outside] == [{}, {}]


def test_tidy_base_per_segment(cache):
    rows = db.tidy(cache, ["3"], ["ci"])
    assert {r["millesime_eden"] for r in rows} == {"2020-10-24"}  # latest only
    assert set(rows[0]) == set(db.TIDY_COLUMNS)
    assert {r["base"] for r in rows} == {"base 2015"}
    assert "39dd35ad" in rows[0]["source"] and rows[0]["source"].startswith("BCEAO EDEN")
    every = db.tidy(cache, ["3"], ["CI", "ML"], all_vintages=True)
    assert {r["millesime_eden"] for r in every} == {"2020-03-11", "2020-10-24"}
    assert any("ancienne base" in r["base"] for r in every)
    with pytest.raises(FileNotFoundError):
        db.tidy(cache, ["17"], ["CI"])
    with pytest.warns(UserWarning, match="17"):
        assert db.tidy(cache, ["3", "17"], ["CI"])


def test_cli_breaks_tidy(cache, tmp_path, capsys):
    assert cli.main(["-c", str(cache), "breaks", "-t", "3", "-p", "CI"]) == 0
    assert "== CI AAASR1015A0BP (table 3)" in capsys.readouterr().out
    out = tmp_path / "o" / "x.csv"
    assert cli.main(["-c", str(cache), "tidy", "-t", "3", "-p", "CI,ML", "-o", str(out)]) == 0
    rows = list(csv.DictReader(out.open()))
    assert {r["pays"] for r in rows} == {"CI", "ML"}
    assert cli.main(["-c", str(cache), "tidy", "-t", "17", "-o", str(out)]) == 1
    assert cli.main(["-c", str(cache), "tidy", "-t", "99", "-o", str(out)]) == 2


def test_cli_long_options(cache, tmp_path, capsys):
    """Long options, as called by `sources-afrique-ouest`; former French names are gone (0.3.0)."""
    with pytest.raises(SystemExit):
        cli.main(["-c", str(cache), "ruptures", "-t", "3"])
    capsys.readouterr()
    assert cli.main(["-c", str(cache), "breaks", "--table", "3", "--countries", "CI"]) == 0
    assert "AAASR1015A0BP" in capsys.readouterr().out
    out = tmp_path / "y.csv"
    assert cli.main(["-c", str(cache), "tidy", "-t", "3", "-p", "CI", "--all-vintages",
                     "--output", str(out)]) == 0
    assert {r["millesime_eden"] for r in csv.DictReader(out.open())} == {"2020-03-11",
                                                                         "2020-10-24"}


def test_select_vintages():
    ms = [{"sha": "c", "date": "2021-05-01"}, {"sha": "b", "date": "2020-10-01"},
          {"sha": "a", "date": "2020-03-01"}]
    assert cli.select_vintages(ms) == [ms[0]]
    assert cli.select_vintages(ms, annual=True) == [ms[0], ms[1]]
    assert cli.select_vintages(ms, commits="a") == [ms[2]]


def test_sha256sums(cache):
    p = db.write_sha256sums(cache)
    assert len(p.read_text().splitlines()) == 2
