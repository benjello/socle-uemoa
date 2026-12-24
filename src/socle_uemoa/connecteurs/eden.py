"""Connecteur EDEN (base économique et financière de la BCEAO), 8 pays UEMOA.

edenpub.bceao.int n'offre pas d'API : les données passent par un flux de formulaires à état de
session. On rejoue la séquence d'un navigateur :

    1. GET  index.php            -> cookie PHPSESSID
    2. POST tableauPredefini.php -> choisit le tableau (idTab), pose l'état serveur
    3. POST rapportPredefini.php -> génère le rapport ; on parse le tableau HTML

ATTENTION — le serveur est instable : la même requête peut renvoyer les données complètes puis un
tableau vide (ou une erreur). On retente tant qu'aucun nombre n'apparaît ; un appelant sérieux met
en cache chaque extraction réussie plutôt que de re-solliciter EDEN. Les codes de série sont
constants et une requête 1960-dernière année rend tout l'historique dans la base COURANTE : les
changements de base ne se lisent qu'entre millésimes (versions successives des exports) : voir
`socle_uemoa.dbnomics_bceao` (exports EDEN versionnés par DBnomics) et `socle.millesimes`.

Codes de série : `<préfixe pays><code variable>`, le préfixe étant la lettre EDEN du pays
triplée (ex. `KKK` + `SR1015A0BP` = PIB nominal du Sénégal) — cf. `prefixe_serie`.

`ConnecteurEden` implémente le protocole générique `socle.connecteurs.interface.ConnecteurSeries`.
"""

from __future__ import annotations

import html
import re
import time

import httpx
from ppg_core.connecteurs.interface import Observation, SerieExtraite

BASE = "https://edenpub.bceao.int"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"

# Codes pays EDEN (clé = ISO 3166-1 alpha-2).
PAYS = {"BJ": "B", "BF": "C", "CI": "A", "GW": "S", "ML": "D",
        "NE": "H", "SN": "K", "TG": "T", "UEMOA": "Z"}

# idTab -> libellé officiel ; sert aussi à vérifier que le rapport renvoyé est le bon.
LIBELLES = {
    "2": "TABLEAU DES OPERATIONS FINANCIERES DE L'ETAT",
    "3": "PIB ET SES EMPLOIS EN VALEUR NOMINALE",
    "5": "INDICE DES PRIX A LA CONSOMMATION ANNUEL",
    "6": "SITUATION DES INSTITUTIONS MONETAIRES",
    "15": "BALANCE DES PAIEMENTS 5eme EDITION",
    "17": "PIB ET SES EMPLOIS A PRIX CONSTANT",
    "18": "BALANCE DES PAIEMENTS 6eme EDITION",
    "30": "TAUX DE CHANGE ANNUEL",
    "38": "DETTE PUBLIQUE EXTERIEURE",
    "39": "PRINCIPAUX INDICATEURS MACROECONOMIQUES",
    "40": "SITUATION DE LA BANQUE CENTRALE",
    "46": "POSITION EXTERIEURE GLOBALE (PEG)",
    "48": "AGREGATS DE MONNAIE  - MSMF 2000",
}


def _nombre(cell: str) -> bool:
    c = cell.strip()
    if c in ("", "-"):
        return False
    try:
        float(c.replace(" ", "").replace("\u202f", "").replace(",", "."))
        return True
    except ValueError:
        return False


def contient_donnees(lignes: list[list[str]]) -> bool:
    """Vrai si le tableau porte au moins un nombre (hors ligne d'en-tête 'CODE')."""
    for l in lignes:
        if not l or l[0] == "CODE":
            continue
        if any(_nombre(c) for c in l[2:]):
            return True
    return False


def parser_tableau(html_rapport: str) -> list[list[str]]:
    """Transforme le tableau HTML du rapport en lignes de cellules."""
    lignes = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html_rapport, re.DOTALL):
        cells = [
            re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
            for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.DOTALL)
        ]
        cells = [c for c in cells if c]
        if cells:
            lignes.append(cells)
    return lignes


def _post(client: httpx.Client, url: str, data: dict, referer: str, essais: int):
    for n in range(1, essais + 1):
        try:
            r = client.post(url, data=data, headers={"Referer": referer})
            if r.status_code == 200 and r.text.strip():
                return r
        except httpx.HTTPError:
            pass
        if n < essais:
            time.sleep(3 * n)
    return None


