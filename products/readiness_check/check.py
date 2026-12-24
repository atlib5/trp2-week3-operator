"""Repository readiness check: python -m products.readiness_check.check <folder>

Looks for four things only: setup instructions, tests, CI settings, and likely secrets."""
import re
import sys
from pathlib import Path

SKIP = {".git", ".venv", "node_modules", "__pycache__"}
SECRET = re.compile(r"(AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|sk-[A-Za-z0-9_-]{24,}|gsk_[A-Za-z0-9]{30,}"
                    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----)")


def _files(root: Path):
    return [p for p in root.rglob("*") if p.is_file() and not SKIP & set(p.relative_to(root).parts)]


def check(folder: str) -> dict:
    root = Path(folder)
    if not root.is_dir():
        raise ValueError(f"not a folder: {folder}")
    files = _files(root)
    rel = [p.relative_to(root).as_posix() for p in files]
    readme = next((p for p in files if p.parent == root and p.name.lower().startswith("readme")), None)
    text = readme.read_text(errors="ignore").lower() if readme else ""
    secrets = []
    for p, name in zip(files, rel):
        if p.stat().st_size < 500_000 and SECRET.search(p.read_text(errors="ignore")):
            secrets.append(name)                       # the file is named, the value never
        if p.name == ".env" or (p.name.startswith(".env.") and not p.name.endswith(".example")):
            secrets.append(name)
    return {
        "setup_instructions": any(w in text for w in ("install", "setup", "run it", "getting started")),
        "tests": any(re.search(r"(^|/)(tests?|__tests__|spec)/|(^|/)test_[^/]+$|\.(test|spec)\.\w+$", n) for n in rel),
        "ci": any(n.startswith((".github/workflows/", ".circleci/")) or n == ".gitlab-ci.yml" for n in rel),
        "possible_secrets": sorted(set(secrets)),
    }


def report(result: dict) -> str:
    yes = lambda v: "found" if v else "not found"
    lines = ["# Repository readiness check", "",
             f"- Setup instructions in the README: {yes(result['setup_instructions'])}",
             f"- Tests: {yes(result['tests'])}", f"- CI settings: {yes(result['ci'])}",
             f"- Files that may hold secrets: {', '.join(result['possible_secrets']) or 'none found'}", "",
             "This check does not run the code or the tests, and it can miss secrets."]
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(check(sys.argv[1] if len(sys.argv) > 1 else ".")))
