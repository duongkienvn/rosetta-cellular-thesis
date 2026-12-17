"""Bounded Task01 review regressions; synthetic files only, no fitting."""
import dataclasses
import json
from pathlib import Path
import pytest
from rosetta_thesis.artifacts import ArtifactStore
from rosetta_thesis.contracts import ModelContract, RunIdentity
from rosetta_thesis.fingerprints import fingerprint
from rosetta_thesis.lifecycle import ExecutionLock
from rosetta_thesis.paths import PathGuard


@pytest.fixture
def sealed(tmp_path):
    guard=PathGuard((tmp_path,))
    run=RunIdentity('run','job','experiment',fingerprint({'synthetic':True}))
    store=ArtifactStore(guard,tmp_path/'artifacts',run)
    store.publish('a/b',b'synthetic')
    mh=store.seal(run.scientific_hash,['a/b'])
    return guard,store,run,mh


def test_complete_identity_resumes(sealed,tmp_path):
    guard,store,run,mh=sealed
    lock=ExecutionLock(guard,tmp_path/'lock',run).acquire()
    try:
        manifest=lock.verify_resume(store,mh)
        assert manifest['schema']==2 and manifest['scope']=='job'
        for field in ('run_id','job_id','experiment_id','scientific_hash'):
            assert manifest[field]==getattr(run,field)
        receipts=[json.loads(p.read_text()) for p in (store.root/'events').glob('*.json')]
        assert all(r['experiment_id']==run.experiment_id and r['job_id']==run.job_id for r in receipts)
    finally: lock.release()


@pytest.mark.parametrize('field,value',[('job_id','wrong'),('experiment_id','wrong'),('run_id','wrong'),('scientific_hash','1'*64)])
def test_resume_rejects_wrong_identity(sealed,tmp_path,field,value):
    guard,store,run,mh=sealed
    lock=ExecutionLock(guard,tmp_path/'lock',dataclasses.replace(run,**{field:value})).acquire()
    try:
        with pytest.raises(ValueError): lock.verify_resume(store,mh)
    finally: lock.release()


@pytest.mark.parametrize('field,value',[('job_id','wrong'),('experiment_id','wrong'),('run_id','wrong'),('scientific_hash','1'*64),('scope','run')])
def test_tampered_manifest_identity_rejected(sealed,field,value):
    _,store,run,mh=sealed
    p=store.root/'complete.json'
    manifest=json.loads(p.read_text()); manifest[field]=value
    assert fingerprint(manifest)!=mh
    p.write_text(json.dumps(manifest))
    with pytest.raises(ValueError): store.verify(run.scientific_hash,mh)
    with pytest.raises(ValueError): store.verify(run.scientific_hash,fingerprint(manifest))


def test_old_schema_no_silent_migration(sealed):
    _,store,run,_=sealed
    manifest=json.loads((store.root/'complete.json').read_text())
    manifest['schema']=1
    for key in ('scope','experiment_id','job_id'): manifest.pop(key)
    (store.root/'complete.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='Incompatible'): store.verify(run.scientific_hash,fingerprint(manifest))


@pytest.mark.parametrize('names',[['a/b','a\\b'],['a/b','A/B'],['a/b','a/b']])
def test_seal_duplicate_canonical_paths_rejected(tmp_path,names):
    guard=PathGuard((tmp_path,)); run=RunIdentity('run','job','experiment','0'*64)
    store=ArtifactStore(guard,tmp_path,run); store.publish('a/b',b'x')
    with pytest.raises(ValueError,match='Duplicate'): store.seal(run.scientific_hash,names)
    assert not (store.root/'complete.json').exists()


@pytest.mark.parametrize('alias',['a\\b','A/B','a/b'])
def test_existing_manifest_duplicates_rejected(sealed,alias):
    _,store,run,_=sealed
    p=store.root/'complete.json'; manifest=json.loads(p.read_text())
    manifest['artifacts'].append({**manifest['artifacts'][0],'name':alias})
    p.write_text(json.dumps(manifest))
    with pytest.raises(ValueError): store.verify(run.scientific_hash,fingerprint(manifest))


@pytest.mark.parametrize('alias',['complete.json','COMPLETE.JSON','nested\\Complete.Json','nested/complete.json'])
def test_completion_marker_aliases_rejected(tmp_path,alias):
    guard=PathGuard((tmp_path,)); run=RunIdentity('run','job','experiment','0'*64)
    store=ArtifactStore(guard,tmp_path,run)
    with pytest.raises(ValueError,match='Reserved'): store.publish(alias,b'x')
    with pytest.raises(ValueError,match='Reserved'): store.seal(run.scientific_hash,[alias])


@pytest.mark.parametrize('alias',['COMPLETE.JSON','nested\\Complete.Json'])
def test_reserved_marker_in_existing_manifest_rejected(sealed,alias):
    _,store,run,_=sealed
    p=store.root/'complete.json'; manifest=json.loads(p.read_text())
    manifest['artifacts'][0]['name']=alias
    p.write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='Reserved'):
        store.verify(run.scientific_hash,fingerprint(manifest))


def test_distinct_nested_artifacts_and_normalized_names(tmp_path):
    guard=PathGuard((tmp_path,)); run=RunIdentity('run','job','experiment','0'*64)
    store=ArtifactStore(guard,tmp_path,run)
    store.publish('a/b',b'b'); store.publish('a/c',b'c')
    mh=store.seal(run.scientific_hash,['a\\b','a/c'])
    assert [r['name'] for r in store.verify(run.scientific_hash,mh)['artifacts']]==['a/b','a/c']
    other=ArtifactStore(guard,tmp_path,dataclasses.replace(run,job_id='other-job'))
    assert other.root!=store.root


@pytest.mark.parametrize('model,mapping',[('Lasso','alpha=lambda'),('Ridge','alpha=n_fitting*lambda'),('ElasticNet','alpha=lambda')])
def test_canonical_model_mapping(model,mapping):
    result=ModelContract(model,'scalar',mapping,'0'*64)
    assert result.settings_hash=='0'*64
    wrong='alpha=lambda' if model=='Ridge' else 'alpha=n_fitting*lambda'
    with pytest.raises(ValueError): ModelContract(model,'scalar',wrong,'0'*64)


@pytest.mark.parametrize('model',['ridge','RIDGE','rIdGe','lasso','elasticnet','ElasticNET','', '../Ridge','Unknown','MLP','PLS'])
def test_noncanonical_and_unsupported_models_rejected(model):
    with pytest.raises(ValueError): ModelContract(model,'scalar','alpha=lambda','0'*64)
