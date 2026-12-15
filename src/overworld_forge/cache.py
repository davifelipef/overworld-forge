"""Build signatures and persistent cache state."""

import hashlib
import json
from pathlib import Path
from typing import Any

STATE_FILENAME = "build-state.json"
STATE_VERSION = 1
CHUNK_SIZE = 1024 * 1024


def hash_file(path: Path) -> str:
    """Calculate the SHA-256 signature of a file."""
    digest = hashlib.sha256()

    with path.open("rb") as source:
        while chunk := source.read(CHUNK_SIZE):
            digest.update(chunk)

    return digest.hexdigest()


def build_signature(
    files: list[Path],
    settings: dict[str, Any],
) -> str:
    """Calculate a signature from files and build settings."""
    digest = hashlib.sha256()

    digest.update(
        json.dumps(
            settings,
            sort_keys=True,
        ).encode("utf-8")
    )

    for path in sorted(files):
        digest.update(path.as_posix().encode("utf-8"))
        digest.update(hash_file(path).encode("utf-8"))

    return digest.hexdigest()


def load_build_state(output_dir: Path) -> dict[str, Any]:
    """Load the previous build state."""
    path = output_dir / STATE_FILENAME

    if not path.is_file():
        return {}

    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}

    if not isinstance(state, dict):
        return {}

    if state.get("version") != STATE_VERSION:
        return {}

    return state


def save_build_state(
    output_dir: Path,
    state: dict[str, Any],
) -> None:
    """Save build state using an atomic file replacement."""
    output_dir.mkdir(parents=True, exist_ok=True)

    path = output_dir / STATE_FILENAME
    temporary_path = path.with_suffix(".tmp")

    payload = {
        **state,
        "version": STATE_VERSION,
    }

    temporary_path.write_text(
        json.dumps(payload, indent=2) + "\n",
        encoding="utf-8",
    )

    temporary_path.replace(path)
