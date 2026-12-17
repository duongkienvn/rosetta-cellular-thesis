"""Explicit external inputs and destination-owned outputs; no source writes."""
import os
from pathlib import Path
from pathlib import PureWindowsPath
import tomllib


def repository_root():
    root = Path(__file__).resolve().parents[2]
    if not (root / "pyproject.toml").is_file():
        raise RuntimeError("Use the editable checkout for repository operations")
    return root


def settings():
    from .config import validate_local
    path = repository_root() / "configs/local.toml"
    return validate_local(tomllib.loads(path.read_text(encoding="utf-8"))) if path.exists() else {}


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
    relative = safe_relative(relative)
    root = external_root(kind)
    path = (root / relative).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError("Input escapes configured external root")
    return path


def open_input(relative, kind="nckh"):
    """Return a binary read-only stream. No write mode is accepted."""
    return input_path(relative, kind).open("rb")


def output_path(relative):
    relative = safe_relative(relative)
    root = repository_root()
    path = root / relative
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
    return PathGuard((root / relative.parts[0],),
                     protected_roots()).check(path)


def safe_relative(value):
    """Reject traversal, drive/UNC injection and Windows alternate data streams."""
    if not isinstance(value, (str, Path)):
        raise ValueError('Relative path required')
    text = str(value)
    win = PureWindowsPath(text)
    parts = text.replace('\\', '/').split('/')
    if not text or win.drive or win.root or Path(text).is_absolute() or ':' in text:
        raise ValueError('Relative path required')
    if any(p in {'', '.', '..'} or p.endswith((' ', '.')) or
           p.split('.')[0].upper() in {'CON','PRN','AUX','NUL', *(f'COM{i}' for i in range(1,10)), *(f'LPT{i}' for i in range(1,10))}
           for p in parts):
        raise ValueError('Noncanonical path component')
    return Path(*parts)


def protected_roots():
    roots = []
    for kind in ('nckh', 'data'):
        # An explicitly configured invalid root must fail closed.
        value = os.environ.get(f'ROSETTA_{kind.upper()}_ROOT') or settings().get('paths', {}).get(f'{kind}_root')
        if value:
            roots.append(external_root(kind))
    return tuple(roots)


def _no_links(path):
    import stat
    for item in (path, *path.parents):
        try:
            info = item.lstat()
        except FileNotFoundError:
            continue
        if item.is_symlink() or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError('Output reparse points/links are prohibited')


class PathGuard:
    """Explicit destination authority. Application guard, not an OS sandbox."""
    def __init__(self, roots, read_only=()):
        raw = tuple(Path(p).absolute() for p in roots)
        if not raw:
            raise ValueError('At least one destination root required')
        for p in raw:
            _no_links(p)
        self.roots = tuple(p.resolve() for p in raw)
        self.read_only = tuple(Path(p).resolve() for p in read_only)
        if any(a.is_relative_to(b) or b.is_relative_to(a) for a in self.roots for b in self.read_only):
            raise ValueError('Input/output root overlap')

    def check(self, path):
        raw = Path(path).absolute()
        if '..' in raw.parts:
            raise ValueError('Output traversal prohibited')
        safe_relative(Path(*raw.parts[1:]))
        _no_links(raw)
        resolved = raw.resolve()
        if not any(resolved.is_relative_to(r) for r in self.roots):
            raise ValueError('Outside destination authority')
        if any(resolved.is_relative_to(r) or r.is_relative_to(resolved) for r in self.read_only):
            raise ValueError('Input/output overlap')
        return resolved

    def child(self, root, relative):
        return self.check(Path(root) / safe_relative(relative))

    def mkdir(self, path):
        path = self.check(path)
        path.mkdir(parents=True, exist_ok=True)
        return self.check(path)
