"""Owner-token locks: no age/PID based stealing, no process termination."""
from contextlib import contextmanager
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import uuid
from .artifacts import publish_json
from .contracts import RunIdentity
from .fingerprints import canonical_bytes

PROCESS_INSTANCE = uuid.uuid4().hex


def now():
    return datetime.now(timezone.utc).isoformat()


class ExecutionLock:
    def __init__(self, guard, path, run: RunIdentity):
        if not isinstance(run, RunIdentity):
            raise ValueError('Validated run identity required')
        self.guard, self.path, self.run = guard, guard.check(path), run
        self.token = uuid.uuid4().hex

    def _event(self, event, **kwargs):
        from .events import EventLog
        EventLog(self.guard, self.path.parent/'events', self.run).emit(event, **kwargs)

    @contextmanager
    def _gate(self):
        self.guard.mkdir(self.path.parent)
        gate = self.guard.check(self.path.with_name(self.path.name+'.gate'))
        fd = os.open(gate, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            os.write(fd, self.token.encode('ascii'))
            os.close(fd)
            fd = None
            yield
        finally:
            if fd is not None:
                os.close(fd)
            # Never delete a gate whose ownership cannot be verified.
            if self.guard.check(gate).read_text() != self.token:
                raise ValueError('Gate ownership mismatch; manual recovery required')
            self.guard.check(gate).unlink()

    def acquire(self):
        with self._gate():
            stamp = now()
            record = {'schema': 1, 'run_id': self.run.run_id, 'job_id': self.run.job_id,
                      'experiment_id': self.run.experiment_id, 'scientific_hash': self.run.scientific_hash,
                      'owner_token': self.token, 'pid': os.getpid(), 'process_instance': PROCESS_INSTANCE,
                      'created': stamp, 'heartbeat': stamp}
            publish_json(self.guard, self.path, record)
            self._event('lock_acquired')
        return self

    def _owned(self):
        record = json.loads(self.guard.check(self.path).read_text(encoding='utf-8'))
        expected = {'schema':1, 'owner_token':self.token, 'pid':os.getpid(),
                    'process_instance':PROCESS_INSTANCE, 'run_id':self.run.run_id,
                    'job_id':self.run.job_id, 'experiment_id':self.run.experiment_id,
                    'scientific_hash':self.run.scientific_hash}
        if any(record.get(k) != v for k,v in expected.items()) or not record.get('created') or not record.get('heartbeat'):
            raise ValueError('Unverified/stale/ambiguous ownership; manual recovery required')
        return record

    def heartbeat(self):
        with self._gate():
            record = self._owned()
            record['heartbeat'] = now()
            fd, tmp = tempfile.mkstemp(prefix='.heartbeat-', suffix='.tmp', dir=self.path.parent)
            try:
                with os.fdopen(fd,'wb') as stream:
                    stream.write(canonical_bytes(record)); stream.flush(); os.fsync(stream.fileno())
                # Mutable lock metadata only; never replace result artifacts.
                os.replace(self.guard.check(tmp), self.guard.check(self.path))
                self._event('lock_heartbeat')
            finally:
                self.guard.check(tmp).unlink(missing_ok=True)

    def release(self):
        with self._gate():
            self._owned()
            self.guard.check(self.path).unlink()
            self._event('lock_released')

    def verify_resume(self, store, expected_manifest_hash):
        with self._gate():
            self._owned()
            try:
                if store.run != self.run:
                    raise ValueError('Artifact/lock identity mismatch')
                result = store.verify(self.run.scientific_hash, expected_manifest_hash)
            except (ValueError, OSError):
                self._event('resume_rejected', reason_id='INTEGRITY_OR_IDENTITY')
                raise
            self._event('resume_verified')
            return result
