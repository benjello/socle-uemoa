"""Former French names (`socle_uemoa`, French modules, functions, keyword arguments) still work.

The calls below are those found in the guides and data repositories on 24/12/2026 (senegal, mali,
cote-divoire, sources-afrique-ouest).
"""

import csv
import importlib
import shutil
from pathlib import Path

import pytest

import ppg_core_uemoa
from ppg_core_uemoa import _legacy

FIX = Path(__file__).parent / "fixtures"


@pytest.fixture(autouse=True)
def _warn_legacy(monkeypatch):
    monkeypatch.setenv("PPG_WARN_LEGACY", "1")


def test_silent_by_default(monkeypatch):
    """No warning by default: guides call the old names from Quarto cells."""
    import warnings

    from socle_uemoa import figures

    monkeypatch.delenv("PPG_WARN_LEGACY")
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert figures.pib_nominal_long.__wrapped__ is figures.nominal_gdp_long
HTML = (FIX / "rapport_pibn_sn.html").read_text(encoding="utf-8")


def test_every_former_name_resolves_to_its_new_name():
    for rel, table in _legacy.NAMES.items():
        new_mod = importlib.import_module(f"{_legacy.PACKAGE}.{rel}")
        for old, new in table.items():
            assert hasattr(new_mod, new), f"{rel}.{new} missing"
            with pytest.warns(DeprecationWarning, match=new):
                obj = getattr(new_mod, old)
            target = getattr(new_mod, new)
            assert obj is target or getattr(obj, "__wrapped__", None) is target


def test_shell_gives_the_same_modules():
    from socle_uemoa.connecteurs import eden as old_eden

    import socle_uemoa
    from ppg_core_uemoa.connectors import eden
    from socle_uemoa import dbnomics_bceao, figures

    assert socle_uemoa is ppg_core_uemoa
    assert old_eden is eden
    assert dbnomics_bceao is ppg_core_uemoa.dbnomics_bceao
    assert figures is importlib.import_module("ppg_core_uemoa.figures")
    assert importlib.import_module("socle_uemoa.sondage") is ppg_core_uemoa.probe
    # importing `socle_uemoa.connecteurs` binds it on the package: no warning on later access
    assert socle_uemoa.connecteurs is ppg_core_uemoa.connectors


def test_senegal_eden_calls(monkeypatch):
    """`reperes_senegal.eden_sn`: keyword arguments `idtab`, `debut`, `fin`, `freq`."""
    from socle_uemoa.connecteurs import eden

    seen = {}

    def fake(country_isos, idtab, start, end, freq="A"):
        seen.update(countries=country_isos, idtab=idtab, start=start, end=end, freq=freq)
        return eden.parse_table(HTML)

    monkeypatch.setattr(eden, "extract_countries", fake)
    with pytest.warns(DeprecationWarning):
        rows = eden.extraire_pays(["SN"], idtab="3", debut=2018, fin=2020, freq="A")
    assert seen == {"countries": ["SN"], "idtab": "3", "start": 2018, "end": 2020, "freq": "A"}
    with pytest.warns(DeprecationWarning):
        assert eden.contient_donnees(rows)
    with pytest.warns(DeprecationWarning):
        assert eden.PAYS["SN"] == "K"


def test_guides_figure_and_connector_names():
    from socle_uemoa import aof, dbnomics_bceao, figures

    with pytest.warns(DeprecationWarning):
        assert figures.pib_nominal_long.__wrapped__ is figures.nominal_gdp_long
    with pytest.warns(DeprecationWarning):
        assert aof.finances_aof.__wrapped__ is aof.aof_finances
    with pytest.warns(DeprecationWarning):
        c = dbnomics_bceao.connecteur("3")
    assert c.__class__.__name__ == "ConnecteurDBnomics"


def test_sources_afrique_ouest_calls(tmp_path):
    """`sources-afrique-ouest/scripts/dbnomics_bceao_extraire.py`: `db.PIB_NOMINAL` and the CLI
    with French sub-commands and options."""
    from socle_uemoa import dbnomics_bceao as db
    from socle_uemoa import dbnomics_cli

    for f in FIX.glob("A_3_*.csv"):
        shutil.copy(f, tmp_path / f.name)
    with pytest.warns(DeprecationWarning):
        assert db.PIB_NOMINAL == "SR1015A0BP"
    out = tmp_path / "t.csv"
    assert dbnomics_cli.main(["-c", str(tmp_path), "tidy", "-t", "3", "-p", "CI",
                              "--sortie", str(out), "--tous-millesimes"]) == 0
    assert len(list(csv.DictReader(out.open()))) > 0


def test_kwargs_renamed_in_aliases(tmp_path):
    from socle_uemoa import dbnomics_bceao as db

    for f in FIX.glob("A_3_*.csv"):
        shutil.copy(f, tmp_path / f.name)
    with pytest.warns(DeprecationWarning):
        rows = db.ruptures(tmp_path, "3", "CI", annees=[2015])
    assert all(set(v) <= {2015} for _, v in rows)


def test_rename_table_is_up_to_date():
    """`docs/notes/renommage/correspondance.csv` is generated from `_legacy.rename_rows()`:
    `uv run python -c "from ppg_core_uemoa._legacy import write_table; write_table()"`."""
    path = Path(__file__).parent.parent / "docs" / "notes" / "renommage" / "correspondance.csv"
    with path.open(encoding="utf-8") as f:
        rows = [tuple(r) for r in csv.reader(f)][1:]
    assert rows == _legacy.rename_rows()


def test_cli_aliases_match_the_table():
    import tomllib

    scripts = tomllib.loads((Path(__file__).parent.parent / "pyproject.toml").read_text())[
        "project"]["scripts"]
    for old, new in _legacy.COMMANDS.items():
        assert scripts[old] == scripts[new]
