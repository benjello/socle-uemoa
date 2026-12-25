"""EDEN probe by windows (cache) and BCEAO via DBnomics (mocked API, exports as fixtures)."""

import shutil
from pathlib import Path

import httpx
import pytest
from ppg_core import millesimes

from ppg_core_uemoa import dbnomics_bceao as db
from ppg_core_uemoa import probe
from ppg_core_uemoa.connectors import eden

FIX = Path(__file__).parent / "fixtures"
ROWS = eden.parse_table((FIX / "rapport_pibn_sn.html").read_text(encoding="utf-8"))


# --- probe by windows ---


def test_summarize():
    r = probe.summarize(ROWS)
    assert r["codes"] == ["KKKSR1015A0BP", "KKKSR1016A0BP"]
    assert r["annees"] == [2018, 2019, 2020]


def test_probe_cache_per_window(tmp_path):
    calls = []

    def ext(country, idtab, s, e):
        calls.append((country, idtab, s, e))
        if s == 2020:
            return []  # unstable server: empty table
        if s == 2022:
            return [["TAUX DE CHANGE ANNUEL"], *ROWS[1:]]  # wrong table returned
        return ROWS

    kw = {"start": 2018, "end": 2023, "step": 2, "directory": tmp_path, "extractor": ext,
          "pause": 0, "maintenant": lambda: "2026-12-04T00:00:00"}
    res = probe.probe("sn", "3", **kw)
    assert [r.vide for r in res] == [False, True, True]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["3-SN-2018-2019.json"]
    assert res[0].meta["annees"] == [2018, 2019, 2020]
    calls.clear()
    res = probe.probe("SN", "3", **kw)
    assert [a[2] for a in calls] == [2020, 2022]  # the captured window is not requested again
    assert res[0].provenance == "cache"
    lines = probe.report(probe.probe("SN", "3", network=False, **kw))
    assert "[cache]" in lines[0] and "not in cache" in lines[1]


def test_probe_cli_report_only(tmp_path, capsys):
    probe.main(["--table", "3", "--country", "SN", "--start", "2018", "--end", "2019",
                "--dir", str(tmp_path), "--report"])
    assert "(not in cache)" in capsys.readouterr().out


# --- DBnomics: API (generic connector from ppg-core, BCEAO codes from here) ---


def test_dbnomics_bceao_connector():
    def respond(req):
        assert req.url.path == "/v22/series/BCEAO/PIBN/AAASR1015A0BP"
        return httpx.Response(200, json={"series": {"docs": [{
            "indexed_at": "2025-03-19T01:29:40.104Z", "period": ["2014", "2015"],
            "value": [22000.0, "NA"]}]}})

    c = db.connector("3", base="2015",
                     client=httpx.Client(transport=httpx.MockTransport(respond)))
    s = c.extraire(db.series_code("CI", db.NOMINAL_GDP), 2010, 2024)
    assert s.periodes() == ["2014"] and s.millesime.startswith("2025-03-19")
    assert "BCEAO" in s.source
    with pytest.raises(KeyError):
        db.connector("999")


# --- DBnomics: versioned raw exports (vintages) ---


def test_read_raw_export():
    text = (FIX / "A_3_2020-03-11_c60bb817.csv").read_text(encoding="utf-8")
    rs = db.read_raw_export(text)
    ci = [r for r in rs if r["code"] == "AAASR1015A0BP"]
    assert [r["year"] for r in ci] == [2012, 2013, 2014, 2015]  # 2016 = dash
    assert ci[0]["value"] == 14000.0 and ci[0]["country"] == "CI"
    assert ci[0]["unit"] == "Milliards F. CFA"
    assert not [r for r in rs if r["code"] == "AAASR1016A0BP"]  # all dashes
    assert {r["country"] for r in rs} == {"CI", "ML"}


