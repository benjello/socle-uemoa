"""BCEAO via DBnomics : séries EDEN courantes (API) et millésimes historiques (exports bruts).

Ce module porte le **propre à la BCEAO** ; le générique est dans le socle
(`socle.connecteurs.dbnomics` pour l'API, `socle.millesimes` pour la comparaison de millésimes).

Deux accès :

1. **API DBnomics** (dernière version) : fournisseur `BCEAO`, un jeu par tableau EDEN (`JEUX`),
   code de série = préfixe pays + code variable (`AAASR1015A0BP` = PIB nominal, Côte d'Ivoire).
   → `connecteur(idtab)` renvoie un `socle.connecteurs.dbnomics.ConnecteurDBnomics`.

2. **Exports bruts versionnés** (millésimes) : le fetcher DBnomics moissonne EDEN (1960 → dernière
   année d'un seul tenant) et versionne chaque export dans le dépôt git
   `dbnomics-source-data/bceao-source-data` (git.nomics.world). **Chaque commit = un millésime
   EDEN.** C'est là que se lisent les changements de base : EDEN remplace la série par la nouvelle
   base (rétropolée sur une partie de l'historique, raccordée sans l'annoncer à l'ancienne avant).
   → `lister_millesimes`, `telecharger_millesime` (cache par millésime, jamais re-téléchargé),
   `lire_export_brut`, `series_par_millesime` (à passer à `socle.millesimes.comparer`).

`BASES` / `base_de` : table des segments de base par pays et par millésime, établie par
comparaison des millésimes (analyse du 2026-12-04, dépôt `sources-afrique-ouest`,
`docs/notes/backlog-stats.md`). Les années de base « anciennes » (CI 1996, ML 1997) ne figurent
pas dans EDEN et restent **à confirmer** par l'ANStat / l'INSTAT. Sénégal : non encore analysé.
"""

from __future__ import annotations

import re
import warnings
from pathlib import Path
from urllib.parse import quote

import httpx
from ppg_core.connecteurs.dbnomics import ConnecteurDBnomics

from .connecteurs import eden

FOURNISSEUR = "BCEAO"

# idTab EDEN -> code du jeu DBnomics (vérifié sur api.db.nomics.world/v22/datasets/BCEAO,
# 2026-12-04 : libellés identiques à eden.LIBELLES).
JEUX = {
    "2": "TOFE",
    "3": "PIBN",
    "5": "IHPC",
    "15": "BDP5",
    "17": "PIBC",
    "18": "BDP6",
    "30": "TC_A",
    "38": "DPE",
    "39": "IMECO",
    "46": "PEG",
}

# Codes variables utiles (sans préfixe pays).
PIB_NOMINAL = "SR1015A0BP"

# Dépôt git des exports bruts (millésimes).
SOURCE_DATA_API = ("https://git.nomics.world/api/v4/projects/"
                   "dbnomics-source-data%2Fbceao-source-data")
SOURCE_DATA_WEB = "https://git.nomics.world/dbnomics-source-data/bceao-source-data/-/blob"
FICHIERS = {
    "2": "A_2_TABLEAU_DES_OPERATIONS_FINANCIERES_DE_L'ETAT.csv",
    "3": "A_3_PIB_ET_SES_EMPLOIS_EN_VALEUR_NOMINALE.csv",
    "5": "A_5_INDICE_DES_PRIX_A_LA_CONSOMMATION_ANNUEL.csv",
    "17": "A_17_PIB_ET_SES_EMPLOIS_A_PRIX_CONSTANT.csv",
    "39": "A_39_PRINCIPAUX_INDICATEURS_MACROECONOMIQUES.csv",
}
# Tableaux dont les segments de base sont connus (comptes nationaux) ; pour les autres, la colonne
# `base` du « tidy » prend le libellé de SANS_BASE (ou « sans objet »).
TABLEAUX_A_BASE = ("3", "17")
SANS_BASE = {"2": "sans objet (TOFE)", "5": "indice (base non écrite dans EDEN)"}
# Années affichées par défaut dans la matrice de ruptures.
ANNEES_RUPTURES = (1985, 1989, 1990, 1995, 1999, 2000, 2005, 2010, 2013, 2014, 2015, 2018, 2020,
                   2022, 2023)
