"""Approved immutable producer identity is separate from current engine code identity."""
import json
from pathlib import Path
from .artifacts import ArtifactStore
from .contracts import RunIdentity
from .fingerprints import fingerprint
from .paths import PathGuard,safe_relative
from .provenance import sha256_file
from .splits import validate


def load_registry(checkout,trust):
    root=Path(checkout).resolve();path=(root/safe_relative(trust['registry_root'])).resolve(strict=True)
    if not path.is_relative_to(root):raise ValueError('Registry escaped checkout')
    run=RunIdentity(**trust['run_identity']);store=ArtifactStore(PathGuard((path.parents[2],)),path.parents[2],run)
    if store.root!=path:raise ValueError('Registry identity path mismatch')
    store.verify(run.scientific_hash,trust['completion_hash'])
    if sha256_file(path/'verification_receipt.json')!=trust['receipt_sha256']:raise ValueError('Registry receipt trust mismatch')
    receipt=json.loads((path/'verification_receipt.json').read_text());registry=json.loads((path/'registry.json').read_text())
    if receipt['run_identity']!=trust['run_identity'] or receipt['expected_manifest_hash']!=trust['completion_hash'] or not receipt['Task02_verified']:
        raise ValueError('Unverified registry receipt')
    if fingerprint(registry['binding'])!=run.scientific_hash or fingerprint(registry['binding']['code'])!=trust['producer_code_hash']:
        raise ValueError('Producer provenance mismatch')
    # Never compare producer's historical module set with current execution modules.
    plans={}
    for p in sorted((path/'splits').glob('*.json')):
        value=json.loads(p.read_text());validate(value)
        if value['approved_preparation_hash']!=trust['Task02_scientific_hash']:raise ValueError('Unapproved dataset binding')
        plans[p.stem]=value
    if len(plans)!=6 or fingerprint(plans)!=registry['binding']['plans_hash']:raise ValueError('Registry split population mismatch')
    reference={'scientific_hash':run.scientific_hash,'completion_hash':trust['completion_hash'],'producer_code_hash':trust['producer_code_hash']}
    execution_plans={name:{**plan,'registry_reference':{**reference,'split_payload_hash':registry['plans'][name]}} for name,plan in plans.items()}
    return {'plans':plans,'execution_plans':execution_plans,'registry_scientific_hash':run.scientific_hash,
            'producer_code_hash':trust['producer_code_hash'],'completion_hash':trust['completion_hash']}
