import copy
import json
from pathlib import Path
import pytest
from rosetta_thesis.splits import assignments,generate,namespace,rank_key,validate,VERSION
from rosetta_thesis.trusted_data import load_task02
from rosetta_thesis.artifacts import ArtifactStore,publish_json
from rosetta_thesis.paths import PathGuard
from rosetta_thesis.contracts import RunIdentity
from rosetta_thesis.fingerprints import canonical_bytes,fingerprint
from rosetta_thesis.data_preparation import parquet_bytes,matrix_fingerprint,target_panels


def rows():return [f't{i:03}' for i in range(120)],[f'g{i//4:03}' for i in range(120)]


@pytest.mark.parametrize('level',['L1','L2','L3'])
def test_deterministic_and_order_independent(level):
    ids,groups=rows();destination={'dataset':'other','ids':['dest-a','dest-b'],'groups':['x','y'],'dataset_hash':'2'*64}
    p=generate('synthetic',ids,groups,level,'0'*64,'1'*64,destination=destination)
    assert p==generate('synthetic',ids,groups,level,'0'*64,'1'*64,destination=destination)
    assert validate(p)['status']=='PASS'
    ns=namespace('synthetic',level,'source' if level=='L3' else 'outer')
    a=assignments(ids,groups,3 if level=='L3' else 5,ns,level!='L1')
    b=assignments(ids[::-1],groups[::-1],3 if level=='L3' else 5,ns,level!='L1')
    assert dict(zip(ids,a))==dict(zip(ids[::-1],b))
    assert ns['generator']==VERSION and ns['seed']==20261218


def test_unequal_group_greedy_reference():
    ids=[f't{i}' for i in range(121)];groups=['large']*41+[f'g{i//4}' for i in range(80)]
    ns=namespace('d','L2','outer');a=assignments(ids,groups,5,ns,True)
    assert len(set(a[:41]))==1
    loads=[0]*5;counts=[0]*5;mapping={}
    from collections import Counter
    sizes=Counter(groups)
    for g in sorted(sizes,key=lambda g:(-sizes[g],rank_key(ns,g),g)):
        j=min(range(5),key=lambda j:(loads[j],counts[j],j));mapping[g]=j;loads[j]+=sizes[g];counts[j]+=1
    assert a==[mapping[g] for g in groups]


@pytest.mark.parametrize('attack',['inner_leak','duplicate_test','bad_index','wrong_id','namespace','inner_coverage','group_map','seed','outer_count'])
def test_leakage_attacks(attack):
    ids,groups=rows();p=generate('d',ids,groups,'L2','0'*64,'1'*64)
    if attack=='inner_leak':p['outer'][0]['inner'][0]['train'].append(p['outer'][0]['test'][0])
    elif attack=='duplicate_test':p['outer'][0]['test'].append(p['outer'][0]['test'][0])
    elif attack=='bad_index':p['outer'][0]['train'][0]=-1
    elif attack=='wrong_id':p['outer'][0]['test_ids'][0]='wrong'
    elif attack=='namespace':p['outer'][0]['inner_namespace']['outer_fold']=99
    elif attack=='inner_coverage':p['outer'][0]['inner'][1]=copy.deepcopy(p['outer'][0]['inner'][0])
    elif attack=='group_map':p['groups'][0]='changed'
    elif attack=='seed':p['seed']=0
    else:p['outer'].pop()
    with pytest.raises(ValueError):validate(p)


def test_structural_failure_no_fallback_and_duplicate_ids():
    ids,groups=rows()
    for a,b in [(ids[:25],groups[:25]),(['duplicate']*120,groups),(ids,['one']*120)]:
        with pytest.raises(ValueError):generate('d',a,b,'L2','0'*64,'1'*64)


def test_level1_group_overlap_is_reported_and_level3_qualified():
    ids,groups=rows();p=generate('d',ids,groups,'L1','0'*64,'1'*64)
    assert any(o['stats']['group_overlap']>0 for o in p['outer'])
    dest={'dataset':'other','ids':ids,'groups':groups,'dataset_hash':'2'*64}
    p=generate('d',ids,groups,'L3','0'*64,'1'*64,destination=dest)
    # Equal ID text across datasets is qualified by dataset, not joined/pooled.
    assert p['source_final']['dataset']!=p['destination']['dataset']
    p['destination']['dataset']='d'
    with pytest.raises(ValueError):validate(p)


@pytest.mark.parametrize('attack',['missing_receipt','failed_receipt','wrong_digest','incomplete','missing_scientific_receipt'])
def test_trusted_loader_rejects_before_reading_matrices(tmp_path,attack):
    run=RunIdentity('run','job','experiment','0'*64);guard=PathGuard((tmp_path,))
    store=ArtifactStore(guard,tmp_path/'data',run)
    store.publish('not-data.json',b'{}');h=store.seal(run.scientific_hash,['not-data.json'])
    trust={'root':store.root.relative_to(tmp_path).as_posix(),'run_identity':run.__dict__,'completion_hash':h,
       'verification_receipt_sha256':'1'*64,'post_verification_path':'post.json','post_verification_sha256':'2'*64}
    if attack=='wrong_digest':trust['completion_hash']='3'*64
    elif attack=='incomplete':(store.root/'complete.json').unlink()
    elif attack=='failed_receipt':publish_json(guard,store.root/'verification_receipt.json',{'all_reread_verified':False})
    with pytest.raises((ValueError,FileNotFoundError)):load_task02(tmp_path,trust)