UA = "socle-uemoa/0.1 (recherche)"

# Segments de base par pays et millésime (date du commit, AAAA-MM-JJ) : (annee_min, annee_max,
# libellé). Le PIB à prix constants (A_17) n'est PAS aux prix de l'année de base (« Base 100 =
# 2008 » côté DBnomics) : n'en utiliser que des taux de croissance internes à un segment.
BASES: list[dict] = [
    # Côte d'Ivoire : ancienne base jusqu'au millésime du 2020-03-11 ; millésime transitoire du
    # 2020-08-19 ; à partir du 2020-10-24, base 2015 rétropolée de 1990, raccordée avant.
    {"pays": "CI", "de": "0000-00-00", "a": "2020-03-11", "segments": [
        (1960, 1989, "ancienne série (avant 1990, base non documentée)"),
        (1990, 2100, "ancienne base (1996 ? à confirmer)")]},
    {"pays": "CI", "de": "2020-03-12", "a": "2020-10-23", "segments": [
        (1960, 2100, "millésime transitoire, non fiable")]},
    {"pays": "CI", "de": "2020-10-24", "a": "9999-99-99", "segments": [
        (1960, 1989, "ancienne série raccordée (non rebasée)"), (1990, 2100, "base 2015")]},
    # Mali : ancienne base jusqu'au 2025-01-18 ; à partir du 2025-01-30, base 2015 de 2014 à la
    # fin, ancienne série conservée jusqu'en 2013 sans rétropolation (saut 2013 -> 2014).
    {"pays": "ML", "de": "0000-00-00", "a": "2020-03-11", "segments": [
        (1960, 2100, "ancienne base (1997 ? à confirmer)")]},
    {"pays": "ML", "de": "2020-03-12", "a": "2020-10-23", "segments": [
        (1960, 2100, "millésime transitoire, non fiable")]},
    {"pays": "ML", "de": "2020-10-24", "a": "2025-01-18", "segments": [
        (1960, 2100, "ancienne base (1997 ? à confirmer)")]},
    {"pays": "ML", "de": "2025-01-30", "a": "9999-99-99", "segments": [
        (1960, 2013, "ancienne base raccordée (non rebasée)"), (2014, 2100, "base 2015")]},
]


# --- 1. API DBnomics (dernière version) --------------------------------------------------

def code_serie(pays_iso: str, code_variable: str) -> str:
    """('CI', 'SR1015A0BP') -> 'AAASR1015A0BP'."""
    return eden.prefixe_serie(pays_iso) + code_variable


def connecteur(idtab: str, *, base: str | None = None,
               client: httpx.Client | None = None) -> ConnecteurDBnomics:
    """Connecteur DBnomics (générique, du socle) pour un tableau EDEN ; indicateur = code série."""
    if idtab not in JEUX:
        raise KeyError(f"tableau EDEN {idtab!r} sans jeu DBnomics connu ({sorted(JEUX)})")
    return ConnecteurDBnomics(FOURNISSEUR, JEUX[idtab], base=base, client=client,
                              source=f"BCEAO, base EDEN, via DBnomics ({FOURNISSEUR}/{JEUX[idtab]})")


# --- 2. exports bruts versionnés (millésimes) --------------------------------------------

def _client() -> httpx.Client:
    return httpx.Client(timeout=60, headers={"User-Agent": UA}, follow_redirects=True)


def lister_millesimes(idtab: str, client: httpx.Client | None = None) -> list[dict]:
    """Commits du dépôt source-data touchant l'export du tableau : [{sha, date}], récent d'abord."""
    c = client or _client()
    res, page = [], 1
    try:
        while True:
            r = c.get(f"{SOURCE_DATA_API}/repository/commits",
                      params={"path": FICHIERS[idtab], "per_page": 100, "page": page})
            r.raise_for_status()
            lot = r.json()
            if not lot:
                break
            res += [{"sha": x["short_id"], "date": x["committed_date"][:10]} for x in lot]
            page += 1
    finally:
        if client is None:
            c.close()
    return res


def chemin_millesime(dossier: str | Path, idtab: str, date: str, sha: str) -> Path:
    return Path(dossier) / f"A_{idtab}_{date}_{sha}.csv"


