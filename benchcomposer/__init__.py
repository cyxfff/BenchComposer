"""BenchComposer public package.

The stable composition entry point lives in :mod:`benchcomposer.api`.
"""

from benchcomposer.api import Application, create_application

__all__ = ["Application", "create_application"]
