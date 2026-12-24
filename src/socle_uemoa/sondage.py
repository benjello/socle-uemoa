"""Sondage EDEN par fenêtres d'années, avec cache par fenêtre (contre l'instabilité du serveur).

EDEN (edenpub.bceao.int) est instable : la même requête rend tantôt les données, tantôt un tableau
vide ou une erreur. On procède donc par fenêtres (session fraîche par fenêtre) avec le helper
générique `socle.fenetres.extraire_par_fenetres` :

- chaque extraction **valide** (titre attendu + au moins un nombre) est mise en cache
  (`<dossier>/<idTab>-<pays>-<debut>-<fin>.json`, date de capture) ;
- une fenêtre déjà capturée n'est **jamais** re-sollicitée ; les fenêtres vides sont retentées au
  passage suivant.

Ce sondage NE détecte PAS les changements de base : EDEN garde des codes de série constants et
rend tout l'historique (1960-dernière année) dans la base courante. Les rebasages se lisent entre
millésimes : voir `socle_uemoa.dbnomics_bceao` et `socle.millesimes`.

    uv run socle-uemoa-sonder --tableau 3 --pays SN --pas 5 --dossier corpus/bceao/cache
    uv run socle-uemoa-sonder --tableau 3 --pays SN --rapport   # cache seul, sans réseau
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from pathlib import Path

from ppg_core import fenetres

from .connecteurs import eden

Extracteur = Callable[[list[str], str, int, int], list[list[str]]]


def _nombre(c: str) -> bool:
    return eden._valeur(c) is not None


def resume(lignes: list[list[str]]) -> dict:
    """Titre, codes de variables renseignées et années renseignées (union) d'un tableau EDEN."""
    entete = next((l for l in lignes if l and l[0] == "CODE"), None)
    titre = " ".join(lignes[0]) if lignes else ""
    if not entete:
        return {"titre": titre, "codes": [], "annees": []}
    annees = [int(x) for x in entete[2:] if x.strip().isdigit()]
    codes, couvertes = [], set()
    for l in lignes[lignes.index(entete) + 1:]:
        if not l or l[0] == "CODE":
            break
        vals = l[2:2 + len(annees)]
        if any(_nombre(v) for v in vals):
            codes.append(l[0])
            couvertes |= {a for a, v in zip(annees, vals) if _nombre(v)}
    return {"titre": titre, "codes": codes, "annees": sorted(couvertes)}


def titre_attendu(idtab: str, lignes: list[list[str]]) -> bool:
    """Vrai si le titre du rapport correspond au libellé officiel du tableau demandé."""
    attendu = eden.LIBELLES.get(idtab, "").lower()[:20]
    titre = " ".join(lignes[0]).lower() if lignes else ""
    return bool(attendu) and attendu in titre


def sonder(pays: str, idtab: str, *, debut: int = 1960, fin: int = 2024, pas: int = 5,
           dossier: str | Path, reseau: bool = True, pause: float = 4.0,
           extracteur: Extracteur | None = None, **kw) -> list[fenetres.ResultatFenetre]:
    """Parcourt `[debut, fin]` par fenêtres pour un pays (ISO) et un tableau EDEN, avec cache.

    `extracteur(pays_iso, idtab, d, f)` : par défaut `eden.extraire_pays` (réseau) ; injectable
    pour les tests. `kw` est transmis à `socle.fenetres.extraire_par_fenetres` (`dormir`,
    `maintenant`…). Les données mises en cache sont les lignes du tableau ; `meta` = `resume`.
    """
    ext = extracteur or (lambda p, t, d, f: eden.extraire_pays([p], t, d, f))
    return fenetres.extraire_par_fenetres(
        lambda d, f: ext(pays.upper(), idtab, d, f),
        cle=f"{idtab}-{pays.upper()}", dossier=dossier, debut=debut, fin=fin, pas=pas,
        valide=lambda l: eden.contient_donnees(l) and titre_attendu(idtab, l),
        meta=resume, reseau=reseau, pause=pause, **kw)


def rapport(resultats: list[fenetres.ResultatFenetre]) -> list[str]:
    """Une ligne par fenêtre : années couvertes, nombre de variables, provenance."""
    out = []
    for r in resultats:
        if r.vide:
            etat = "(absent du cache)" if r.provenance == fenetres.ABSENT else "VIDE"
            out.append(f"{r.debut}-{r.fin}  {etat}")
            continue
        m = r.meta or resume(r.donnees)
        an = m.get("annees", [])
        couv = f"{an[0]}-{an[-1]} ({len(an)} an.)" if an else "VIDE"
        out.append(f"{r.debut}-{r.fin}  {couv:18} {len(m.get('codes', [])):3} var.  "
                   f"[{r.provenance}]")
    return out


def main() -> None:
    p = argparse.ArgumentParser(description="Sondage EDEN par fenêtres, avec cache par fenêtre.")
    p.add_argument("--tableau", default="3")
    p.add_argument("--pays", default="SN")
    p.add_argument("--debut", type=int, default=1960)
    p.add_argument("--fin", type=int, default=2024)
    p.add_argument("--pas", type=int, default=5)
    p.add_argument("--pause", type=float, default=4.0)
    p.add_argument("--dossier", type=Path, default=Path("corpus/bceao/cache"))
    p.add_argument("--rapport", action="store_true", help="cache seul, aucune requête")
    a = p.parse_args()
    res = sonder(a.pays, a.tableau, debut=a.debut, fin=a.fin, pas=a.pas, dossier=a.dossier,
                 reseau=not a.rapport, pause=a.pause)
    print("\n".join(rapport(res)))


if __name__ == "__main__":
    main()
