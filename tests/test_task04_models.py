from dataclasses import replace
import math
import numpy as np
import pytest
from rosetta_thesis.linear_models import Candidate,candidates,construct,select_candidate,fit_scalar,diagnostic_summary
from rosetta_thesis.execution import synthetic_fixture,synthetic_permit,ExecutionPermit,DatasetAccess,reviewed_research_permit,synthetic_reference_plan
from rosetta_thesis.preprocessing import EvaluationError
from rosetta_thesis.fingerprints import fingerprint
from task04_support import direct_fit,shared_budget


@pytest.mark.parametrize('model,size',[('Lasso',5),('Ridge',5),('ElasticNet',10)])
def test_approved_candidates_and_settings(model,size):
    grid=candidates(model);assert len(grid)==size and len({c.identity for c in grid})==size
    assert {c.identity for c in grid}=={c.identity for c in grid[::-1]}
    for c in grid:
        params=construct(c,20).get_params()
        assert params['fit_intercept'] and not params['positive'] and params['tol']==1e-5 and params['random_state']==20261219
        assert params['alpha']==(20*c.lam if model=='Ridge' else c.lam)
        if model=='Ridge':assert params['solver']=='svd' and params['max_iter'] is None
        else:assert params['max_iter']==20000 and params['selection']=='cyclic' and not params['warm_start'] and not params['precompute'] and params['copy_X']


@pytest.mark.parametrize('model,lam,r',[('ridge',.1,None),('MLP',.1,None),('Ridge',0,None),('Ridge',float('nan'),None),('Lasso',.123,None),('ElasticNet',.1,.5),('Lasso',.1,.2)])
def test_unknown_models_grids_fail_closed(model,lam,r):
    with pytest.raises(EvaluationError):Candidate(model,lam,r)


@pytest.mark.parametrize('n',[20,40])
def test_independent_ridge_closed_form_and_objective(n):
    data,fit=direct_fit(n=n);pre=fit['preprocessing'];x=(data.x-np.array(pre['x_center']))/np.array(pre['x_scale'])
    y=(data.y-pre['y_center'])/pre['y_scale'];xc=x-x.mean(0);yc=y-y.mean();lam=fit['candidate'].lam
    expected=np.linalg.solve(xc.T@xc+n*lam*np.eye(x.shape[1]),xc.T@yc)
    assert fit['binding']['resolved_params']['alpha']==n*lam
    assert np.allclose(fit['estimator'].coef_,expected,atol=1e-10,rtol=1e-8)
    assert np.allclose(xc.T@(xc@expected-yc)/n+lam*expected,0,atol=1e-10)
    independent_objective=np.sum((yc-xc@expected)**2)/(2*n)+lam*np.sum(expected**2)/2
    assert independent_objective<=np.sum(yc**2)/(2*n)


@pytest.mark.parametrize('model',['Lasso','ElasticNet'])
def test_scalar_objective_kkt_and_determinism(model):
    data,fit=direct_fit(model=model);_,repeat=direct_fit(model=model)
    assert np.array_equal(fit['estimator'].coef_,repeat['estimator'].coef_)
    pre=fit['preprocessing'];x=(data.x-pre['x_center'])/pre['x_scale'];y=(data.y-pre['y_center'])/pre['y_scale']
    beta=fit['estimator'].coef_;b=fit['estimator'].intercept_;r=1 if model=='Lasso' else .8;lam=.01
    gradient=x.T@(x@beta+b-y)/len(x)+lam*(1-r)*beta
    active=np.abs(beta)>1e-8
    assert np.max(np.abs(gradient[active]+lam*r*np.sign(beta[active])))<1e-4
    assert (np.abs(gradient[~active])<=lam*r+1e-4).all()
    objective=np.sum((y-x@beta-b)**2)/(2*len(x))+lam*r*np.abs(beta).sum()+lam*(1-r)*np.sum(beta**2)/2
    assert objective<=np.sum((y-y.mean())**2)/(2*len(x))


def records_for(grid,scores):
    hashes=['a'*64,'b'*64,'c'*64]
    records={c.identity:[{'fold':i,'candidate_id':c.identity,'fit_hash':hashes[i],'status':'DEFINED','score':v} for i,v in enumerate(scores[j])] for j,c in enumerate(grid)}
    return records,hashes