def telecharger_millesime(idtab: str, date: str, sha: str, dossier: str | Path,
                          client: httpx.Client | None = None) -> tuple[Path, bool]:
    """Télécharge l'export brut d'un millésime s'il n'est pas en cache. Renvoie (chemin, écrit ?).

    Un millésime en cache n'est JAMAIS re-téléchargé (un commit git est immuable).
    """
    p = chemin_millesime(dossier, idtab, date, sha)
    if p.exists():
        return p, False
    c = client or _client()
    try:
        r = c.get(f"{SOURCE_DATA_API}/repository/files/{quote(FICHIERS[idtab], safe='')}/raw",
                  params={"ref": sha})
        r.raise_for_status()
    finally:
        if client is None:
            c.close()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(r.content)
    return p, True


def url_millesime(idtab: str, sha: str) -> str:
    """Lien web (provenance) vers l'export brut d'un millésime."""
    return f"{SOURCE_DATA_WEB}/{sha}/{quote(FICHIERS[idtab])}"


def lire_export_brut(texte: str) -> list[dict]:
    """Parse un export EDEN brut (`;`, décimale `,`, `-` = vide), blocs par pays. Pur.

    Renvoie une ligne par (code, année) : `{code, pays, variable, unite, source_nat, annee,
    valeur, titre}`.
    """
    prefixes = {eden.prefixe_serie(p): p for p in eden.PAYS}
    titre, entete, res = "", None, []
    for ligne in texte.splitlines():
        cell = ligne.split(";")
        if not titre and ligne.strip():
            titre = ligne.strip()
        if cell[0] == "CODE":
            entete = cell
            continue
        if entete and len(cell) > 7 and cell[0][:3] in prefixes:
            d = dict(zip(entete, cell))
            unite = f"{d.get('MAGNITUDE', '').strip()} {d.get('UNITE DE MESURE', '').strip()}"
            for col, val in d.items():
                if re.fullmatch(r"\d{4}", col):
                    v = eden._valeur(val)
                    if v is not None:
                        res.append({"code": cell[0], "pays": prefixes[cell[0][:3]],
                                    "variable": cell[1].strip(), "unite": unite.strip(),
                                    "source_nat": d.get("SOURCE", "").strip(),
                                    "annee": int(col), "valeur": v, "titre": titre})
    return res


def millesimes_en_cache(dossier: str | Path, idtab: str) -> list[tuple[str, str, Path]]:
    """[(date, sha, chemin)] des exports en cache pour un tableau, par date croissante."""
    res = []
    for p in sorted(Path(dossier).glob(f"A_{idtab}_*.csv")):
        m = re.fullmatch(rf"A_{idtab}_(\d{{4}}-\d\d-\d\d)_(\w+)\.csv", p.name)
        if m:
            res.append((m.group(1), m.group(2), p))
    return res


def series_par_millesime(dossier: str | Path, idtab: str, pays_iso: str,
                         code_variable: str = PIB_NOMINAL) -> dict[str, dict[str, float]]:
    """{millésime: {année: valeur}} d'une série à travers les exports en cache (hors réseau).

    Clé de millésime : `AAAA-MM-JJ_<sha>` (tri chronologique). À passer à
    `socle.millesimes.comparer` / `matrice_md` pour faire apparaître rebasages et raccords.
    """
    code = code_serie(pays_iso, code_variable)
    out: dict[str, dict[str, float]] = {}
    for date, sha, p in millesimes_en_cache(dossier, idtab):
        texte = p.read_bytes().decode("utf-8", errors="replace")
        v = {str(r["annee"]): r["valeur"] for r in lire_export_brut(texte) if r["code"] == code}
        if v:
            out[f"{date}_{sha}"] = v
    return out


def base_de(pays_iso: str, millesime: str, annee: int) -> str:
    """Libellé du segment de base d'une observation (pays, millésime AAAA-MM-JJ, année)."""
    m = millesime[:10]
    for b in BASES:
        if b["pays"] == pays_iso.upper() and b["de"] <= m <= b["a"]:
            for lo, hi, lib in b["segments"]:
                if lo <= annee <= hi:
                    return lib
    return "non identifiée"


# --- 3. matrice de ruptures et export « tidy » (purs, hors réseau) ---------------------------

