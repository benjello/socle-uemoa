"""EDEN connector and EDEN -> cache (offline, HTML report as fixture)."""

from pathlib import Path

import pytest
from ppg_core import cache
from ppg_core.connecteurs.interface import ConnecteurSeries

from ppg_core_uemoa import macro
from ppg_core_uemoa.connectors import eden

FIX = Path(__file__).parent / "fixtures"
HTML = (FIX / "rapport_pibn_sn.html").read_text(encoding="utf-8")


def test_country_codes_and_prefix():
    assert eden.country_codes(["SN", "CI", "ML"]) == ["K", "A", "D"]
    assert eden.series_prefix("sn") == "KKK"
    with pytest.raises(KeyError):
        eden.country_codes(["TN"])


def test_parse_html_report():
    rows = eden.parse_table(HTML)
    assert rows[0] == ["PIB ET SES EMPLOIS EN VALEUR NOMINALE"]
    assert ["CODE", "LIBELLE", "2018", "2019", "2020"] in rows
    assert eden.has_data(rows) is True
    empty = eden.parse_table("<tr><td>CODE</td><td>LIBELLE</td><td>2020</td></tr>"
                             "<tr><td>KKK</td><td>PIB</td><td>-</td></tr>")
    assert eden.has_data(empty) is False


def test_eden_connector_protocol():
    rows = eden.parse_table(HTML)
    calls = []

    def fake_extraction(countries, idtab, start, end, freq):
        calls.append((countries, idtab, start, end, freq))
        return rows

    c = eden.EdenConnector("SN", base="2014", extractor=fake_extraction)
    assert isinstance(c, ConnecteurSeries)
    s = c.extraire("3:SR1015A0BP", 2018, 2020)  # code without country prefix
    assert calls == [(["SN"], "3", 2018, 2020, "A")]
    assert [(o.periode, o.valeur) for o in s.observations] == [("2018", 14119.4),
                                                               ("2019", 15020.1)]
    assert s.base == "2014"
    assert c.extraire("3:KKKSR1016A0BP", 2018, 2020).periodes() == ["2018", "2019", "2020"]
    with pytest.raises(ValueError, match="idTab"):
        c.extraire("3", 2018, 2020)


def test_macro_extract_series_and_cache(monkeypatch, tmp_path):
    rows = eden.parse_table(HTML)[1:]
    out = macro.extract_series(rows, code="KKKSR1015A0BP", base="2014", source="EDEN")
    assert out[0] == {"periode": "2018", "valeur": "14119.4", "base": "2014", "source": "EDEN"}
    assert len(out) == 2  # 2020 = dash
    with pytest.raises(ValueError, match="give code or label"):
        macro.extract_series(rows)
    assert len(macro.extract_series(rows, label="consommation")) == 3

    monkeypatch.setattr(eden, "extract_countries", lambda *a, **k: rows)
    p = macro.eden_to_cache("SN", "3", 2018, 2020, "sn.pib", tmp_path, base="2014",
                            code="KKKSR1015A0BP")
    assert p.exists() and cache.lire("sn.pib", tmp_path)[1]["valeur"] == "15020.1"


def test_macro_empty_eden_no_snapshot(monkeypatch, tmp_path):
    monkeypatch.setattr(eden, "extract_countries", lambda *a, **k: [])
    with pytest.raises(RuntimeError, match="no table"):
        macro.eden_to_cache("SN", "3", 2018, 2020, "sn.pib", tmp_path, code="X")
    assert not (tmp_path / "sn.pib.csv").exists()
