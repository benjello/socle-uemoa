"""socle_uemoa — couche régionale UEMOA des « repères socio-fiscaux ».

Trois niveaux : `socle` (générique, tout pays) → `socle_uemoa` (régional : BCEAO, 8 pays UEMOA) →
dépôt-pays (`reperes_senegal`, `reperes_cote_ivoire`, `reperes_mali`…).

Modules :
- `connecteurs.eden` : connecteur EDEN (codes pays BCEAO, idTab, flux de session) +
                       `ConnecteurEden` (protocole générique `socle.connecteurs.interface`).
- `macro`            : EDEN -> snapshot `socle.cache` (`extraire_serie`, `eden_vers_cache`).
- `sondage`          : sondage EDEN par fenêtres avec cache par fenêtre (`socle.fenetres`),
                       contre l'instabilité du serveur ; ne détecte pas de base.
- `dbnomics_bceao`   : BCEAO via DBnomics — API (dernière version) et exports bruts versionnés
                       (un commit = un millésime), table des bases par pays et millésime.
"""

from . import connecteurs, dbnomics_bceao, macro, sondage
from .connecteurs import eden

__version__ = "0.1.0"
__all__ = ["connecteurs", "dbnomics_bceao", "eden", "macro", "sondage"]
