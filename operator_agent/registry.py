"""Owner, products and agents are data. An entry that fails its schema is never loaded."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent / "registry"


def _load(path: Path, schema: str, root: Path) -> dict:
    value = json.loads(path.read_text())
    Draft202012Validator(json.loads((root / "schemas" / f"{schema}.schema.json").read_text())).validate(value)
    return value


def load(root: Path = ROOT) -> dict:
    return {"owner": _load(root / "owner.json", "owner", root),
            "products": {p.stem: _load(p, "product", root) for p in sorted((root / "products").glob("*.json"))},
            "agents": {p.stem: _load(p, "agent", root) for p in sorted((root / "agents").glob("*.json"))}}
