# aof-cogneau.csv — provenance and licence

**Content.** Public finances of French West Africa (AOF, federation; the 8 ex-colonies after
1958), 1905-1967, territory « West Africa » of the public-finance workbook, long format
(`annee, variable, unite, valeur, code_source`). Values per head in 1937 PPP francs, read as
stored in the workbook (single precision, not rounded). `code_source`: 1 = budget accounts
(to 1958), 2 = franc-zone series (after).

**Origin.** Cogneau, D., Dupraz, Y. and Mesplé-Somps, S. (2021), « Fiscal Capacity and Dualism
in Colonial States: The French Empire 1830-1962 », *Journal of Economic History* 81(2).
Data: openICPSR, project 133361 (file `FrEmpirePubFin.xlsx`).

**Licence.** CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), granted by
Denis Cogneau on 2026-12-08. Cite the article and the openICPSR deposit; share derivatives
under the same licence.

**Transformation.** Selection of the territory and of the variables listed in
`scripts/construire_aof_cogneau.py`; no recalculation. Regenerate with that script.
