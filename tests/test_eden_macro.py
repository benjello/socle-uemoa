"""Connecteur EDEN et EDEN -> cache (hors réseau, rapport HTML en fixture)."""

from pathlib import Path

import pytest
from ppg_core import cache
from ppg_core.connecteurs.interface import ConnecteurSeries

from socle_uemoa import macro
from socle_uemoa.connecteurs import eden

FIX = Path(__file__).parent / "fixtures"
HTML = (FIX / "rapport_pibn_sn.html").read_text(encoding="utf-8")


def test_pays_vers_codes_et_prefixe():
    assert eden.pays_vers_codes(["SN", "CI", "ML"]) == ["K", "A", "D"]
    assert eden.prefixe_serie("sn") == "KKK"
    with pytest.raises(KeyError):
        eden.pays_vers_codes(["TN"])


def test_parser_rapport_html():
    lignes = eden.parser_tableau(HTML)
    assert lignes[0] == ["PIB ET SES EMPLOIS EN VALEUR NOMINALE"]
    assert ["CODE", "LIBELLE", "2018", "2019", "2020"] in lignes
    assert eden.contient_donnees(lignes) is True
    vide = eden.parser_tableau("<tr><td>CODE</td><td>LIBELLE</td><td>2020</td></tr>"
                               "<tr><td>KKK</td><td>PIB</td><td>-</td></tr>")
    assert eden.contient_donnees(vide) is False


def test_connecteur_eden_protocole():
    lignes = eden.parser_tableau(HTML)
    appels = []

    def fausse_extraction(pays, idtab, debut, fin, freq):
        appels.append((pays, idtab, debut, fin, freq))
        return lignes

    c = eden.ConnecteurEden("SN", base="2014", extracteur=fausse_extraction)
    assert isinstance(c, ConnecteurSeries)
    s = c.extraire("3:SR1015A0BP", 2018, 2020)  # code sans préfixe pays
    assert appels == [(["SN"], "3", 2018, 2020, "A")]
    assert [(o.periode, o.valeur) for o in s.observations] == [("2018", 14119.4),
                                                               ("2019", 15020.1)]
    assert s.base == "2014"
    assert c.extraire("3:KKKSR1016A0BP", 2018, 2020).periodes() == ["2018", "2019", "2020"]
    with pytest.raises(ValueError, match="idTab"):
        c.extraire("3", 2018, 2020)


def test_macro_extraire_serie_et_cache(monkeypatch, tmp_path):
    lignes = eden.parser_tableau(HTML)[1:]
    sortie = macro.extraire_serie(lignes, code="KKKSR1015A0BP", base="2014", source="EDEN")
    assert sortie[0] == {"periode": "2018", "valeur": "14119.4", "base": "2014", "source": "EDEN"}
    assert len(sortie) == 2  # 2020 = tiret
    with pytest.raises(ValueError, match="préciser code/libelle"):
        macro.extraire_serie(lignes)
    assert len(macro.extraire_serie(lignes, libelle="consommation")) == 3

    monkeypatch.setattr(eden, "extraire_pays", lambda *a, **k: lignes)
    p = macro.eden_vers_cache("SN", "3", 2018, 2020, "sn.pib", tmp_path, base="2014",
                              code="KKKSR1015A0BP")
    assert p.exists() and cache.lire("sn.pib", tmp_path)[1]["valeur"] == "15020.1"


def test_macro_eden_vide_pas_de_snapshot(monkeypatch, tmp_path):
    monkeypatch.setattr(eden, "extraire_pays", lambda *a, **k: [])
    with pytest.raises(RuntimeError, match="aucun tableau"):
        macro.eden_vers_cache("SN", "3", 2018, 2020, "sn.pib", tmp_path, code="X")
    assert not (tmp_path / "sn.pib.csv").exists()
