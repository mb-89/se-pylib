# se:template se/software-python-library 1.0.0
"""The library's own tests. Slot: one test file per module."""

from __future__ import annotations

import ast
import re
import tomllib
from pathlib import Path

import pytest

from se_pylib import __version__
from se_pylib.__main__ import main

ROOT = Path(__file__).resolve().parents[1]


def test_its_version_is_the_one_release_toml_names():
    release = tomllib.loads((ROOT / "release.toml").read_text(encoding="utf-8"))
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert __version__ == release["version"] == project["project"]["version"]


def test_its_command_line_prints_its_version(capsys):
    with pytest.raises(SystemExit) as done:
        main(["--version"])
    assert done.value.code == 0
    assert capsys.readouterr().out.strip() == f"se-pylib {__version__}"


#: The library's own start, which no request added: the template's package and command line.
OWN = {"__init__.py", "__main__.py"}
#: The marker each feature's docstring carries: the request that added it, its consumer.
REQUESTED_BY = re.compile(r"^Requested by: [\w.-]+/[\w.-]+#\d+", re.MULTILINE)


def features() -> list[Path]:
    """Each module of the library a request added: every one but the library's own start."""
    return sorted(path for path in (ROOT / "src" / "se_pylib").glob("*.py") if path.name not in OWN)


def test_each_feature_names_the_request_that_added_it():
    """No feature without a consumer: each module's docstring names its request,
    `Requested by: <owner>/<repository>#<issue>`."""
    assert features()
    for path in features():
        docstring = ast.get_docstring(ast.parse(path.read_text(encoding="utf-8"))) or ""
        assert REQUESTED_BY.search(docstring), f"{path.name}: no `Requested by:` line in its docstring"


#: The modules through which code reaches a door: a process, a shell, the network or the browser.
DOOR_MODULES = frozenset({"subprocess", "multiprocessing", "pty", "socket", "ssl", "http.client",
                          "urllib.request", "ftplib", "smtplib", "webbrowser"})
#: The calls of `os` that start a process.
DOOR_CALLS = re.compile(r"^(system|popen|startfile|fork|forkpty|exec\w*|spawn\w*|posix_spawn\w*)$")
#: Each feature that reaches a door, with its fake beside it in the library and the one contract
#: test that holds the fake to the real door: `<module>.py: (<fake>.py, <test file>::<test>)`.
#: se_script reaches none: its router is the consumer's, whose door and fake the consumer owns.
DOORS: dict[str, tuple[str, str]] = {}


def doors(source: str) -> set[str]:
    """The doors `source` reaches: each door module it imports and each process call of `os`."""
    found = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names if alias.name in DOOR_MODULES
                      or alias.name.split(".")[0] in DOOR_MODULES}
        elif isinstance(node, ast.ImportFrom) and node.module:
            names = {node.module, *(f"{node.module}.{alias.name}" for alias in node.names)}
            found |= names & DOOR_MODULES
            if node.module == "os":
                found |= {f"os.{alias.name}" for alias in node.names if DOOR_CALLS.match(alias.name)}
        elif (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
              and node.value.id == "os" and DOOR_CALLS.match(node.attr)):
            found.add(f"os.{node.attr}")
    return found


def test_the_door_finder_names_each_way_to_a_door():
    source = ("import subprocess\nfrom urllib import request\nfrom http.client import HTTPConnection\n"
              "import os\nos.system('x')\nfrom os import execv\nimport json, argparse\n")
    assert doors(source) == {"subprocess", "urllib.request", "http.client", "os.system", "os.execv"}
    assert doors("import os, sys, logging\nos.environ.get('X')\nfrom urllib.parse import quote\n") == set()


def test_each_feature_that_reaches_a_door_ships_its_fake_and_its_contract_test():
    """A feature with a door ships its fake in the library, held to the real door by one contract
    test: a module that reaches a door and is not in DOORS, or a fake or test DOORS names that does
    not exist, fails here."""
    reaching = {path.name: doors(path.read_text(encoding="utf-8")) for path in features()}
    assert {name for name, found in reaching.items() if found} == set(DOORS), reaching
    for name, (fake, contract) in DOORS.items():
        assert (ROOT / "src" / "se_pylib" / fake).is_file(), f"{name}: its fake {fake} is missing"
        test_file, test = contract.split("::")
        text = (ROOT / "tests" / test_file).read_text(encoding="utf-8")
        assert f"def {test}(" in text, f"{name}: its contract test {contract} is missing"
