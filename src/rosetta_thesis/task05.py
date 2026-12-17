"""Bounded Task05 smoke runner. Preparation never grants execution authority."""
import argparse
from dataclasses import asdict
import json
import multiprocessing as mp
import os
from pathlib import Path
import time

import psutil
from .artifacts import ArtifactStore, publish_json
from .comparison import validate_engine_plan, result_identity, nested_compare
from .config import ACCEPTED_PROTOCOL_HASH
from .execution import research_access, execution_identity, reviewed_research_permit, FitBudget
from .execution_contracts import partition_bindings, validate_research_record
from .fingerprints import fingerprint, ordered_identity
from .paths import repository_root, PathGuard, protected_roots
from .linear_models import Candidate
from .splits import namespace, assignments, partition

PREP = '.local/task05/preflight-v3'
EXEC = '.local/task05/execution'
RUN = 'task05-smoke-v1'
CAP = 1024**3


def candidates():
    return (Candidate('Lasso', .01), Candidate('Ridge', 1.), Candidate('ElasticNet', .01, .8))


def namespaces():
    # Explicitly chosen without GE outcomes. Canonical JSON is the exact namespace encoding.
    return [{**namespace('LUAD', 'L1', 'outer' if i is None else 'inner', i),
             'generator': 'rosetta-thesis-task05-smoke-split-v1'} for i in (None, 0, 1, 2)]


def smoke_plan(data, reference):
    ids, groups = list(data.ids), list(data.groups)
    ns = namespaces(); full = list(range(len(ids)))
    folds = assignments(ids, groups, 3, ns[0], False)
    plan = dict(schema=1, kind='REVIEWED_TASK05_SMOKE', level='L1', dataset='LUAD',
                dataset_hash=data.dataset_hash, ids=ids, groups=groups, seed=20261218,
                protocol_hash=ACCEPTED_PROTOCOL_HASH, namespaces=ns,
                ordered_rows_hash=ordered_identity(ids), registry_reference=reference, outer=[])
    for j in range(3):
        tr = [i for i in full if folds[i] != j]
        p = partition(ids, groups, tr, [i for i in full if folds[i] == j])
        inner = assignments([ids[i] for i in tr], [groups[i] for i in tr], 2, ns[j+1], False)
        p['inner'] = [partition(ids, groups, [i for a,i in enumerate(tr) if inner[a] != k],
                               [i for a,i in enumerate(tr) if inner[a] == k]) for k in range(2)]
        plan['outer'].append(p)
    validate_engine_plan(data, plan)
    if len(ids) != 197 or len(data.features) != 1559 or min(len(p['test']) for p in plan['outer']) < 5:
        raise ValueError('SMOKE_STRUCTURE')
    return plan


def load_prepared():
    root = repository_root(); base = root/PREP
    read = lambda name: json.loads((base/name).read_text(encoding='utf-8'))
    spec = read('specification.json'); plan = read('smoke-plan.json')
    if fingerprint(execution_identity()) != spec['execution_hash']:
        raise ValueError('EXECUTION_CHANGED_REVIEW_REQUIRED')
    trust = json.loads((root/'configs/data/task03-trust.json').read_text())
    from .engine_inputs import load_registry
    reg = load_registry(root, json.loads((root/'configs/experiments/task04.json').read_text())['registry_trust'])
    ref = reg['execution_plans']['LUAD_L1']['registry_reference']
    units=[]
    for entry in spec['authorizations']:
        record = read(entry['file']); validate_research_record(record)
        if fingerprint(record) != entry['record_hash']: raise ValueError('RECORD_CHANGED')
        data = research_access(root, trust, 'LUAD', record['targets'][0])
        if smoke_plan(data, ref) != plan: raise ValueError('SMOKE_REPRODUCTION_FAILED')
        if fingerprint(partition_bindings(data,plan)) != record['partition_hash']: raise ValueError('PARTITIONS_CHANGED')
        if record['execution_hash'] != spec['execution_hash'] or record['split_hash'] != fingerprint(plan): raise ValueError('BINDING_CHANGED')
        if record['candidates'] != [c.identity for c in candidates()] or record['max_fits'] != 54 or record['max_fit_seconds'] != 600:
            raise ValueError('BUDGET_OR_CANDIDATES_CHANGED')
        for c in candidates():
            run=result_identity(data,plan,[c],'P0',f'{RUN}-{data.target_id}-{c.model}')
            units.append((data,c,entry,record,run))
    if [asdict(u[4]) for u in units] != spec['result_units'] or len(units)!=6:
        raise ValueError('RESULT_UNITS_CHANGED')
    return spec,plan,units


class ResourceStop(BaseException):
    """Must escape scientific failure handlers: infrastructure stops further dispatch."""


def used_bytes(root):
    return sum(p.stat().st_size for p in Path(root).rglob('*') if p.is_file())


