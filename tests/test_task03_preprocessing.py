import copy
import json
import numpy as np
import pytest
from rosetta_thesis.preprocessing import (FitContext,EvaluationError,fit_transform,transform,estimable_target,
    serialize_state,deserialize_state,inverse_target,validate_state,authorize_external_transform)
from rosetta_thesis.fingerprints import fingerprint


def fixture(n=20,p=3,role='inner_train'):
    x=np.arange(n*p,dtype=float).reshape(n,p)/10;y=np.arange(n,dtype=float)
    c=FitContext('0'*64,tuple(f't{i}' for i in range(n)),tuple(f'f{i}' for i in range(p)),'target',role,'1'*64)
    return x,y,c


@pytest.mark.parametrize('arm',['P0','P1','P2'])
def test_train_only_roundtrip_reconstruction(arm):
    x,y,c=fixture();x[0,0]=np.nan
    tx,ty,s=fit_transform(x,y,c,arm)
    before=serialize_state(s,c)
    held=x.copy();held[1,0]=1e9;held[:,1]=np.nan
    transformed,counts=transform(held,c.feature_ids,s,c)
    assert serialize_state(s,c)==before and len(transformed)==len(held)
    restored=deserialize_state(before,c,fingerprint(s))
    assert np.allclose(transform(x,c.feature_ids,restored,c)[0],tx,atol=1e-10,rtol=1e-8)
    assert np.allclose(inverse_target(ty,restored,c),y,atol=1e-10,rtol=1e-8)
    assert s['medians'][0]==np.nanmedian(x[:,0])
    if arm=='P0':assert np.allclose(s['x_center'],np.nan_to_num(x,nan=np.nanmedian(x[:,0])).mean(0))
    if arm=='P1':assert counts['clipped']>0


def test_masks_exact_five_percent_and_all_missing():
    x,y,c=fixture(p=5);x[0,0]=np.nan;x[:2,1]=np.nan;x[:,2]=np.nan;x[:,3]=2;x[:,4]=np.arange(20)*1e-10
    tx,_,s=fit_transform(x,y,c)
    assert s['missing_mask']==[True,False,False,True,True]
    assert s['variance_mask']==[True,False,False,False,False] and tx.shape==(20,1)


def test_fewer_than_two_and_empty_mask():
    x,y,c=fixture(n=2,p=1);x[0]=np.nan
    with pytest.raises(EvaluationError):fit_transform(x,y,c)
    x,y,c=fixture();x[:]=2
    with pytest.raises(EvaluationError,match='EMPTY_VARIANCE'):fit_transform(x,y,c)
    x[:]=np.nan
    with pytest.raises(EvaluationError,match='EMPTY_MISSINGNESS'):fit_transform(x,y,c)


def test_different_fitting_partitions_can_have_different_masks():
    x,y,c=fixture();a=fit_transform(x,y,c)[2];x[:2,0]=np.nan
    b=fit_transform(x,y,c)[2]
    assert a['missing_mask']!=b['missing_mask']


def test_zero_iqr_and_exact_arm_semantics():
    x,y,c=fixture(p=1);x[:]=0;x[-1]=100
    _,_,s=fit_transform(x,y,c,'P2')
    assert s['x_scale']==[1.] and s['counts']['zero_IQR']==1
    assert s['y_center']==y.mean() and s['y_scale']==y.std(ddof=0)
    _,_,s=fit_transform(x,y,c,'P1')
    assert s['upper'][0]==pytest.approx(np.quantile(x[:,0],.999,method='linear'))
    assert s['counts']['fit_clipped']==1
    with pytest.raises(EvaluationError):fit_transform(x,y,c,'P1+P2')


@pytest.mark.parametrize('attack',['feature_order','fit_identity','shape','tamper','schema','bad_scale','bad_bounds'])
def test_state_identity_and_integrity(attack):
    x,y,c=fixture();s=fit_transform(x,y,c,'P1')[2]
    if attack=='feature_order':
        with pytest.raises(EvaluationError):transform(x,c.feature_ids[::-1],s,c)
    elif attack=='fit_identity':
        other=FitContext('2'*64,c.row_ids,c.feature_ids,c.target_id,c.role,c.protocol_hash)
        with pytest.raises(EvaluationError):deserialize_state(serialize_state(s,c),other,fingerprint(s))
    elif attack=='tamper':
        data=json.loads(serialize_state(s,c));data['state']['y_center']+=1
        with pytest.raises(EvaluationError):deserialize_state(json.dumps(data),c,fingerprint(s))
    else:
        if attack=='shape':s['medians'].append(0)
        elif attack=='schema':s['schema']=2
        elif attack=='bad_scale':s['x_scale'][0]=0
        else:s['upper'][0]=-1e9
        with pytest.raises(EvaluationError):validate_state(s,c)


def test_numeric_extremes_overflow_and_nonfinite():
    x,y,c=fixture(p=1);x*=1e18
    assert np.isfinite(fit_transform(x,y,c)[0]).all()
    x,y,c=fixture(p=1);s=fit_transform(x,y,c)[2];s['x_scale']=[1e-300]
    with pytest.raises(EvaluationError):transform([[1e308]],c.feature_ids,s,c)
    x[:]=1e308;x[0]=-1e308
    with pytest.raises(EvaluationError):fit_transform(x,y,c)
    x,y,c=fixture();x[0,0]=np.inf
    s=fit_transform(x,y,c)[2]
    assert s['counts']['fit_infinite']==1
    assert np.isfinite(transform([[np.inf,np.nan,2]],c.feature_ids,s,c)[0]).all()


@pytest.mark.parametrize('y',[[1,1],[1,1+1e-13],[1,np.nan],[1,np.inf]])
def test_target_estimability(y):
    with pytest.raises(EvaluationError):estimable_target(y)


def test_source_sealing_and_no_destination_fit():
    x,y,c=fixture(role='source_full');s=fit_transform(x,y,c)[2];h=fingerprint(s)
    assert not authorize_external_transform(c,h,h,'2'*64,model_state_hash='3'*64,approved_model_hash='3'*64)['destination_fit_allowed']
    with pytest.raises(EvaluationError):authorize_external_transform(c,h,'4'*64,'2'*64,model_state_hash='3'*64,approved_model_hash='3'*64)
    with pytest.raises(EvaluationError):FitContext('0'*64,c.row_ids,c.feature_ids,'t','destination_eval','1'*64)


def test_fitted_mean_baseline_never_uses_evaluation_outcomes():
    from rosetta_thesis.preprocessing import fitted_mean_baseline
    x,y,c=fixture();state=fit_transform(x,y,c)[2]
    assert fitted_mean_baseline(state,c,3).tolist()==[y.mean()]*3


def test_rehashed_candidate_state_cannot_authorize_itself():
    x,y,c=fixture();state=fit_transform(x,y,c)[2];trusted=fingerprint(state)
    changed=copy.deepcopy(state);changed['y_center']+=1
    candidate=serialize_state(changed,c)
    with pytest.raises(EvaluationError):deserialize_state(candidate,c,trusted)
