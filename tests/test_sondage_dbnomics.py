"""Sondage EDEN par fenêtres (cache) et BCEAO via DBnomics (API simulée, exports en fixture)."""

import shutil
from pathlib import Path

import httpx
import pytest
from ppg_core import millesimes

from socle_uemoa import dbnomics_bceao as db
from socle_uemoa import sondage
from socle_uemoa.connecteurs import eden

FIX = Path(__file__).parent / "fixtures"
LIGNES = eden.parser_tableau((FIX / "rapport_pibn_sn.html").read_text(encoding="utf-8"))


# --- sondage par fenêtres ---


def test_resume():
    r = sondage.resume(LIGNES)
    assert r["codes"] == ["KKKSR1015A0BP", "KKKSR1016A0BP"]
    assert r["annees"] == [2018, 2019, 2020]


def test_sonder_cache_par_fenetre(tmp_path):
    appels = []

    def ext(pays, idtab, d, f):
        appels.append((pays, idtab, d, f))
        if d == 2020:
            return []  # serveur instable : tableau vide
        if d == 2022:
            return [["TAUX DE CHANGE ANNUEL"], *LIGNES[1:]]  # mauvais tableau renvoyé
        return LIGNES

    kw = {"debut": 2018, "fin": 2023, "pas": 2, "dossier": tmp_path, "extracteur": ext,
          "pause": 0, "maintenant": lambda: "2026-12-04T00:00:00"}
    res = sondage.sonder("sn", "3", **kw)
    assert [r.vide for r in res] == [False, True, True]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["3-SN-2018-2019.json"]
    assert res[0].meta["annees"] == [2018, 2019, 2020]
    appels.clear()
    res = sondage.sonder("SN", "3", **kw)
    assert [a[2] for a in appels] == [2020, 2022]  # la fenêtre capturée n'est pas re-sollicitée
    assert res[0].provenance == "cache"
    lignes = sondage.rapport(sondage.sonder("SN", "3", reseau=False,
                                            **{k: v for k, v in kw.items()}))
    assert "[cache]" in lignes[0] and "absent du cache" in lignes[1]


# --- DBnomics : API (connecteur générique du socle, codes BCEAO d'ici) ---


def test_connecteur_dbnomics_bceao():
    def repondre(req):
        assert req.url.path == "/v22/series/BCEAO/PIBN/AAASR1015A0BP"
        return httpx.Response(200, json={"series": {"docs": [{
            "indexed_at": "2025-03-19T01:29:40.104Z", "period": ["2014", "2015"],
            "value": [22000.0, "NA"]}]}})

    c = db.connecteur("3", base="2015",
                      client=httpx.Client(transport=httpx.MockTransport(repondre)))
    s = c.extraire(db.code_serie("CI", db.PIB_NOMINAL), 2010, 2024)
    assert s.periodes() == ["2014"] and s.millesime.startswith("2025-03-19")
    assert "BCEAO" in s.source
    with pytest.raises(KeyError):
        db.connecteur("999")


# --- DBnomics : exports bruts versionnés (millésimes) ---


def test_lire_export_brut():
    texte = (FIX / "A_3_2020-03-11_c60bb817.csv").read_text(encoding="utf-8")
    rs = db.lire_export_brut(texte)
    ci = [r for r in rs if r["code"] == "AAASR1015A0BP"]
    assert [r["annee"] for r in ci] == [2012, 2013, 2014, 2015]  # 2016 = tiret
    assert ci[0]["valeur"] == 14000.0 and ci[0]["pays"] == "CI"
    assert ci[0]["unite"] == "Milliards F. CFA"
    assert not [r for r in rs if r["code"] == "AAASR1016A0BP"]  # tout en tirets
    assert {r["pays"] for r in rs} == {"CI", "ML"}


def test_series_par_millesime_et_rebasage(tmp_path):
    for f in FIX.glob("A_3_*.csv"):
        shutil.copy(f, tmp_path)
    ms = db.series_par_millesime(tmp_path, "3", "CI")
    assert list(ms) == ["2020-03-11_c60bb817", "2020-10-24_39dd35ad"]
    (rev,) = millesimes.comparer(ms)
    assert rev.revisees == [("2012", "2015")] and rev.ajoutees == ["2016"]
    assert rev.ecart_max_rel > 0.3  # rebasage : révision en bloc, écart de niveau important
    (rev_ml,) = millesimes.comparer(db.series_par_millesime(tmp_path, "3", "ML"))
    assert rev_ml.vide  # pas de révision au Mali entre ces deux millésimes


def test_telecharger_millesime_jamais_deux_fois(tmp_path):
    n = []

    def repondre(req):
        n.append(req.url)
        assert req.url.params["ref"] == "abc123"
        return httpx.Response(200, content=b"PIBN\n")

    client = httpx.Client(transport=httpx.MockTransport(repondre))
    p, ecrit = db.telecharger_millesime("3", "2025-03-19", "abc123", tmp_path, client)
    assert ecrit and p.name == "A_3_2025-03-19_abc123.csv"
    _p, ecrit = db.telecharger_millesime("3", "2025-03-19", "abc123", tmp_path, client)
    assert not ecrit and len(n) == 1


def test_lister_millesimes_pagine():
    def repondre(req):
        page = int(req.url.params["page"])
        lot = [{"short_id": "a1", "committed_date": "2025-03-19T01:00:00Z"}] if page == 1 else []
        return httpx.Response(200, json=lot)

    ms = db.lister_millesimes("3", httpx.Client(transport=httpx.MockTransport(repondre)))
    assert ms == [{"sha": "a1", "date": "2025-03-19"}]


def test_base_de():
    assert db.base_de("CI", "2025-03-19", 2015) == "base 2015"
    assert db.base_de("CI", "2025-03-19_933c2f8b", 1985).startswith("ancienne série raccordée")
    assert db.base_de("ML", "2025-01-18", 2015).startswith("ancienne base")
    assert db.base_de("ML", "2025-01-30", 2014) == "base 2015"
    assert db.base_de("SN", "2025-01-30", 2014) == "non identifiée"