def resource_check(root, started, elapsed_fit=0, reserve=0):
    if time.monotonic()-started >= 600 or elapsed_fit >= 600: raise ResourceStop('TIME_LIMIT')
    if used_bytes(root)+reserve >= CAP: raise ResourceStop('STORAGE_LIMIT')
    if psutil.virtual_memory().available < 1024**3: raise ResourceStop('RAM_LIMIT')
    if psutil.disk_usage(str(root)).free < 2*1024**3: raise ResourceStop('DISK_LIMIT')


class SmokeBudget(FitBudget):
    def reserve(self, binding, permit):
        resource_check(self.execution_root,self.started,self.snapshot()['elapsed_fit_seconds'],16*1024**2)
        return super().reserve(binding,permit)


class SmokeStore(ArtifactStore):
    def publish(self, relative, content):
        # Temporary + final publication coexist. Ledger/events retain 16 MiB headroom.
        resource_check(self.execution_root,self.started,reserve=2*len(content)+16*1024**2)
        return super().publish(relative,content)


def execute_child(started):
    spec,plan,units=load_prepared()
    # Resolve every grant before creating a ledger, preprocessing or estimator construction.
    permits=[reviewed_research_permit(r,e['approval_id'],data=d,plan=plan) for d,c,e,r,run in units]
    root=repository_root()/EXEC
    guard=PathGuard((root,),protected_roots());guard.mkdir(root)
    publish_json(guard,root/'worker-owner.json',{'pid':os.getpid(),'parent_pid':os.getppid(),
                 'create_time':psutil.Process().create_time(),'workers':1})
    budget=SmokeBudget(guard,root/'ledger',54,600,'THESIS_TASK_05')
    budget.execution_root=root;budget.started=started
    if budget.snapshot()['attempted']: raise ValueError('NO_AUTOMATIC_RESUME_OR_RETRY')
    from . import comparison
    original_fit=comparison.fit_scalar
    def checked_fit(slice_,candidate,arm,split_hash,permit,budget,stage):
        resource_check(root,started,budget.snapshot()['elapsed_fit_seconds'],16*1024**2)
        try:
            permit.verify(slice_,candidate.identity,split_hash,arm,stage,budget)
        except Exception as exc:
            raise ResourceStop('AUTHORIZATION_OR_IDENTITY_FAILURE') from exc
        return original_fit(slice_,candidate,arm,split_hash,permit,budget,stage)
    comparison.fit_scalar=checked_fit
    for (data,c,entry,record,run),permit in zip(units,permits):
        resource_check(root,started,budget.snapshot()['elapsed_fit_seconds'],16*1024**2)
        store=SmokeStore(guard,root/'results',run);store.execution_root=root;store.started=started
        if store.root.exists(): raise ValueError('EXISTING_RESULT_REVIEW_REQUIRED')
        outcome=nested_compare(data,plan,[c],'P0',permit,budget,store,units='supplied GE units')
        store.verify(run.scientific_hash,outcome['expected_manifest_hash'])
        publish_json(guard,store.root/'verification-receipt.json',outcome)
        if not outcome['result']['scientific_complete']: raise ResourceStop('INCOMPLETE_UNIT_REVIEW_REQUIRED')


def supervise(target, args=(), limit=600):
    """Own exactly one spawned process; never signal unrelated Python processes."""
    worker=mp.get_context('spawn').Process(target=target,args=args)
    worker.start();deadline=time.monotonic()+limit
    try:
        while worker.is_alive():
            if time.monotonic() >= deadline: raise ResourceStop('SESSION_WALL_LIMIT')
            worker.join(min(.1,max(0,deadline-time.monotonic())))
        if worker.exitcode: raise RuntimeError(f'WORKER_STOPPED:{worker.exitcode}')
    finally:
        if worker.is_alive(): worker.terminate();worker.join(2)
        if worker.is_alive(): worker.kill();worker.join()


def main():
    started=time.monotonic()
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--execute',action='store_true')
    args=parser.parse_args()
    spec,plan,units=load_prepared()
    # Default and explicit execution both fail closed at the same reviewed anchor boundary.
    for d,c,e,r,run in units: reviewed_research_permit(r,e['approval_id'],data=d,plan=plan)
    if not args.execute: raise ValueError('EXPLICIT_EXECUTE_REQUIRED')
    for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
        os.environ[key]='1'
    root=repository_root()/EXEC
    guard=PathGuard((root,),protected_roots());guard.mkdir(root)
    from .lifecycle import ExecutionLock
    from .contracts import RunIdentity
    lock=ExecutionLock(guard,root/'session.lock',RunIdentity(RUN,'session','THESIS_TASK_05',fingerprint(spec))).acquire()
    try:
        resource_check(root,started,reserve=16*1024**2)
        publish_json(guard,root/'session-owner.json',{'supervisor_pid':os.getpid(),'create_time':psutil.Process().create_time(),
                     'started_monotonic':started,'max_wall_seconds':600,'specification_hash':fingerprint(spec)})
        supervise(execute_child,(started,),max(.001,600-(time.monotonic()-started)))
    finally: lock.release()


if __name__=='__main__': main()
