"""ppg_core_uemoa — WAEMU (UEMOA) regional layer of the Public Policy Guides.

Three levels: `ppg_core` (generic, any country) → `ppg_core_uemoa` (regional: BCEAO, 8 WAEMU
countries) → country repository (`reperes_senegal`, `reperes_cote_ivoire`, `reperes_mali`…).

Modules:
- `connectors.eden` : EDEN connector (BCEAO country codes, idTab, session sequence) +
                      `EdenConnector` (generic protocol `ppg_core.connecteurs.interface`).
- `macro`           : EDEN -> `ppg_core.cache` snapshot (`extract_series`, `eden_to_cache`).
- `probe`           : EDEN probe by year windows with a cache per window (`ppg_core.fenetres`),
                      against the server's instability; detects no base change.
- `dbnomics_bceao`  : BCEAO via DBnomics — API (latest version) and versioned raw exports
                      (one commit = one vintage), table of bases by country and vintage.
- `figures`, `aof`  : figures shared by the WAEMU country guides.
- `undata_pib`      : old GDP series from UNdata (raw series by base, controls, normalisation GDP by
                      period, rule Q87 a); the country keeps a `Pays` of parameters (0.8.0).

Former name: `socle_uemoa` (French names; compatibility shell removed in 0.3.0, rename table in
`docs/notes/renommage/correspondance.csv`).
"""

from . import connectors, dbnomics_bceao, macro, probe
from .connectors import eden

__version__ = "0.8.0"
__all__ = ["connectors", "dbnomics_bceao", "eden", "macro", "probe"]

