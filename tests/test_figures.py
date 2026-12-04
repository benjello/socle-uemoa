from socle_uemoa.figures import tableau_long


def test_tableau_long_annees_et_tirets():
    eden = [{"periode": "1990", "valeur": "100", "base": "2015"},
            {"periode": "1991", "valeur": "1100.4", "base": "2015"}]
    wdi = [{"periode": "1991", "valeur": "1200", "base": "", "source": ""}]
    weo = [{"periode": "1992", "valeur": "1300", "base": "", "source": ""}]
    table, a0, a1 = tableau_long(eden, wdi, weo)
    assert (a0, a1) == (1990, 1992)
    lignes = table.splitlines()
    assert lignes[2] == "| 1990 | 100 | 2015 | – | – |"
    assert lignes[3] == "| 1991 | 1 100 | 2015 | 1 200 | – |"
    assert lignes[4] == "| 1992 | – | – | – | 1 300 |"
