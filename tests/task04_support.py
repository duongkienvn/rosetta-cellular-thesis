import os
from pathlib import Path
from rosetta_thesis.paths import repository_root,PathGuard,protected_roots
from rosetta_thesis.execution import FitBudget,synthetic_fixture,synthetic_permit,synthetic_reference_plan
from rosetta_thesis.linear_models import Candidate,fit_scalar
from rosetta_thesis.fingerprints import fingerprint
from rosetta_thesis.comparison import synthetic_plan,result_identity
from rosetta_thesis.artifacts import ArtifactStore


def shared_budget():
    root=Path(os.environ.get('ROSETTA_TASK04_LEDGER_ROOT',str(repository_root()/'.local/task04v2/supplemental-budget')))
    return FitBudget(PathGuard((root,),protected_roots()),root,max_fits=260,max_seconds=600,task_id='THESIS_TASK_04_CORRECTIONS')


def direct_fit(model='Ridge',arm='P0',n=40,p=5,variant='plain',seed=20261219):
    data=synthetic_fixture(seed,n,p,variant);candidate=Candidate(model,.01,.8 if model=='ElasticNet' else None)
    plan=synthetic_reference_plan(data);split=fingerprint(plan)
    grant=synthetic_permit([data],[candidate],plan)
    fit=fit_scalar(data.fitting_slice(list(range(n)),'outer_train'),candidate,arm,split,grant,shared_budget(),'L1:outer:reference')
    return data,fit


def within_setup(tmp_path,model='Ridge',arm='P0',variant='plain',grid=None):
    data=synthetic_fixture(variant=variant);plan=synthetic_plan(data)
    grid=grid or [Candidate(model,.01,.8 if model=='ElasticNet' else None)]
    grant=synthetic_permit([data],grid,plan)
    guard=PathGuard((tmp_path,),protected_roots());store=ArtifactStore(guard,tmp_path,result_identity(data,plan,grid,arm,'synthetic-result'))
    return data,plan,grid,grant,store
