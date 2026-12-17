import dataclasses
import json
import os
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
import pytest
from rosetta_thesis.paths import PathGuard, safe_relative
from rosetta_thesis.fingerprints import canonical_bytes, fingerprint, ordered_identity
from rosetta_thesis.artifacts import ArtifactStore, publish_bytes
from rosetta_thesis.lifecycle import ExecutionLock
from rosetta_thesis.contracts import *
from rosetta_thesis.config import load_config, validate_local, load_protocol
from rosetta_thesis.events import EventLog


@pytest.fixture
def guard(tmp_path):
    return PathGuard((tmp_path/'owned',), (tmp_path/'input',))


@pytest.mark.parametrize('value', ['../x','a/../x','/absolute','C:\\injected','C:relative','\\\\host\\share','a:stream','a/./b','x.','x ','','CON.txt'])
def test_relative_injection(value):
    with pytest.raises(ValueError): safe_relative(value)


def test_ownership_and_existing_ancestors(tmp_path, guard):
    p = guard.child(tmp_path/'owned', 'not-created/deep/file.json')
    assert not p.exists()
    publish_bytes(guard,p,b'tiny')
    assert p.read_bytes() == b'tiny'
    with pytest.raises(ValueError): guard.check(tmp_path/'input'/'file')
    with pytest.raises(ValueError): guard.check(tmp_path/'outside')
    for protected in (tmp_path, tmp_path/'owned'/'data'):
        with pytest.raises(ValueError): PathGuard((tmp_path/'owned',),(protected,))


def test_symlink_escape(tmp_path):
    owned, outside = tmp_path/'owned', tmp_path/'outside'
    owned.mkdir(); outside.mkdir()
    try: (owned/'link').symlink_to(outside, target_is_directory=True)
    except OSError as exc: pytest.skip(f'NOT_RUN symlink privilege: {exc.winerror if hasattr(exc,"winerror") else exc.errno}')
    with pytest.raises(ValueError): PathGuard((owned,)).check(owned/'link'/'new'/'file')


@pytest.mark.skipif(os.name != 'nt', reason='NOT_RUN Windows junction only')
def test_junction_escape(tmp_path):
    owned, outside = tmp_path/'owned', tmp_path/'outside'
    owned.mkdir(); outside.mkdir()
    # Native cmd mklink only creates a test-owned junction, never source links.
    result = subprocess.run(['cmd','/c','mklink','/J',str(owned/'link'),str(outside)],capture_output=True)
    if result.returncode: pytest.skip('NOT_RUN junction creation unavailable')
    try:
        with pytest.raises(ValueError): PathGuard((owned,)).check(owned/'link'/'new'/'file')
    finally: (owned/'link').rmdir()


def test_canonical():
    assert canonical_bytes({'b':2,'a':'é'}) == canonical_bytes({'a':'é','b':2})
    assert fingerprint({'a':(1,2)}) == fingerprint({'a':[1,2]})
    assert fingerprint(1) != fingerprint(1,schema=2)
    assert fingerprint({'seed':1}) != fingerprint({'seed':2})
    assert ordered_identity(['a','b']) != ordered_identity(['b','a'])
    for value in ({1:'x'}, {'bad':float('nan')}, {1,2}, Path('x')):
        with pytest.raises(ValueError): canonical_bytes(value)
    for ids in (['a','a'], [], 'ab'):
        with pytest.raises(ValueError): ordered_identity(ids)


def _compete(root):
    guard = PathGuard((root,))
    try:
        publish_bytes(guard, Path(root)/'collision', b'synthetic')
        return 'published'
    except FileExistsError:
        return 'collision'


def test_concurrent_exclusive_publication(tmp_path):
    with ProcessPoolExecutor(max_workers=2) as executor:
        outcomes = list(executor.map(_compete,[str(tmp_path)]*2))
    assert sorted(outcomes) == ['collision','published']
    assert (tmp_path/'collision').read_bytes() == b'synthetic'
    assert not list(tmp_path.glob('*.tmp'))


def make_store(tmp_path, guard):
    science = fingerprint({'synthetic':True})
    store = ArtifactStore(guard,tmp_path/'owned',RunIdentity('synthetic-run','job','experiment',science))
    store.publish('result.json',b'{"synthetic":true}')
    science = fingerprint({'synthetic':True})
    manifest_hash = store.seal(science,['result.json'])
    return store,science,manifest_hash


