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

Former name: `socle_uemoa` (compatibility shell, French names kept as deprecated aliases:
see `_legacy`).
"""

from . import connectors, dbnomics_bceao, macro, probe
from .connectors import eden

__version__ = "0.2.0"
__all__ = ["connectors", "dbnomics_bceao", "eden", "macro", "probe"]


def __getattr__(name: str):
    """Former sub-module names (`connecteurs`, `sondage`) reached as attributes."""
    from . import _legacy

    if name in _legacy.MODULES:
        import importlib
        import warnings

        new = _legacy.MODULES[name]
        warnings.warn(f"{name} is deprecated: use {__name__}.{new}", DeprecationWarning,
                      stacklevel=2)
        return importlib.import_module(f"{__name__}.{new}")
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