def test_series_by_vintage_and_rebasing(tmp_path):
    for f in FIX.glob("A_3_*.csv"):
        shutil.copy(f, tmp_path)
    ms = db.series_by_vintage(tmp_path, "3", "CI")
    assert list(ms) == ["2020-03-11_c60bb817", "2020-10-24_39dd35ad"]
    (rev,) = millesimes.comparer(ms)
    assert rev.revisees == [("2012", "2015")] and rev.ajoutees == ["2016"]
    assert rev.ecart_max_rel > 0.3  # rebasing: block revision, large level gap
    (rev_ml,) = millesimes.comparer(db.series_by_vintage(tmp_path, "3", "ML"))
    assert rev_ml.vide  # no revision in Mali between these two vintages


def test_download_vintage_never_twice(tmp_path):
    n = []

    def respond(req):
        n.append(req.url)
        assert req.url.params["ref"] == "abc123"
        return httpx.Response(200, content=b"PIBN\n")

    client = httpx.Client(transport=httpx.MockTransport(respond))
    p, written = db.download_vintage("3", "2025-03-19", "abc123", tmp_path, client)
    assert written and p.name == "A_3_2025-03-19_abc123.csv"
    _p, written = db.download_vintage("3", "2025-03-19", "abc123", tmp_path, client)
    assert not written and len(n) == 1


def test_list_vintages_paginated():
    def respond(req):
        page = int(req.url.params["page"])
        batch = [{"short_id": "a1", "committed_date": "2025-03-19T01:00:00Z"}] if page == 1 else []
        return httpx.Response(200, json=batch)

    ms = db.list_vintages("3", httpx.Client(transport=httpx.MockTransport(respond)))
    assert ms == [{"sha": "a1", "date": "2025-03-19"}]


def test_base_of():
    assert db.base_of("CI", "2025-03-19", 2015) == "base 2015"
    assert db.base_of("CI", "2025-03-19_933c2f8b", 1985).startswith("ancienne série raccordée")
    assert db.base_of("ML", "2025-01-18", 2015).startswith("ancienne base")
    assert db.base_of("ML", "2025-01-30", 2014) == "base 2015"
    assert db.base_of("SN", "2025-01-30", 2014) == "non identifiée"  # table not given
    assert db.base_of("SN", "2025-01-30", 2014, "3") == "base 2014"
    assert db.base_of("SN", "2025-01-30", 1999, "3") == "base 2014"
    assert db.base_of("SN", "2022-02-19", 1999, "3").startswith("ancienne base raccordée")
    assert db.base_of("SN", "2020-08-19", 2015, "3") == "millésime transitoire, non fiable"
    assert db.base_of("SN", "2025-03-19", 1995, "3").startswith("série révisée en 2022")
    assert db.base_of("SN", "2022-06-16", 2015, "17").startswith("bases mêlées")
    assert db.base_of("SN", "2022-07-29", 2015, "17") == "base 2014"
    assert db.base_of("SN", "2025-03-19", 1990, "17").startswith("série révisée en 2022")
    assert db.base_of("CI", "2025-03-19", 2015, "17") == "base 2015"  # unrestricted entry


def test_snapshots_by_base(tmp_path):
    for f in FIX.glob("A_3_*.csv"):
        shutil.copy(f, tmp_path)
    snaps = db.snapshots_by_base(tmp_path, "3", "CI")
    assert set(snaps) == {"base 2015", "ancienne base (1996 ? à confirmer)"}
    new, old = snaps["base 2015"], snaps["ancienne base (1996 ? à confirmer)"]
    assert "2020-10-24" in new[0]["source"] and "2020-03-11" in old[0]["source"]
    assert new[-1]["periode"] == "2016" and [r["periode"] for r in old][-1] == "2015"
    assert all(r["base"] == "base 2015" for r in new)
    out = tmp_path / "cache"
    paths = db.write_snapshots_by_base(tmp_path, "3", "CI", "ci-pib-nominal-eden", out)
    names = sorted(p.name for p in paths)
    assert names == ["ci-pib-nominal-eden-ancienne-base-1996-a-confirmer.csv",
                     "ci-pib-nominal-eden-base-2015.csv"]
    assert paths[0].read_text().startswith("periode,valeur,base,source")
