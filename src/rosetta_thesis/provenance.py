"""Small file-level provenance and atomic destination checkpoint envelopes."""
import hashlib
import json
import os
import tempfile
from pathlib import Path
from .paths import output_path, repository_root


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
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name, suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        # Exclusive publication prevents overwriting canonical outputs.
        os.link(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)
    return path


def load_checkpoint(path):
    envelope = json.loads(Path(path).read_text(encoding="utf-8"))
    if envelope.get("schema") != 1 or canonical_hash(envelope["payload"]) != envelope["sha256"]:
        raise ValueError("Checkpoint integrity/schema mismatch")
    return envelope["payload"]