def ruptures(dossier: str | Path, idtab: str, pays_iso: str, code_variable: str = PIB_NOMINAL,
             annees: tuple[int, ...] | list[int] = ANNEES_RUPTURES
             ) -> list[tuple[str, dict[int, float]]]:
    """Matrice millésime × année d'un agrégat : [(date, {année: valeur})], date croissante.

    Seules les `annees` demandées sont gardées ; tous les
    millésimes en cache sont listés (valeurs vides si la série y est absente : lacune visible). C'est ici
    que le changement de base « saute aux yeux » (niveau qui change d'un millésime à l'autre).
    Pour les plages révisées, voir `series_par_millesime` + `socle.millesimes.comparer`.
    """
    voulues = set(annees)
    code = code_serie(pays_iso, code_variable)
    out = []
    for date, _sha, p in millesimes_en_cache(dossier, idtab):
        texte = p.read_bytes().decode("utf-8", errors="replace")
        serie = {r["annee"]: r["valeur"] for r in lire_export_brut(texte) if r["code"] == code}
        out.append((date, {a: v for a, v in serie.items() if a in voulues}))
    return out


def formater_ruptures(lignes: list[tuple[str, dict[int, float]]],
                      annees: tuple[int, ...] | list[int] = ANNEES_RUPTURES) -> str:
    """Texte aligné de la matrice (« - » si absent)."""
    tete = "millesime  " + " ".join(f"{a:>8}" for a in annees)
    corps = [f"{d} " + " ".join(f"{v[a]:8.0f}" if a in v else f"{'-':>8}" for a in annees)
             for d, v in lignes]
    return "\n".join([tete, *corps])


COLONNES_TIDY = ("pays", "tableau", "code", "variable", "base", "annee", "valeur", "unite",
                 "millesime_eden", "source")


def tidy(dossier: str | Path, idtabs: list[str], pays: list[str],
         tous_millesimes: bool = False) -> list[dict]:
    """Lignes « tidy » multi-tableaux (colonnes `COLONNES_TIDY`), base par segment.

    Par défaut le dernier millésime en cache de chaque tableau ; `tous_millesimes` : tous.
    `source` porte l'URL du commit. Un tableau sans export en cache est ignoré (le CLI le signale) ; `FileNotFoundError` si
    aucun des tableaux n'a d'export.
    """
    voulus = {p.upper() for p in pays}
    lignes, manquants = [], []
    for t in idtabs:
        lots = millesimes_en_cache(dossier, t)
        if not lots:
            manquants.append(t)
            continue
        for date, sha, p in (lots if tous_millesimes else lots[-1:]):
            texte = p.read_bytes().decode("utf-8", errors="replace")
            for r in lire_export_brut(texte):
                if r["pays"] not in voulus:
                    continue
                base = (base_de(r["pays"], date, r["annee"]) if t in TABLEAUX_A_BASE
                        else SANS_BASE.get(t, "sans objet"))
                lignes.append({
                    "pays": r["pays"], "tableau": int(t), "code": r["code"],
                    "variable": r["variable"], "base": base, "annee": r["annee"],
                    "valeur": r["valeur"],
                    "unite": r["unite"] or ("indice" if t == "5" else "milliards FCFA"),
                    "millesime_eden": date,
                    "source": f"BCEAO EDEN via DBnomics, {url_millesime(t, sha)}"})
    if manquants and len(manquants) == len(idtabs):
        raise FileNotFoundError(f"aucun export en cache pour {manquants} dans {dossier}")
    if manquants:
        warnings.warn(f"tableaux sans export en cache, ignorés : {manquants}", stacklevel=2)
    return lignes


def ecrire_tidy(lignes: list[dict], sortie: str | Path) -> Path:
    """Écrit les lignes en CSV (en-tête fixe `COLONNES_TIDY`, même vide)."""
    import csv
    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with sortie.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(COLONNES_TIDY))
        w.writeheader()
        w.writerows(lignes)
    return sortie


def ecrire_sha256sums(dossier: str | Path) -> Path:
    """`SHA256SUMS` des exports en cache (empreinte d'intégrité du corpus)."""
    import hashlib
    d = Path(dossier)
    lignes = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}"
              for p in sorted(d.glob("A_*.csv"))]
    out = d / "SHA256SUMS"
    out.write_text("\n".join(lignes) + "\n")
    return out
