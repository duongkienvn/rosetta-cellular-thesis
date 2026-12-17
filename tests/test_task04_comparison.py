import json,copy
import numpy as np
import pytest
from rosetta_thesis.comparison import nested_compare,fit_source,predict_destination,synthetic_plan,result_identity,resume_result,_select
from rosetta_thesis.execution import synthetic_fixture,synthetic_permit,execution_identity
from rosetta_thesis.linear_models import Candidate,predict_fit
from rosetta_thesis.artifacts import ArtifactStore
from rosetta_thesis.paths import PathGuard,protected_roots
from rosetta_thesis.fingerprints import fingerprint
from rosetta_thesis.preprocessing import EvaluationError
from task04_support import within_setup,shared_budget
from rosetta_thesis.transfer_contracts import synthetic_transfer_permit


@pytest.mark.parametrize('model',['Lasso','Ridge','ElasticNet'])
@pytest.mark.parametrize('arm',['P0','P1','P2'])
def test_nested_complete_exact_fit_count_and_resume(tmp_path,model,arm):
    data,plan,grid,grant,store=within_setup(tmp_path,model,arm)
    budget=shared_budget();before=budget.snapshot()['attempted']
    completed=nested_compare(data,plan,grid,arm,grant,budget,store)
    result=completed['result']
    assert result['scientific_complete'] and result['valid_rows']==80 and result['completed_outer_folds']==2
    assert result['accounting']=={'planned':6,'attempted':6,'successful':6,'failed':0,'not_run':0,'actual_research_fits':0}
    assert budget.snapshot()['attempted']-before==6
    assert len(result['states'])==2 and all(s['reconstruction']['status']=='PASS' for s in result['states'])
    reread=resume_result(data,plan,grid,arm,store,completed['expected_manifest_hash']);assert reread['scientific_complete']
    with pytest.raises(EvaluationError):resume_result(data,plan,grid,'P2' if arm!='P2' else 'P0',store,completed['expected_manifest_hash'])
    with pytest.raises(FileExistsError):nested_compare(data,plan,grid,arm,grant,budget,store)
    store.guard.child(store.root,'predictions.npz').write_bytes(b'tamper')
    with pytest.raises(ValueError):resume_result(data,plan,grid,arm,store,completed['expected_manifest_hash'])


def test_failed_selected_refit_no_fallback_incomplete_oof(tmp_path,monkeypatch):
    import rosetta_thesis.comparison as engine
    data,plan,grid,grant,store=within_setup(tmp_path,grid=[Candidate('Ridge',.01),Candidate('Ridge',1.)])
    original=engine.fit_scalar;outer_calls=[]
    def fail_outer(slice_,candidate,*args,**kwargs):
        if slice_.context.role=='outer_train':outer_calls.append(candidate.identity);raise EvaluationError('INJECTED_OUTER_FAILURE')
        return original(slice_,candidate,*args,**kwargs)
    monkeypatch.setattr(engine,'fit_scalar',fail_outer)
    result=nested_compare(data,plan,grid,'P0',grant,shared_budget(),store)['result']
    assert len(outer_calls)==2 and result['completed_outer_folds']==0 and result['expected_rows']==80
    assert not result['scientific_complete'] and result['metrics']['r2']['value'] is None and result['states']==[]
    assert result['accounting']['attempted']==8 and result['accounting']['not_run']==2


def test_invoked_unsuccessful_fit_is_counted(tmp_path,monkeypatch):
    import rosetta_thesis.linear_models as lm
    data,plan,grid,grant,store=within_setup(tmp_path)
    monkeypatch.setattr(lm.Ridge,'fit',lambda *a,**k:(_ for _ in ()).throw(RuntimeError('injected')))
    budget=shared_budget();before=budget.snapshot()['attempted']
    result=nested_compare(data,plan,grid,'P0',grant,budget,store)['result']
    assert budget.snapshot()['attempted']-before==4
    assert result['accounting']['failed']==4 and result['accounting']['attempted']==4 and result['accounting']['not_run']==2
    assert not result['scientific_complete']


def test_inner_slice_isolation_and_outer_mutation_invariance(monkeypatch):
    import rosetta_thesis.linear_models as lm
    seen=[];original=lm.fit_transform
    def trace(x,y,context,arm):
        assert x.shape==(20,6) and y.shape==(20,) and len(context.row_ids)==20
        out=original(x,y,context,arm);seen.append((x.copy(),y.copy(),out[0].copy()));return out
    monkeypatch.setattr(lm,'fit_transform',trace)
    selections=[]
    grid=[Candidate('Ridge',.01),Candidate('Ridge',1.)]
    for variant in ('plain','heldout_y','heldout_x'):
        data=synthetic_fixture(variant=variant);plan=synthetic_plan(data);ph=fingerprint(plan)
        grant=synthetic_permit([data],grid,plan);ledger=[]
        selections.append(_select(data,plan['outer'][0]['inner'],grid,'P0',ph,grant,shared_budget(),'L1',0,ledger)['selected'].identity)
    assert len(set(selections))==1
    assert all(np.array_equal(seen[i][0],seen[i+4][0]) and np.array_equal(seen[i][1],seen[i+4][1]) for i in range(8))


@pytest.mark.parametrize('model',['Lasso','Ridge','ElasticNet'])
def test_source_sealed_before_destination_and_destination_no_effect(tmp_path,model):
    data=synthetic_fixture();plan=synthetic_plan(data,'L3');grid=[Candidate(model,.01,.8 if model=='ElasticNet' else None)]
    grant=synthetic_permit([data],grid,plan);guard=PathGuard((tmp_path,),protected_roots())
    store=ArtifactStore(guard,tmp_path,result_identity(data,plan,grid,'P0','source-result'))
    before=shared_budget().snapshot()['attempted'];sealed=fit_source(data,plan,grid,'P0',grant,shared_budget(),store)
    assert sealed['status']=='completed' and shared_budget().snapshot()['attempted']-before==3
    first=synthetic_fixture(seed=1,variant='destination');second=synthetic_fixture(seed=2,variant='destination')
    first_grant=synthetic_transfer_permit(data,sealed,first);second_grant=synthetic_transfer_permit(data,sealed,second)
    reference=copy.deepcopy(sealed);a,gates=predict_destination(store,sealed,first,first.features,first_grant)
    b,_=predict_destination(store,sealed,second,second.features,second_grant)
    assert sealed==reference and not np.array_equal(a,b) and gates['S2']=='NOT_VERIFIED'
    assert shared_budget().snapshot()['attempted']-before==3
    bad=copy.deepcopy(sealed);bad['manifest_hash']='1'*64
    with pytest.raises(ValueError):predict_destination(store,bad,first,first.features,first_grant)
    with pytest.raises(EvaluationError):predict_destination(store,{'status':'failed'},first,first.features,first_grant)
