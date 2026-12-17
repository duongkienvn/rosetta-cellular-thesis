import copy,json,subprocess,sys
import numpy as np
import pytest
from rosetta_thesis.comparison import nested_compare,synthetic_plan,result_identity,fit_source,predict_destination,validate_engine_plan
from rosetta_thesis.execution import synthetic_fixture,synthetic_permit,reviewed_research_permit
from rosetta_thesis.linear_models import Candidate
from rosetta_thesis.artifacts import ArtifactStore
from rosetta_thesis.paths import PathGuard,protected_roots
from rosetta_thesis.preprocessing import EvaluationError
from rosetta_thesis.fingerprints import fingerprint
from task04_support import within_setup,shared_budget


def test_grouped_engine_preserves_rows_groups_and_negative_oof(tmp_path):
    data=synthetic_fixture();plan=synthetic_plan(data,'L2');grid=[Candidate('Ridge',.01)]
    grant=synthetic_permit([data],grid,plan);store=ArtifactStore(PathGuard((tmp_path,),protected_roots()),tmp_path,result_identity(data,plan,grid,'P0','grouped'))
    result=nested_compare(data,plan,grid,'P0',grant,shared_budget(),store)['result']
    assert result['scientific_complete'] and all(p['stats']['group_overlap']==0 for p in plan['outer'])
    data,plan,grid,grant,store=within_setup(tmp_path,variant='heldout_y')
    result=nested_compare(data,plan,grid,'P0',grant,shared_budget(),store)['result']
    assert result['scientific_complete'] and result['metrics']['r2']['value']<0


def test_reconstruction_failure_preserves_completed_fold_evidence(tmp_path,monkeypatch):
    import rosetta_thesis.comparison as engine
    data,plan,grid,grant,store=within_setup(tmp_path);original=engine.publish_state
    def broken(store,prefix,fit,x,ids,units,pred):
        return original(store,prefix,fit,x,ids,units,pred+1 if prefix.endswith('0') else pred)
    monkeypatch.setattr(engine,'publish_state',broken)
    outcome=nested_compare(data,plan,grid,'P0',grant,shared_budget(),store)['result']
    assert not outcome['scientific_complete'] and outcome['valid_rows']==40 and outcome['expected_rows']==80
    assert outcome['completed_outer_folds']==1 and len(outcome['states'])==1 and outcome['metrics']['r2']['value'] is None
    assert outcome['failures'][0]['reason']=='MODEL_RECONSTRUCTION_MISMATCH'


def test_source_final_failure_receipt_no_fallback(tmp_path,monkeypatch):
    import rosetta_thesis.comparison as engine
    data=synthetic_fixture();plan=synthetic_plan(data,'L3');grid=[Candidate('Ridge',.01)]
    grant=synthetic_permit([data],grid,plan);store=ArtifactStore(PathGuard((tmp_path,),protected_roots()),tmp_path,result_identity(data,plan,grid,'P0','source-fail'))
    original=engine.fit_scalar
    def fail(slice_,*args,**kwargs):
        if slice_.context.role=='source_full':raise EvaluationError('INJECTED_SOURCE_FAILURE')
        return original(slice_,*args,**kwargs)
    monkeypatch.setattr(engine,'fit_scalar',fail)
    result=fit_source(data,plan,grid,'P0',grant,shared_budget(),store)
    assert result['status']=='failed' and 'state' not in result
    record=json.loads((store.root/'source-failure.json').read_text())
    assert not record['scientific_complete'] and not record['runner_up_fallback'] and len(record['fit_ledger'])==2


def test_no_research_grant_from_task04_or_method_approval():
    record={'task_id':'THESIS_TASK_04','scope':'research','authorization':'EXPLICIT_REVIEWED_EXECUTION'}
    with pytest.raises(EvaluationError,match='RESEARCH_NOT_AUTHORIZED'):reviewed_research_permit(record,fingerprint(record))
    with pytest.raises(EvaluationError):reviewed_research_permit({'status':'ACCEPTED_METHOD_CONTRACT'},'0'*64)
    with pytest.raises(EvaluationError):synthetic_fixture(n=101)
    with pytest.raises(EvaluationError):synthetic_fixture(p=21)


def test_malicious_inner_plan_rejected_before_fit(tmp_path):
    data,plan,grid,grant,store=within_setup(tmp_path);budget=shared_budget();before=budget.snapshot()['attempted']
    plan['outer'][0]['inner'][0]['train'].append(plan['outer'][0]['test'][0])
    with pytest.raises(EvaluationError):nested_compare(data,plan,grid,'P0',grant,budget,store)
    assert budget.snapshot()['attempted']==before


def test_inference_module_does_not_import_sklearn():
    code="import sys; import rosetta_thesis.linear_state; assert not any(k=='sklearn' or k.startswith('sklearn.') for k in sys.modules)"
    subprocess.run([sys.executable,'-c',code],check=True,capture_output=True,text=True)
