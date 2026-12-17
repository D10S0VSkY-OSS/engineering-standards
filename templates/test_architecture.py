"""What import-linter cannot see: contexts without rules and new exceptions."""

import tomllib
from pathlib import Path

ROOT = Path(__file__).parents[2]
APP = ROOT / "src" / "demo"
NOT_CONTEXTS = {"shared_kernel", "composition"}
MAX_IGNORED_IMPORTS = 0  # can only go down

CONTRACTS = tomllib.loads((ROOT / "pyproject.toml").read_text())["tool"][
    "importlinter"
]["contracts"]


def _contexts() -> set[str]:
    folders = {path.parent.name for path in APP.glob("*/__init__.py")}
    return {f"demo.{name}" for name in folders - NOT_CONTEXTS}


def _covered(kind: str, key: str) -> set[str]:
    return {name for c in CONTRACTS if c["type"] == kind for name in c.get(key, [])}


def test_every_context_has_layer_and_independence_rules() -> None:
    assert _covered("layers", "containers") == _contexts()
    assert _covered("independence", "modules") == _contexts()


def test_ignored_imports_only_decrease() -> None:
    ignored = sum(len(c.get("ignore_imports", [])) for c in CONTRACTS)
    assert ignored <= MAX_IGNORED_IMPORTS
