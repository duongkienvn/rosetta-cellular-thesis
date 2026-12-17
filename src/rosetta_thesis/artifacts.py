"""Exclusive local-filesystem publication. Never replace canonical artifacts."""
import json
import os
from pathlib import Path
import tempfile
from .contracts import digest, RunIdentity
from .paths import safe_relative
from .fingerprints import canonical_bytes, fingerprint
from .provenance import sha256_file


def publish_bytes(guard, path, content):
    path = guard.check(path)
    guard.mkdir(path.parent)
    fd, temporary = tempfile.mkstemp(prefix='.rosetta-', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        # Both paths rechecked immediately before actual publication.
        guard.check(temporary)
        guard.check(path)
        os.link(temporary, path)  # Atomic create-if-absent on supported local FS.
    finally:
        guard.check(temporary).unlink(missing_ok=True)
    return path


def publish_json(guard, path, value):
    return publish_bytes(guard, path, canonical_bytes(value))


class ArtifactStore:
    """Schema 2 job-specific artifacts; aggregate run stores are not supported."""
    def __init__(self, guard, root, run: RunIdentity):
        if not isinstance(run, RunIdentity):
            raise ValueError('Declared RunIdentity required')
        self.guard = guard
        self.run = run
        self.run_id = run.run_id
        self.root = guard.child(root, f'{run.experiment_id}/{run.run_id}/{run.job_id}')

    def _artifact(self, name):
        relative = safe_relative(name)
        canonical = relative.as_posix()
        # Conservative portable policy: case aliases are prohibited on every OS.
        key = canonical.casefold()
        if relative.name.casefold() == 'complete.json':
            raise ValueError('Reserved completion marker')
        return canonical, key, self.guard.child(self.root, canonical)

    def publish(self, relative, content):
        _, _, path = self._artifact(relative)
        result = publish_bytes(self.guard, path, content)
        self._event('artifact_publication', artifact_hash=sha256_file(result))
        return result

    def _event(self, event, **kwargs):
        import uuid
        from .lifecycle import now
        record = {'schema':2, 'timestamp':now(), **self._identity(), 'scope':'job',
                  'event':event, **kwargs}
        publish_json(self.guard, self.root/'events'/(uuid.uuid4().hex+'.json'), record)

    def _identity(self):
        return {key:getattr(self.run,key) for key in
                ('experiment_id','run_id','job_id','scientific_hash')}

    def seal(self, scientific_hash, artifact_names):
        digest(scientific_hash)
        if scientific_hash != self.run.scientific_hash:
            raise ValueError('Scientific identity mismatch')
        if not artifact_names:
            raise ValueError('Nonempty unique artifact names required')
        records = []
        names = set()
        for name in artifact_names:
            canonical, key, p = self._artifact(name)
            if key in names:
                raise ValueError('Duplicate canonical artifact path')
            names.add(key)
            if not p.is_file():
                raise ValueError('Missing/reserved artifact')
            records.append({'name': canonical, 'bytes': p.stat().st_size, 'sha256': sha256_file(p)})
        manifest = {'schema': 2, 'scope':'job', **self._identity(),
                    'state': 'complete', 'artifacts': records}
        self.verify_records(manifest)
        publish_json(self.guard, self.root/'complete.json', manifest)
        self._event('status_transition', status='completed', artifact_hash=fingerprint(manifest))
        return fingerprint(manifest)

    def verify_records(self, manifest):
        if (not isinstance(manifest,dict) or
            set(manifest) != {'schema','scope','experiment_id','run_id','job_id','scientific_hash','state','artifacts'} or
            type(manifest['schema']) is not int or manifest['schema'] != 2):
            raise ValueError('Incompatible manifest')
        if (manifest['scope'] != 'job' or manifest['state'] != 'complete' or
            any(manifest[k] != v for k,v in self._identity().items())):
            raise ValueError('Incomplete/wrong artifact identity')
        digest(manifest['scientific_hash'])
        records = manifest['artifacts']
        if not isinstance(records, list) or not records:
            raise ValueError('Empty artifact manifest')
        names = set()
        for item in records:
            if not isinstance(item,dict) or set(item) != {'name','bytes','sha256'}:
                raise ValueError('Invalid artifact record')
            canonical, key, path = self._artifact(item['name'])
            if key in names or item['name'] != canonical:
                raise ValueError('Duplicate/noncanonical artifact path')
            names.add(key)
            digest(item['sha256'])
            if not path.is_file() or path.stat().st_size != item['bytes'] or sha256_file(path) != item['sha256']:
                raise ValueError('Missing/corrupt artifact')

    def verify(self, scientific_hash, expected_manifest_hash):
        digest(scientific_hash)
        digest(expected_manifest_hash)
        path = self.guard.check(self.root/'complete.json')
        try:
            manifest = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError('Incomplete/invalid manifest') from exc
        self.verify_records(manifest)
        if manifest['scientific_hash'] != scientific_hash or fingerprint(manifest) != expected_manifest_hash:
            raise ValueError('Resume scientific/artifact fingerprint mismatch')
        return manifest
