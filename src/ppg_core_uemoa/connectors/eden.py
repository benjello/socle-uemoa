"""EDEN connector (BCEAO economic and financial database), 8 WAEMU (UEMOA) countries.

edenpub.bceao.int offers no API: data go through a session-stateful sequence of forms. We replay
what a browser does:

    1. GET  index.php            -> PHPSESSID cookie
    2. POST tableauPredefini.php -> selects the table (idTab), sets the server state
    3. POST rapportPredefini.php -> builds the report; we parse its HTML table

WARNING — the server is unstable: the same request may return the full data, then an empty table
(or an error). We retry until a number shows up; a serious caller caches every successful
extraction rather than hitting EDEN again. Series codes are constant, and a request from 1960 to
the last year returns the whole history in the CURRENT base: base changes can only be read across
vintages (successive versions of the exports): see `ppg_core_uemoa.dbnomics_bceao` (EDEN exports
versioned by DBnomics) and `ppg_core.millesimes`.

Series codes: `<country prefix><variable code>`, the prefix being the country's EDEN letter
tripled (e.g. `KKK` + `SR1015A0BP` = nominal GDP of Senegal) — see `series_prefix`.

`EdenConnector` implements the generic protocol `ppg_core.connecteurs.interface.ConnecteurSeries`.
"""

from __future__ import annotations

import html
import re
import time

import httpx
from ppg_core.connecteurs.interface import Observation, SerieExtraite

from .. import _legacy

BASE = "https://edenpub.bceao.int"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"

# EDEN country codes (key = ISO 3166-1 alpha-2).
COUNTRIES = {"BJ": "B", "BF": "C", "CI": "A", "GW": "S", "ML": "D",
             "NE": "H", "SN": "K", "TG": "T", "UEMOA": "Z"}

# idTab -> official title (as written by the server); also used to check the returned report.
TABLE_TITLES = {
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


def _is_number(cell: str) -> bool:
    c = cell.strip()
    if c in ("", "-"):
        return False
    try:
        float(c.replace(" ", "").replace("\u202f", "").replace(",", "."))
        return True
    except ValueError:
        return False


def has_data(rows: list[list[str]]) -> bool:
    """True if the table holds at least one number (header row 'CODE' excluded)."""
    for r in rows:
        if not r or r[0] == "CODE":
            continue
        if any(_is_number(c) for c in r[2:]):
            return True
    return False


def parse_table(report_html: str) -> list[list[str]]:
    """Turn the HTML table of the report into rows of cells."""
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", report_html, re.DOTALL):
        cells = [
            re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
            for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.DOTALL)
        ]
        cells = [c for c in cells if c]
        if cells:
            rows.append(cells)
    return rows


def _post(client: httpx.Client, url: str, data: dict, referer: str, attempts: int):
    for n in range(1, attempts + 1):
        try:
            r = client.post(url, data=data, headers={"Referer": referer})
            if r.status_code == 200 and r.text.strip():
                return r
        except httpx.HTTPError:
            pass
        if n < attempts:
            time.sleep(3 * n)
    return None


def extract(client: httpx.Client, idtab: str, codes: list[str], start: int, end: int,
            freq: str = "A", attempts: int = 5) -> list[list[str]]:
    """Replay the EDEN sequence and return the table (list of rows of cells).

    `codes` are EDEN codes (e.g. ['K'] for Senegal); use `country_codes`.
    """
    title = TABLE_TITLES.get(idtab, "")
    for n in range(1, attempts + 1):
        try:
            if client.get(f"{BASE}/").status_code == 200:
                break
        except httpx.HTTPError:
            pass
        time.sleep(3 * n)
    if _post(client, f"{BASE}/tableauPredefini.php", {
            "frequence": freq, "idTab": idtab, "libelleTab": title,
            "paysUemoa": codes[0], "export": "no"}, f"{BASE}/", attempts) is None:
        return []
    params = f"{freq}*{';'.join(codes)}*{start}*{end}*0*l"
    data = {"idTab": idtab, "frequence": freq, "params": params, "metadonnee": "0"}
    for c in codes:
        data[c] = c
    rows: list[list[str]] = []
    for n in range(1, attempts + 1):
        r = _post(client, f"{BASE}/rapportPredefini.php", data,
                  f"{BASE}/tableauPredefini.php", attempts)
        rows = parse_table(r.text) if r is not None else []
        if has_data(rows):
            return rows
        if n < attempts:
            time.sleep(3 * n)
            client.get(f"{BASE}/")
            _post(client, f"{BASE}/tableauPredefini.php", {
                "frequence": freq, "idTab": idtab, "libelleTab": title,
                "paysUemoa": codes[0], "export": "no"}, f"{BASE}/", attempts)
    return rows


