# se:template se/software-python-library 1.0.0
"""Shared Python code for every project SE serves.

Each feature is one module that names the request that added it, its consumer
(`Requested by:` in its docstring), and ships its fake beside it where it reaches a door:

- `se_script`: the shared part of every script, its parser, run, logging and help; SE's scripts
  import it.
"""

from importlib.metadata import version as _version

__version__ = _version("se-pylib")