def test_artifact_integrity(tmp_path,guard):
    incomplete = ArtifactStore(guard,tmp_path/'owned',RunIdentity('incomplete','job','experiment','0'*64))
    with pytest.raises(ValueError): incomplete.verify('0'*64,'0'*64)
    store,science,mh = make_store(tmp_path,guard)
    assert store.verify(science,mh)['state'] == 'complete'
    with pytest.raises(FileExistsError): store.publish('result.json',b'changed')
    with pytest.raises(FileExistsError): store.seal(science,['result.json'])
    with pytest.raises(ValueError): store.verify('1'*64,mh)
    with pytest.raises(ValueError): store.verify(science,'1'*64)
    (store.root/'result.json').write_bytes(b'tampered')
    with pytest.raises(ValueError): store.verify(science,mh)
    (store.root/'result.json').unlink()
    with pytest.raises(ValueError): store.verify(science,mh)


def test_manifest_schema_and_tamper(tmp_path,guard):
    store,science,mh = make_store(tmp_path,guard)
    path = store.root/'complete.json'
    manifest=json.loads(path.read_text()); manifest['schema']=1
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError): store.verify(science,mh)


def test_lock_resume_and_owners(tmp_path,guard):
    store,science,mh=make_store(tmp_path,guard)
    run=RunIdentity('synthetic-run','job','experiment',science)
    lock=ExecutionLock(guard,store.root/'execution.lock',run).acquire()
    other=ExecutionLock(guard,lock.path,run)
    with pytest.raises(FileExistsError): other.acquire()
    with pytest.raises(ValueError): other.release()
    with pytest.raises(ValueError): other.verify_resume(store,mh)
    lock.heartbeat()
    assert lock.verify_resume(store,mh)['run_id']==run.run_id
    with pytest.raises(ValueError): lock.verify_resume(store,'1'*64)
    lock.release()
    assert not lock.path.exists()
    other.acquire(); other.release()


@pytest.mark.parametrize('field,value',[('pid',0),('process_instance','reused-pid'),('scientific_hash','1'*64),('schema',2),('owner_token','foreign')])
def test_ambiguous_lock_never_deleted(tmp_path,guard,field,value):
    run=RunIdentity('run','job','exp','0'*64)
    lock=ExecutionLock(guard,tmp_path/'owned'/'lock',run).acquire()
    record=json.loads(lock.path.read_text()); record[field]=value; record['created']='1900-01-01'
    lock.path.write_text(json.dumps(record))
    with pytest.raises(ValueError): lock.release()
    assert lock.path.exists()


def test_gate_no_steal(tmp_path,guard):
    lock=ExecutionLock(guard,tmp_path/'owned'/'lock',RunIdentity('run','job','exp','0'*64))
    guard.mkdir(lock.path.parent)
    gate=lock.path.with_name('lock.gate'); gate.write_text('old-owner')
    with pytest.raises(FileExistsError): lock.acquire()
    assert gate.read_text()=='old-owner'


def unknown():
    return Metadata('NOT_MATERIALIZED','','Deferred authorized task')


def test_contracts_and_unresolved_metadata():
    m=unknown()
    ds=DatasetContract('synthetic','CP','UNKNOWN',*[m]*11)
    assert ds.data_fingerprint.status=='NOT_MATERIALIZED'
    for bad in ('../bad','','space id'):
        with pytest.raises(ValueError): RunIdentity(bad,'job','exp','0'*64)
    with pytest.raises(TypeError): RunIdentity('missing')
    with pytest.raises(ValueError): Metadata('VERIFIED','','no value')
    with pytest.raises(ValueError): Metadata('UNKNOWN','invented','reason')
    with pytest.raises(ValueError): dataclasses.replace(ds,schema=2)
    with pytest.raises(ValueError): Authorization('APPROVED','reference')
    with pytest.raises(ValueError): ModelContract('Ridge','scalar','alpha=lambda','0'*64)
    assert ModelContract('Ridge','scalar','alpha=n_fitting*lambda','0'*64)
    binding=ScientificBinding(*['0'*64]*12)
    assert fingerprint(binding)!=fingerprint(dataclasses.replace(binding,seeds_hash='1'*64))
    with pytest.raises(ValueError): ScientificBinding(*['NOT_VERIFIED']*12)
    policy=BootstrapPolicy(2000,20261221,'perturbation_group',True,'undefined_draw_no_redraw')
    with pytest.raises(ValueError): dataclasses.replace(policy,draws=1)
    exp=ExperimentContract('synthetic','THESIS-0C-v0.1.0',(ds,),'treatment','P0',
        ModelContract('Ridge','scalar','alpha=n_fitting*lambda','0'*64),m,m,'0'*64,{'model':20261219},m,'0'*64,
        ResourceBudget(0,3600,104857600,1,1),Authorization('INFRASTRUCTURE_ONLY','Task1'),policy,m)
    with pytest.raises(ValueError): dataclasses.replace(exp,resource_budget=ResourceBudget(1,3600,104857600,1,1))