def country_codes(country_isos: list[str]) -> list[str]:
    """['SN','CI'] -> ['K','A']. Raises KeyError for an unknown country code."""
    return [COUNTRIES[p.upper()] for p in country_isos]


def new_client(verify: bool = False) -> httpx.Client:
    """httpx client preset for EDEN (verify=False: the TLS chain is sometimes incomplete)."""
    return httpx.Client(timeout=60, follow_redirects=True, verify=verify,
                        headers={"User-Agent": UA})


def extract_countries(country_isos: list[str], idtab: str, start: int, end: int,
                      freq: str = "A") -> list[list[str]]:
    """Shortcut: open a client, extract for ISO countries, close the client."""
    with new_client() as client:
        return extract(client, idtab, country_codes(country_isos), start, end, freq)


def series_prefix(country_iso: str) -> str:
    """Country prefix of EDEN/DBnomics series codes: EDEN letter tripled ('SN' -> 'KKK')."""
    return COUNTRIES[country_iso.upper()] * 3


def _value(cell: str) -> float | None:
    c = (cell or "").strip()
    if c in ("", "-"):
        return None
    try:
        return float(c.replace(" ", "").replace("\u202f", "").replace("\xa0", "").replace(",", "."))
    except ValueError:
        return None


def row_to_observations(rows: list[list[str]], code: str) -> tuple[Observation, ...]:
    """Observations of one indicator row (exact `code`, or suffix without country prefix). Pure."""
    header = next((r for r in rows if r and r[0].strip().upper() == "CODE"), None)
    if header is None:
        return ()
    years = [a.strip() for a in header[2:]]
    for r in rows[rows.index(header) + 1:]:
        if r and (r[0].strip() == code or r[0].strip()[3:] == code):
            return tuple(Observation(a, v) for a, c in zip(years, r[2:])
                         if (v := _value(c)) is not None)
    return ()


class EdenConnector:
    """EDEN connector for one country, conforming to `ConnecteurSeries`.

    `indicateur` = `"<idTab>:<code>"`, `code` being the full series code (`KKKSR1015A0BP`) or
    the code without country prefix (`SR1015A0BP`). `base`: national accounts base if the caller
    knows it (EDEN does not say; it is the CURRENT base at extraction time).

    The method name `extraire` and its arguments are those of the `ppg_core` protocol.
    """

    def __init__(self, country_iso: str, *, base: str | None = None, freq: str = "A",
                 extractor=None) -> None:
        self.country = country_iso.upper()
        self.base, self.freq = base, freq
        self.source = "BCEAO, base EDEN"      # written into snapshots: reader-facing, kept in French
        self._extract = extractor or extract_countries

    def extraire(self, indicateur: str, debut: int, fin: int) -> SerieExtraite:
        idtab, sep, code = indicateur.partition(":")
        if not sep or not idtab or not code:
            raise ValueError(f"EDEN indicator expected as '<idTab>:<code>': {indicateur!r}")
        rows = self._extract([self.country], idtab, debut, fin, self.freq)
        return SerieExtraite(row_to_observations(rows, code), source=self.source,
                             base=self.base, indicateur=indicateur)


__getattr__ = _legacy.getattr_for(__name__)
