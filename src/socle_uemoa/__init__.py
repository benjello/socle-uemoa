"""Compatibility shell: the package is now `ppg_core_uemoa` (English rename, 24/12/2026).

`import socle_uemoa` gives the `ppg_core_uemoa` module itself, and `socle_uemoa.x` the very same
module object as its new counterpart (`socle_uemoa.connecteurs.eden` -> `ppg_core_uemoa.connectors.eden`,
`socle_uemoa.sondage` -> `ppg_core_uemoa.probe`): a `sys.meta_path` finder, one module in memory.
Former French function and constant names resolve through each module's `__getattr__`
(`ppg_core_uemoa._legacy`), with a `DeprecationWarning` when `PPG_WARN_LEGACY` is set. To be removed once nothing imports
`socle_uemoa` any more.
"""
from __future__ import annotations

import importlib
import importlib.abc
import importlib.util
import sys

from ppg_core_uemoa import _legacy


class _AliasFinder(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith(_legacy.OLD_PACKAGE + "."):
            return importlib.util.spec_from_loader(fullname, self)
        return None

    def create_module(self, spec):
        return importlib.import_module(_legacy.new_module_name(spec.name))

    def exec_module(self, module):
        pass


if not any(isinstance(f, _AliasFinder) for f in sys.meta_path):
    sys.meta_path.insert(0, _AliasFinder())

sys.modules[__name__] = importlib.import_module(_legacy.PACKAGE)