def test_fixed_denominators_and_incomplete_oof():
    run=RunIdentity('run','job','exp','0'*64)
    result=ResultContract(run,'attempted',10,2,5,0,0,0,False,'0'*64,(),(),(),('exact_once',))
    with pytest.raises(ValueError): dataclasses.replace(result,status='completed')
    complete=dataclasses.replace(result,status='completed',valid_rows=10,valid_targets=2,valid_folds=5,exact_once_coverage=True,artifact_hashes=('0'*64,))
    with pytest.raises(ValueError): dataclasses.replace(complete,valid_rows=9)
    with pytest.raises(ValueError): dataclasses.replace(result,status='failed')
    assert dataclasses.replace(result,status='failed',failures=(FailureRecord('NUMERIC','Synthetic failure',()),))


def test_configuration_and_safe_events(tmp_path,guard):
    config=load_config('configs/experiments/task01.toml')
    assert config.resources.max_fits==0
    for value in ({'unknown':1},{'paths':{'data_root':'relative'}},{'paths':{'secret':'bad'}}):
        with pytest.raises(ValueError): validate_local(value)
    bad=tmp_path/'bad.toml'
    template=Path('configs/experiments/task01.toml').read_text()
    for text in (template.replace('max_fits = 0','max_fits = 1'),template.replace('schema = 1','schema = 2'),template.replace('INFRASTRUCTURE_ONLY','APPROVED')):
        bad.write_text(text)
        with pytest.raises(ValueError): load_config(bad)
    log=EventLog(guard,tmp_path/'owned'/'events',RunIdentity('run','job','exp','0'*64))
    for event in ('validation_failure','provenance','status_transition'):
        assert log.emit(event,reason_id='SYNTHETIC').is_file()
    with pytest.raises(ValueError): log.emit('validation_failure',reason_id='C:\\secret')


def test_accepted_protocol_pin(tmp_path):
    value=load_protocol('planning/task0c/PROTOCOL_PROPOSAL.json')
    assert not value['training_authorized']
    assert value['models']['Ridge']['lambda']==[.0001,.01,1,100,10000]
    assert value['conditional_bootstrap_draws']==2000
    value['seeds']['split']+=1
    p=tmp_path/'changed.json'; p.write_text(json.dumps(value))
    with pytest.raises(ValueError): load_protocol(p)


def test_default_writer_boundary(tmp_path,monkeypatch):
    from rosetta_thesis import paths
    from rosetta_thesis.provenance import save_checkpoint
    monkeypatch.setattr(paths,'repository_root',lambda:tmp_path)
    monkeypatch.setattr(paths,'settings',lambda:{})
    monkeypatch.setenv('ROSETTA_NCKH_ROOT',str(tmp_path/'source'))
    monkeypatch.setenv('ROSETTA_DATA_ROOT',str(tmp_path/'inputs'))
    (tmp_path/'source').mkdir(); (tmp_path/'inputs').mkdir()
    with pytest.raises(ValueError): save_checkpoint(str(tmp_path/'reports'/'bad.json'),{})
    assert save_checkpoint('reports/valid.json',{}).exists()
    # Same relative output tree designated read-only must fail at the writer.
    monkeypatch.setenv('ROSETTA_DATA_ROOT',str(tmp_path/'reports'))
    with pytest.raises(ValueError): save_checkpoint('reports/no-write.json',{})
    assert not (tmp_path/'reports'/'no-write.json').exists()


def test_independent_isolated_copy(tmp_path):
    import shutil
    source=Path('src/rosetta_thesis')
    destination=tmp_path/'isolated'/'rosetta_thesis'; destination.mkdir(parents=True)
    for file in source.glob('*.py'): shutil.copyfile(file,destination/file.name)
    code="import sys; sys.path.insert(0,sys.argv[1]); import rosetta_thesis.contracts, rosetta_thesis.artifacts, rosetta_thesis.lifecycle; from rosetta_thesis.__main__ import main; sys.argv=['rosetta-thesis','--validate-config',sys.argv[2]]; main(); assert not any('_inherited' in k for k in sys.modules)"
    result=subprocess.run([sys.executable,'-I','-S','-c',code,str(destination.parent),str(Path('configs/experiments/task01.toml').resolve())],capture_output=True,text=True,check=True)
    assert 'VALID' in result.stdout
    import ast
    for file in source.glob('*.py'):
        text=file.read_text(); ast.parse(text)
        assert '_inherited' not in text and 'references/private' not in text and 'sys.path' not in text
