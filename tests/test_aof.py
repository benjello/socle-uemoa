import math

import pytest

from socle_uemoa import aof

pytest.importorskip("pandas")
pytest.importorskip("matplotlib")


def test_read_values():
    d = aof.lire()
    assert d[1937]["tax_revenue"] == pytest.approx(42.2346, abs=1e-3)
    assert d[1937]["head_taxes"] == pytest.approx(11.3498, abs=1e-3)
    assert d[1910]["head_taxes"] == pytest.approx(11.5061, abs=1e-3)
    assert d[1958]["_code_source"] == 1 and d[1960]["_code_source"] == 2
    assert 1967 in d


def test_components_sum_except_1958():
    df = aof.structure()
    assert df["annee"].max() == 1958
    assert aof.ecarts(df) == [1958]
    r58 = df[df["annee"] == 1958].iloc[0]
    assert r58["reste"] == pytest.approx(94.34 - 94.88, abs=0.05)
    ok = df[df["annee"] != 1958]
    assert all(abs(x) <= aof.SUM_TOLERANCE for x in ok["reste_relatif"])


def test_ratio_and_shares():
    df = aof.structure().set_index("annee")
    assert df.loc[1955, "ratio_pib"] == pytest.approx(0.127, abs=0.0005)
    assert df.loc[1937, "ratio_pib"] == pytest.approx(0.077, abs=0.0005)
    assert math.isclose(sum(df.loc[1937, f"part_{c}"] for c in aof.COMPONENTS), 1, abs_tol=0.005)


def test_figure_and_table():
    import matplotlib
    matplotlib.use("Agg")
    fig = aof.figure_structure()
    assert len(fig.axes) == 2
    assert "Recettes fiscales / PIB (%)" in aof.donnees().columns


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        aof.lire(tmp_path / "x.csv")


def test_finances_aof(tmp_path, monkeypatch):
    # figure à onglets appelée par les guides SN et CI (écrit _fig/ dans le répertoire courant)
    monkeypatch.chdir(tmp_path)
    md = aof.finances_aof("de la Côte d'Ivoire")
    assert md.startswith("::: {#fig-aof-recettes-coloniales}")
    assert "dont le territoire de la Côte d'Ivoire faisait partie), 1905-1958" in md
    assert "CC BY-SA 4.0" in md
