"""Former French names, kept as deprecated aliases during the English rename (24/12/2026).

Single source of truth for the rename: modules, functions, constants, keyword arguments. It feeds the
module-level `__getattr__` of each renamed module, the `socle_uemoa` compatibility shell, the
rename table (`docs/notes/renommage/correspondance.csv`, see `tests/test_legacy.py`) and the tests.

Old names emit a `DeprecationWarning` only when `PPG_WARN_LEGACY` is set (and not `0`): the guides
call them from Quarto cells, where a default warning would be printed into the rendered page. To be
removed once no repository uses them
(`git grep` over the guides and the data repositories returns nothing).
"""

from __future__ import annotations

import functools
import importlib
import os
import warnings
from collections.abc import Callable

PACKAGE = "ppg_core_uemoa"
OLD_PACKAGE = "socle_uemoa"

# Old module path (relative to the package) -> new one.
MODULES = {
    "connecteurs": "connectors",
    "connecteurs.eden": "connectors.eden",
    "sondage": "probe",
}

# Keyword arguments renamed everywhere (old -> new).
KWARGS = {
    "debut": "start", "fin": "end", "essais": "attempts", "pays_iso": "country_iso",
    "pays": "countries", "libelle": "label", "serie_id": "series_id", "dossier": "directory",
    "pas": "step", "reseau": "network", "extracteur": "extractor", "code_variable": "variable_code",
    "millesime": "vintage", "annee": "year", "annees": "years", "tous_millesimes": "all_vintages",
    "sortie": "output", "annuel": "annual", "pays_de": "country_of", "racine": "root",
    "prefixe": "prefix", "html_rapport": "report_html", "lignes": "rows",
}

# Per-function overrides of KWARGS: "<new module>.<old name>" -> {old kwarg: new kwarg}.
KWARGS_BY_FUNCTION = {
    "connectors.eden.extraire_pays": {"pays_iso": "country_isos"},
    "connectors.eden.pays_vers_codes": {"pays_iso": "country_isos"},
    "probe.sonder": {"pays": "country"},
}

# New module (relative) -> {old name: new name}.
NAMES: dict[str, dict[str, str]] = {
    "connectors.eden": {
        "PAYS": "COUNTRIES", "LIBELLES": "TABLE_TITLES", "contient_donnees": "has_data",
        "parser_tableau": "parse_table", "extraire": "extract", "pays_vers_codes": "country_codes",
        "nouveau_client": "new_client", "extraire_pays": "extract_countries",
        "prefixe_serie": "series_prefix", "ligne_vers_observations": "row_to_observations",
        "ConnecteurEden": "EdenConnector",
    },
    "macro": {"extraire_serie": "extract_series", "eden_vers_cache": "eden_to_cache"},
    "probe": {
        "Extracteur": "Extractor", "resume": "summarize", "titre_attendu": "title_matches",
        "sonder": "probe", "rapport": "report",
    },
    "dbnomics_bceao": {
        "FOURNISSEUR": "PROVIDER", "JEUX": "DATASETS", "PIB_NOMINAL": "NOMINAL_GDP",
        "FICHIERS": "FILES", "TABLEAUX_A_BASE": "TABLES_WITH_BASE", "SANS_BASE": "NO_BASE",
        "ANNEES_RUPTURES": "BREAK_YEARS", "code_serie": "series_code", "connecteur": "connector",
        "lister_millesimes": "list_vintages", "chemin_millesime": "vintage_path",
        "telecharger_millesime": "download_vintage", "url_millesime": "vintage_url",
        "lire_export_brut": "read_raw_export", "millesimes_en_cache": "cached_vintages",
        "series_par_millesime": "series_by_vintage", "base_de": "base_of", "ruptures": "breaks",
        "formater_ruptures": "format_breaks", "COLONNES_TIDY": "TIDY_COLUMNS",
        "ecrire_tidy": "write_tidy", "ecrire_sha256sums": "write_sha256sums",
    },
    "dbnomics_cli": {"choisir": "select_vintages"},
    "figures": {
        "NOTE_LECTURE": "READING_NOTE", "tableau_long": "long_table", "donnees_long": "long_data",
        "sources_catalogue": "catalogue_sources", "figure_long": "long_figure",
        "pib_nominal_long": "nominal_gdp_long",
    },
    "aof": {
        "NOTE_LECTURE": "READING_NOTE", "lire": "read", "ecarts": "gaps", "MAX_PAS": "MAX_STEP",
        "figure_structure": "structure_figure", "donnees": "data_table",
        "finances_aof": "aof_finances",
    },
}


