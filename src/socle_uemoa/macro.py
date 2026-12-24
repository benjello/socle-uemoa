"""socle_uemoa.macro — comptabilité nationale : extraire une série macro UEMOA d'EDEN vers le cache.

Pont entre `socle_uemoa.connecteurs.eden` (BCEAO, 8 pays UEMOA) et `socle.cache` (snapshot
versionné, générique). Déplacé depuis `socle.macro` (désormais déprécié) sans changement de
comportement.
`eden_vers_cache` rejoue le flux EDEN pour un pays et un tableau (idTab), sélectionne UNE ligne
(un indicateur) et écrit son instantané `periode/valeur/base/source`.

idTab utiles : 3 = PIB nominal, 17 = PIB réel (prix constants), 2 = TOFE, 5 = IPC annuel.

EDEN est instable (le connecteur retente déjà) ; si la série revient vide, on **lève une erreur
claire** plutôt que d'écrire un snapshot vide.
"""

from __future__ import annotations

from pathlib import Path

from ppg_core import cache

from .connecteurs import eden


def _nombre(cell: str) -> float | None:
    """Cellule EDEN -> float, ou None si ce n'est pas un nombre (« - », vide…)."""
    c = (cell or "").strip()
    if c in ("", "-"):
        return None
    try:
        return float(c.replace(" ", "").replace("\u202f", "").replace(",", "."))
    except ValueError:
        return None


def _entete(lignes: list[list[str]]) -> int:
    """Indice de la ligne d'en-tête (celle qui commence par « CODE »)."""
    for i, l in enumerate(lignes):
        if l and l[0].strip().upper() == "CODE":
            return i
    raise ValueError("tableau EDEN sans ligne d'en-tête « CODE » (rapport vide ou inattendu)")


def extraire_serie(lignes: list[list[str]], *, code: str | None = None,
                   libelle: str | None = None, base: str | None = None,
                   source: str = "EDEN (BCEAO)") -> list[dict]:
    """Transforme un tableau EDEN (déjà parsé) en lignes de cache pour UNE série. Fonction pure.

    Sélection de la ligne-indicateur : par `code` (1re colonne), ou par `libelle` (sous-chaîne,
    insensible à la casse) ; à défaut, s'il n'y a qu'une seule ligne de données, celle-ci.
    Lève `ValueError` (message listant les lignes disponibles) si la sélection est ambiguë ou
    vide, ou si la ligne retenue ne porte aucune valeur numérique.
    """
    i = _entete(lignes)
    annees = [a.strip() for a in lignes[i][2:]]
    donnees = [l for l in lignes[i + 1:] if l and l[0].strip().upper() != "CODE" and len(l) >= 3]
    if not donnees:
        raise ValueError("tableau EDEN sans ligne de données")

    def dispo() -> str:
        return "; ".join(f"{l[0]!r} ({l[1]})" if len(l) > 1 else repr(l[0]) for l in donnees)

    if code is not None:
        choix = [l for l in donnees if l[0].strip() == code.strip()]
    elif libelle is not None:
        choix = [l for l in donnees if len(l) > 1 and libelle.lower() in l[1].lower()]
    elif len(donnees) == 1:
        choix = donnees
    else:
        raise ValueError(f"plusieurs lignes dans le tableau EDEN, préciser code/libelle : {dispo()}")
    if len(choix) != 1:
        raise ValueError(f"sélection (code={code!r}, libelle={libelle!r}) -> {len(choix)} "
                         f"ligne(s) sur : {dispo()}")

    ligne = choix[0]
    sortie: list[dict] = []
    for annee, cellule in zip(annees, ligne[2:]):
        v = _nombre(cellule)
        if v is None:
            continue
        sortie.append({"periode": annee, "valeur": f"{v:g}",
                       "base": base or "", "source": source})
    if not sortie:
        raise ValueError(f"ligne EDEN retenue sans valeur numérique ({ligne[:2]})")
    return sortie


def eden_vers_cache(pays_iso: str, idtab: str, debut: int, fin: int, serie_id: str,
                    dossier: str | Path = "data/seriescache", *,
                    base: str | None = None, code: str | None = None,
                    libelle: str | None = None, source: str = "EDEN (BCEAO)") -> Path:
    """Extrait une série macro d'un pays UEMOA via EDEN et l'écrit en snapshot (`socle.cache`).

    `pays_iso` : code ISO alpha-2 (ex. « SN »). `idtab` : 3 (PIB nominal), 17 (PIB réel),
    2 (TOFE), 5 (IPC)… `code`/`libelle` sélectionnent la ligne-indicateur (cf. `extraire_serie`).

    Lève `RuntimeError` si EDEN ne renvoie rien (serveur instable) : on n'écrit jamais un
    snapshot vide. Renvoie le chemin du CSV écrit.
    """
    lignes = eden.extraire_pays([pays_iso], idtab, debut, fin)
    if not lignes:
        raise RuntimeError(
            f"EDEN n'a renvoyé aucun tableau (pays={pays_iso}, idTab={idtab}, {debut}-{fin}) — "
            "serveur instable : réessayer plus tard, snapshot non écrit.")
    cache_lignes = extraire_serie(lignes, code=code, libelle=libelle, base=base, source=source)
    return cache.ecrire(serie_id, cache_lignes, dossier)
