# se:template se/software-python-library 1.0.0
"""Shared Python code for every project SE serves.

Slot: say here what the library offers and who imports it.
"""

from importlib.metadata import version as _version

__version__ = _version("se-pylib")
