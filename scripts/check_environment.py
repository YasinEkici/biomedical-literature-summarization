"""Report a minimal CPU bootstrap; never downloads data or models."""

import hashlib
import json
import platform
from pathlib import Path
import sys
import tomllib


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    manifest = root / "pyproject.toml"
    lock = root / "uv.lock"
    project = tomllib.loads(manifest.read_text(encoding="utf-8"))
    locked = tomllib.loads(lock.read_text(encoding="utf-8"))
    if sys.version_info < (3, 11):
        raise RuntimeError("Python 3.11+ is required")
    if Path(sys.prefix).resolve() != (root / ".venv").resolve():
        raise RuntimeError("Run with the uv project interpreter: uv run --locked python scripts/check_environment.py")
    if locked["requires-python"] != project["project"]["requires-python"]:
        raise RuntimeError("Manifest and lock Python requirements differ")
    payload = {"probe": "environment-only", "status": "passed"}
    print(json.dumps({
        **payload,
        "python": platform.python_version(),
        "platform": platform.system(),
        "project_environment": True,
        "bootstrap_uv": project["tool"]["project-bootstrap"]["uv-version"],
        "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
        "lock_sha256": hashlib.sha256(lock.read_bytes()).hexdigest(),
    }, indent=2))


if __name__ == "__main__":
    main()
