"""Explicit external inputs and destination-owned outputs; no source writes."""
import os
from pathlib import Path
import tomllib


def repository_root():
    root = Path(__file__).resolve().parents[2]
    if not (root / "pyproject.toml").is_file():
        raise RuntimeError("Use the editable checkout for repository operations")
    return root


def settings():
    path = repository_root() / "configs/local.toml"
    return tomllib.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def external_root(kind="nckh"):
    if kind not in {"nckh", "data"}:
        raise ValueError("Root kind must be nckh or data")
    value = os.environ.get(f"ROSETTA_{kind.upper()}_ROOT") or settings().get("paths", {}).get(f"{kind}_root")
    if not value or not Path(value).is_absolute():
        raise ValueError(f"Configure an absolute ROSETTA_{kind.upper()}_ROOT or local TOML path")
    root = Path(value).resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(root)
    return root


def input_path(relative, kind="nckh"):
    root = external_root(kind)
    path = (root / relative).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError("Input escapes configured external root")
    return path


def open_input(relative, kind="nckh"):
    """Return a binary read-only stream. No write mode is accepted."""
    return input_path(relative, kind).open("rb")


def output_path(relative):
    root = repository_root()
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.relative_to(root).parts or path.relative_to(root).parts[0] not in {"results", "reports", "figures", "data"}:
        raise ValueError("Output must belong to destination data/results/reports/figures")
    # Resolve junctions/symlinks before checking ownership; never create links.
    for kind in ("nckh", "data"):
        try:
            protected = external_root(kind)
        except ValueError:
            continue
        if path.is_relative_to(protected):
            raise ValueError("Output would enter external input storage")
    return path
