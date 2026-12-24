from ppg_core_uemoa.figures import long_table


def test_long_table_years_and_dashes():
    eden = [{"periode": "1990", "valeur": "100", "base": "2015"},
            {"periode": "1991", "valeur": "1100.4", "base": "2015"}]
    wdi = [{"periode": "1991", "valeur": "1200", "base": "", "source": ""}]
    weo = [{"periode": "1992", "valeur": "1300", "base": "", "source": ""}]
    table, a0, a1 = long_table(eden, wdi, weo)
    assert (a0, a1) == (1990, 1992)
    lines = table.splitlines()
    assert lines[2] == "| 1990 | 100 | 2015 | – | – |"
    assert lines[3] == "| 1991 | 1 100 | 2015 | 1 200 | – |"
    assert lines[4] == "| 1992 | – | – | – | 1 300 |"
