"""Small file-level provenance and atomic destination checkpoint envelopes."""
import hashlib
import json
from pathlib import Path
from .paths import output_path, PathGuard, protected_roots


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def save_checkpoint(relative, payload):
    path = output_path(relative)
    envelope = {"schema": 1, "payload": payload, "sha256": canonical_hash(payload)}
    encoded = json.dumps(envelope, indent=2, allow_nan=False).encode()
    from .artifacts import publish_bytes
    return publish_bytes(PathGuard((path.parent,), protected_roots()), path, encoded)


def load_checkpoint(path):
    envelope = json.loads(Path(path).read_text(encoding="utf-8"))
    if envelope.get("schema") != 1 or canonical_hash(envelope["payload"]) != envelope["sha256"]:
        raise ValueError("Checkpoint integrity/schema mismatch")
    return envelope["payload"]