def test_selection_absolute_tie_and_order_independence():
    grid=[Candidate('ElasticNet',.01,.2),Candidate('ElasticNet',.1,.2),Candidate('ElasticNet',.1,.8)]
    records,hashes=records_for(grid,[[.2]*3,[.2-0.5e-10]*3,[.2-0.9e-10]*3])
    assert select_candidate(grid,records,hashes)['selected']==grid[-1]
    assert select_candidate(grid[::-1],records,hashes)['selected']==grid[-1]
    # Compare every score to global maximum, not non-transitive sequential ties.
    records,hashes=records_for(grid,[[.2]*3,[.2-0.9e-10]*3,[.2-1.8e-10]*3])
    assert select_candidate(grid,records,hashes)['selected']==grid[1]
    records,hashes=records_for(grid,[[-1e8]*3,[-1e8-1e-4]*3,[-1e8-1e-3]*3])
    assert select_candidate(grid,records,hashes)['selected']==grid[0]


@pytest.mark.parametrize('attack',['missing','undefined','identity','nonfinite'])
def test_no_partial_inner_average(attack):
    c=Candidate('Ridge',.01);records,hashes=records_for([c],[[.1,.2,.9]])
    if attack=='missing':records[c.identity].pop()
    elif attack=='undefined':records[c.identity][0].update(status='UNDEFINED',score=None)
    elif attack=='identity':records[c.identity][0]['fit_hash']='d'*64
    else:records[c.identity][0]['score']=float('nan')
    result=select_candidate([c],records,hashes)
    assert result['status']=='failed' and result['selected'] is None


def test_equal_inner_fold_weight_and_diagnostic_no_amendment():
    c=Candidate('Ridge',.0001);records,hashes=records_for([c],[[.1,.2,.9]])
    result=select_candidate([c],records,hashes)
    assert result['max_mean_inner_r2']==pytest.approx(.4)
    summary=diagnostic_summary([result],[{'convergence_warning':True}],'Ridge')
    assert summary['review_requested'] and not summary['automatic_amendment']


def test_unauthorized_label_scalar_shape_and_budget_before_invocation(monkeypatch):
    import rosetta_thesis.linear_models as lm
    data=synthetic_fixture(n=20,p=3);candidate=Candidate('Ridge',.01);plan=synthetic_reference_plan(data);split=fingerprint(plan)
    slice_=data.fitting_slice(list(range(20)),'outer_train');budget=shared_budget();start=budget.snapshot()['attempted']
    called=[];monkeypatch.setattr(lm,'construct',lambda *a:called.append(True))
    with pytest.raises(EvaluationError):fit_scalar(slice_,candidate,'P0',split,None,budget,'L1:outer:0')
    grant=synthetic_permit([data],[candidate],plan)
    with pytest.raises(EvaluationError):fit_scalar(replace(slice_,y=slice_.y[:,None]),candidate,'P0',split,grant,budget,'L1:outer:0')
    fake=DatasetAccess(data.x+1,data.y,data.ids,data.features,data.groups,data.dataset_hash,'synthetic',data.recipe)
    with pytest.raises(EvaluationError):synthetic_permit([fake],[candidate],plan)
    with pytest.raises(EvaluationError):reviewed_research_permit({'scope':'research','task_id':'THESIS_TASK_04','authorization':'EXPLICIT_REVIEWED_EXECUTION'},'0'*64)
    assert budget.snapshot()['attempted']==start and not called


def test_fit_budget_guard_without_extra_fit(monkeypatch):
    import rosetta_thesis.linear_models as lm
    data=synthetic_fixture(n=20,p=3);c=Candidate('Ridge',.01);plan=synthetic_reference_plan(data);split=fingerprint(plan);grant=synthetic_permit([data],[c],plan)
    budget=shared_budget();before=budget.snapshot()['attempted'];monkeypatch.setattr(budget,'max_fits',before)
    original=lm.Ridge.fit;calls=[]
    monkeypatch.setattr(lm.Ridge,'fit',lambda *a,**k:calls.append(True))
    with pytest.raises(EvaluationError,match='BUDGET'):fit_scalar(data.fitting_slice(list(range(20)),'outer_train'),c,'P0',split,grant,budget,'L1:outer:reference')
    assert not calls and budget.snapshot()['attempted']==before


def test_finite_convergence_warning_kept(monkeypatch):
    import warnings
    import rosetta_thesis.linear_models as lm
    from sklearn.exceptions import ConvergenceWarning
    original=lm.Lasso.fit
    def warning_fit(self,x,y):
        result=original(self,x,y);warnings.warn('synthetic finite cap warning',ConvergenceWarning);self.n_iter_=20000;return result
    monkeypatch.setattr(lm.Lasso,'fit',warning_fit)
    _,fit=direct_fit('Lasso')
    assert fit['fit_receipt']['convergence_warning'] and fit['fit_receipt']['diagnostics']['iteration_cap_hit']
