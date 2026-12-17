import copy,json,hashlib
from io import BytesIO
from dataclasses import replace
import numpy as np
import pytest
from rosetta_thesis.linear_state import state_from_fit,reconstruct,coefficient_units,publish_state,load_state,validate_model,numeric_bytes
from rosetta_thesis.linear_models import predict_fit,Candidate,fit_scalar
from rosetta_thesis.execution import synthetic_fixture,synthetic_permit,synthetic_reference_plan
from rosetta_thesis.artifacts import ArtifactStore
from rosetta_thesis.paths import PathGuard,protected_roots
from rosetta_thesis.contracts import RunIdentity
from rosetta_thesis.fingerprints import fingerprint
from rosetta_thesis.preprocessing import EvaluationError
from task04_support import direct_fit,shared_budget


@pytest.mark.parametrize('model',['Lasso','Ridge','ElasticNet'])
@pytest.mark.parametrize('arm',['P0','P1','P2'])
def test_numeric_state_roundtrip_and_coefficient_conversion(tmp_path,model,arm):
    data,fit=direct_fit(model,arm,variant='missing');other=synthetic_fixture(seed=17,n=17,p=5,variant='destination')
    ids=[f'heldout-{i}' for i in range(17)];expected=predict_fit(fit,other.x,other.features)
    guard=PathGuard((tmp_path,),protected_roots());run=RunIdentity('synthetic','state','THESIS_TASK_04',fingerprint(fit['binding']))
    store=ArtifactStore(guard,tmp_path,run)
    reference=publish_state(store,'model',fit,other.x,ids,'synthetic supplied units',expected)
    mh=store.seal(run.scientific_hash,reference['names'])
    meta,raw=load_state(store,reference,run.scientific_hash,mh,fit['context'],fit['context'].target_id)
    actual=reconstruct(meta,raw,other.x,other.features,fit['context'],fit['context'].target_id)
    assert np.allclose(actual,expected,atol=1e-10,rtol=1e-8)
    assert reference['reconstruction']['checked_rows']==17 and reference['reconstruction']['first_middle_last_indices']==[0,8,16]
    converted=coefficient_units(meta,raw,fit['context']);pre=meta['preprocessing'];mask=np.array(pre['variance_mask'])
    original=other.x[:,mask].copy();original=np.where(np.isfinite(original),original,np.array(pre['medians'])[mask])
    if arm=='P1':original=np.clip(original,np.array(pre['lower'])[mask],np.array(pre['upper'])[mask]);assert 'clipped' in converted['interpretation']
    beta=[converted['features'][f]['beta_original'] for f,m in zip(other.features,mask) if m]
    assert np.allclose(original@beta+converted['intercept_original'],expected,atol=1e-10,rtol=1e-8)
    assert converted['features']['f4']['status']=='FILTERED' and converted['features']['f4']['beta_original'] is None
    assert not meta['optimizer_resume']


def test_filtered_vs_eligible_zero_and_tamper_cases(tmp_path):
    data=synthetic_fixture(n=40,p=5,variant='missing');candidate=Candidate('Lasso',1.);plan=synthetic_reference_plan(data);split=fingerprint(plan)
    fit=fit_scalar(data.fitting_slice(list(range(40)),'outer_train'),candidate,'P0',split,synthetic_permit([data],[candidate],plan),shared_budget(),'L1:outer:reference')
    meta,raw=state_from_fit(fit,['test'],'u');assert 'ELIGIBLE_ZERO' in meta['feature_status'] and 'FILTERED' in meta['feature_status']
    with pytest.raises(EvaluationError):validate_model(meta,raw+b'tamper',fit['context'],fit['context'].target_id)
    with pytest.raises(EvaluationError):validate_model(meta,raw,fit['context'],'wrong-target')
    with pytest.raises(EvaluationError):validate_model(meta,raw,replace(fit['context'],row_ids=tuple(reversed(fit['context'].row_ids))),fit['context'].target_id)
    with pytest.raises(EvaluationError):reconstruct(meta,raw,data.x,data.features[::-1],fit['context'],fit['context'].target_id)
    changed=copy.deepcopy(meta);changed['schema']=2
    with pytest.raises(EvaluationError):validate_model(changed,raw,fit['context'],fit['context'].target_id)
    changed=copy.deepcopy(meta);changed['preprocessing']['y_center']+=1
    with pytest.raises(EvaluationError):validate_model(changed,raw,fit['context'],fit['context'].target_id)
    invalid=numeric_bytes([float('inf')]*sum(meta['preprocessing']['variance_mask']),0)
    changed=copy.deepcopy(meta);changed['numeric_sha256']=hashlib.sha256(invalid).hexdigest()
    with pytest.raises(EvaluationError):validate_model(changed,invalid,fit['context'],fit['context'].target_id)
    store=ArtifactStore(PathGuard((tmp_path,),protected_roots()),tmp_path,RunIdentity('synthetic','state','THESIS_TASK_04','0'*64))
    heldout=synthetic_fixture(seed=55,n=17,p=5,variant='destination');heldout_ids=[f'heldout-{i}' for i in range(17)]
    with pytest.raises(EvaluationError,match='RECONSTRUCTION'):
        publish_state(store,'bad',fit,heldout.x,heldout_ids,'u',predict_fit(fit,heldout.x,heldout.features)+1)
    assert not (store.root/'bad/state.json').exists()