def warn(message: str, stacklevel: int = 3) -> None:
    """`DeprecationWarning` for a former name, only if `PPG_WARN_LEGACY` is set (not `0`)."""
    if os.environ.get("PPG_WARN_LEGACY", "0") not in ("", "0"):
        warnings.warn(message, DeprecationWarning, stacklevel=stacklevel)


def _wrap(old: str, new_obj: Callable, where: str) -> Callable:
    rel = where.removeprefix(PACKAGE + ".")
    renames = {**KWARGS, **KWARGS_BY_FUNCTION.get(f"{rel}.{old}", {})}

    @functools.wraps(new_obj)
    def wrapper(*args, **kwargs):
        kwargs = {renames.get(k, k): v for k, v in kwargs.items()}
        return new_obj(*args, **kwargs)

    wrapper.__name__ = old
    wrapper.__doc__ = f"Deprecated alias of `{where}.{new_obj.__name__}`."
    return wrapper


def getattr_for(module_name: str) -> Callable[[str], object]:
    """Module-level `__getattr__` that resolves the former French names of `module_name`."""
    rel = module_name.removeprefix(PACKAGE + ".")
    table = NAMES.get(rel, {})

    def __getattr__(name: str):
        if name not in table:
            raise AttributeError(f"module {module_name!r} has no attribute {name!r}")
        new = table[name]
        warn(f"{name} is deprecated: use {module_name}.{new}")
        obj = getattr(importlib.import_module(module_name), new)
        if callable(obj) and not isinstance(obj, type):
            return _wrap(name, obj, module_name)
        return obj

    return __getattr__


def new_module_name(old_fullname: str) -> str:
    """`socle_uemoa.connecteurs.eden` -> `ppg_core_uemoa.connectors.eden`."""
    rel = old_fullname.removeprefix(OLD_PACKAGE).lstrip(".")
    if not rel:
        return PACKAGE
    return f"{PACKAGE}.{MODULES.get(rel, rel)}"


# Commands, sub-commands and options (declared in pyproject.toml and the argparse parsers).
COMMANDS = {"socle-uemoa-sonder": "ppg-uemoa-probe", "socle-uemoa-dbnomics": "ppg-uemoa-dbnomics"}
CLI = {
    "ppg-uemoa-probe": {"--tableau": "--table", "--pays": "--country", "--debut": "--start",
                        "--fin": "--end", "--pas": "--step", "--dossier": "--dir",
                        "--rapport": "--report"},
    "ppg-uemoa-dbnomics": {"millesimes": "vintages", "telecharger": "download",
                           "ruptures": "breaks", "--tableau": "--table", "--pays": "--countries",
                           "--annuel": "--annual", "--tous-millesimes": "--all-vintages",
                           "--sortie": "--output"},
}


def rename_rows() -> list[tuple[str, str, str, str]]:
    """(kind, where, old, new) for every renamed item: the rename table."""
    rows = [("package", "", OLD_PACKAGE, PACKAGE)]
    rows += [("module", "", f"{OLD_PACKAGE}.{o}", f"{PACKAGE}.{n}") for o, n in MODULES.items()]
    rows += [("name", f"{PACKAGE}.{m}", o, n) for m, t in NAMES.items() for o, n in t.items()]
    rows += [("kwarg", "", o, n) for o, n in KWARGS.items()]
    rows += [("kwarg", f"{PACKAGE}.{f}", o, n) for f, t in KWARGS_BY_FUNCTION.items()
             for o, n in t.items()]
    rows += [("command", "", o, n) for o, n in COMMANDS.items()]
    rows += [("cli", c, o, n) for c, t in CLI.items() for o, n in t.items()]
    return rows


def write_table(path: str = "docs/notes/renommage/correspondance.csv") -> None:
    """Write the rename table (CSV: kind, where, old, new)."""
    import csv
    from pathlib import Path

    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(("kind", "where", "old", "new"))
        w.writerows(rename_rows())