def extraire(client: httpx.Client, idtab: str, codes: list[str], debut: int, fin: int,
             freq: str = "A", essais: int = 5) -> list[list[str]]:
    """Rejoue le flux EDEN et renvoie le tableau (liste de lignes de cellules).

    `codes` sont des codes EDEN (ex. ['K'] pour le Sénégal) ; passer par `pays_vers_codes`.
    """
    libelle = LIBELLES.get(idtab, "")
    for n in range(1, essais + 1):
        try:
            if client.get(f"{BASE}/").status_code == 200:
                break
        except httpx.HTTPError:
            pass
        time.sleep(3 * n)
    if _post(client, f"{BASE}/tableauPredefini.php", {
            "frequence": freq, "idTab": idtab, "libelleTab": libelle,
            "paysUemoa": codes[0], "export": "no"}, f"{BASE}/", essais) is None:
        return []
    params = f"{freq}*{';'.join(codes)}*{debut}*{fin}*0*l"
    data = {"idTab": idtab, "frequence": freq, "params": params, "metadonnee": "0"}
    for c in codes:
        data[c] = c
    lignes: list[list[str]] = []
    for n in range(1, essais + 1):
        r = _post(client, f"{BASE}/rapportPredefini.php", data,
                  f"{BASE}/tableauPredefini.php", essais)
        lignes = parser_tableau(r.text) if r is not None else []
        if contient_donnees(lignes):
            return lignes
        if n < essais:
            time.sleep(3 * n)
            client.get(f"{BASE}/")
            _post(client, f"{BASE}/tableauPredefini.php", {
                "frequence": freq, "idTab": idtab, "libelleTab": libelle,
                "paysUemoa": codes[0], "export": "no"}, f"{BASE}/", essais)
    return lignes


def pays_vers_codes(pays_iso: list[str]) -> list[str]:
    """['SN','CI'] -> ['K','A']. Lève KeyError si un code pays est inconnu."""
    return [PAYS[p.upper()] for p in pays_iso]


def nouveau_client(verify: bool = False) -> httpx.Client:
    """Client httpx préconfiguré pour EDEN (verify=False : chaîne TLS parfois incomplète)."""
    return httpx.Client(timeout=60, follow_redirects=True, verify=verify,
                        headers={"User-Agent": UA})


def extraire_pays(pays_iso: list[str], idtab: str, debut: int, fin: int,
                  freq: str = "A") -> list[list[str]]:
    """Raccourci : ouvre un client, extrait pour des pays ISO, ferme le client."""
    with nouveau_client() as client:
        return extraire(client, idtab, pays_vers_codes(pays_iso), debut, fin, freq)


def prefixe_serie(pays_iso: str) -> str:
    """Préfixe pays des codes de série EDEN/DBnomics : lettre EDEN triplée ('SN' -> 'KKK')."""
    return PAYS[pays_iso.upper()] * 3


def _valeur(cell: str) -> float | None:
    c = (cell or "").strip()
    if c in ("", "-"):
        return None
    try:
        return float(c.replace(" ", "").replace("\u202f", "").replace("\xa0", "").replace(",", "."))
    except ValueError:
        return None


def ligne_vers_observations(lignes: list[list[str]], code: str) -> tuple[Observation, ...]:
    """Observations d'une ligne-indicateur (`code` exact, ou suffixe sans préfixe pays). Pur."""
    entete = next((l for l in lignes if l and l[0].strip().upper() == "CODE"), None)
    if entete is None:
        return ()
    annees = [a.strip() for a in entete[2:]]
    for l in lignes[lignes.index(entete) + 1:]:
        if l and (l[0].strip() == code or l[0].strip()[3:] == code):
            return tuple(Observation(a, v) for a, c in zip(annees, l[2:])
                         if (v := _valeur(c)) is not None)
    return ()


class ConnecteurEden:
    """Connecteur EDEN pour un pays, conforme à `ConnecteurSeries`.

    `indicateur` = `"<idTab>:<code>"`, `code` étant le code de série complet (`KKKSR1015A0BP`)
    ou sans préfixe pays (`SR1015A0BP`). `base` : base des comptes nationaux si l'appelant la
    connaît (EDEN ne l'indique pas ; c'est la base COURANTE au moment de l'extraction).
    """

    def __init__(self, pays_iso: str, *, base: str | None = None, freq: str = "A",
                 extracteur=None) -> None:
        self.pays = pays_iso.upper()
        self.base, self.freq = base, freq
        self.source = "BCEAO, base EDEN"
        self._extraire = extracteur or extraire_pays

    def extraire(self, indicateur: str, debut: int, fin: int) -> SerieExtraite:
        idtab, sep, code = indicateur.partition(":")
        if not sep or not idtab or not code:
            raise ValueError(f"indicateur EDEN attendu sous la forme '<idTab>:<code>' : {indicateur!r}")
        lignes = self._extraire([self.pays], idtab, debut, fin, self.freq)
        return SerieExtraite(ligne_vers_observations(lignes, code), source=self.source,
                             base=self.base, indicateur=indicateur)
