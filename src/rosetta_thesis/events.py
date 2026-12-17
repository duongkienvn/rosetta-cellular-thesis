"""Structured, allowlisted events; no free text, paths, raw data or secrets."""
import uuid
from .artifacts import publish_json
from .contracts import RunIdentity, identity, digest
from .lifecycle import now

EVENTS = {'status_transition', 'validation_failure', 'provenance', 'artifact_publication',
          'lock_acquired', 'lock_released', 'lock_heartbeat', 'resume_verified', 'resume_rejected'}
STATUSES = {'attempted','completed','interrupted','failed','blocked'}


class EventLog:
    def __init__(self, guard, root, run: RunIdentity):
        if not isinstance(run, RunIdentity):
            raise ValueError('Validated run required')
        self.guard, self.root, self.run = guard, guard.check(root), run

    def emit(self, event, *, status=None, reason_id=None, artifact_hash=None):
        if event not in EVENTS or (status is not None and status not in STATUSES):
            raise ValueError('Unknown event/status')
        if reason_id is not None:
            identity(reason_id)
        if artifact_hash is not None:
            digest(artifact_hash)
        record = {'schema':1, 'timestamp':now(), 'run_id':self.run.run_id, 'job_id':self.run.job_id,
                  'event':event,'status':status,'reason_id':reason_id,'artifact_hash':artifact_hash,
                  'scientific_hash':self.run.scientific_hash}
        return publish_json(self.guard, self.root/(uuid.uuid4().hex+'.json'), record)
