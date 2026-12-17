"""Authorization regressions use spies/mock anchors and dispatch ZERO estimator fits."""
import copy,json
from dataclasses import replace,asdict
from types import MappingProxyType,SimpleNamespace
import numpy as np
import pytest
import rosetta_thesis.execution as ex
import rosetta_thesis.execution_contracts as contracts
import rosetta_thesis.linear_models as lm
import rosetta_thesis.comparison as engine
from rosetta_thesis.fingerprints import fingerprint,ordered_identity
from rosetta_thesis.preprocessing import EvaluationError,fit_transform
from rosetta_thesis.transfer_contracts import synthetic_transfer_permit,reviewed_transfer_permit
from rosetta_thesis.config import ACCEPTED_PROTOCOL_HASH
from task04_support import shared_budget


@pytest.fixture
def no_dispatch(monkeypatch):
    calls=[]
    def forbidden(*a,**k):calls.append('reached');raise AssertionError('Forbidden dispatch')
    monkeypatch.setattr(lm,'fit_transform',forbidden);monkeypatch.setattr(lm,'construct',forbidden)
    for cls in (lm.Lasso,lm.Ridge,lm.ElasticNet):monkeypatch.setattr(cls,'fit',forbidden)
    yield calls
    assert calls==[]


def record_for(data,plan):
    return {'task_id':'THESIS_TASK_05','scope':'research','datasets':[data.dataset_hash],
        'candidates':[lm.Candidate('Ridge',.01).identity],'targets':[data.target_id],'arms':['P0'],
        'split_hash':fingerprint(plan),'partition_hash':fingerprint(ex.partition_bindings(data,plan)),
        'execution_hash':fingerprint(ex.execution_identity()),'grid_scope':'REVIEWED_SMOKE','max_fits':54,
        'max_fit_seconds':600,'authorization':'EXPLICIT_REVIEWED_EXECUTION','protocol_hash':ACCEPTED_PROTOCOL_HASH}


def pin_mock(monkeypatch,record,purpose='research_fit'):
    monkeypatch.setattr(contracts,'REVIEWED_APPROVALS',MappingProxyType({'isolated-mock-review':
        {'purpose':purpose,'record_hash':fingerprint(record)}}))


@pytest.mark.parametrize('task',range(5,10))
def test_candidate_own_digest_never_authorizes_research(task,no_dispatch):
    data=ex.synthetic_fixture();plan=engine.synthetic_plan(data);record=record_for(data,plan);record['task_id']=f'THESIS_TASK_0{task}'
    with pytest.raises(EvaluationError,match='NO_REVIEWED_ANCHOR'):ex.reviewed_research_permit(record,fingerprint(record))


def test_missing_anchor_protocol_approval_and_empty_default(no_dispatch):
    assert dict(contracts.REVIEWED_APPROVALS)=={}
    for record,approval in [({'status':'ACCEPTED_METHOD_CONTRACT'},ACCEPTED_PROTOCOL_HASH),({},None),({},'missing-review')]:
        with pytest.raises(EvaluationError):ex.reviewed_research_permit(record,approval)


def test_fixed_registry_config_loader_mock_positive_without_hash_cycle(monkeypatch,tmp_path,no_dispatch):
    data=ex.synthetic_fixture();plan=engine.synthetic_plan(data);record=record_for(data,plan)
    path=tmp_path/'configs/authorizations/reviewed-approvals.json';path.parent.mkdir(parents=True)
    pin={'purpose':'research_fit','record_hash':fingerprint(record)}
    path.write_text(json.dumps({'schema':1,'approvals':{'isolated-mock-review':pin}}))
    before=fingerprint(ex.execution_identity())
    monkeypatch.setattr(contracts,'repository_root',lambda:tmp_path)
    registry=contracts._load_reviewed_approvals()
    assert registry['isolated-mock-review']==pin and fingerprint(ex.execution_identity())==before
    monkeypatch.setattr(contracts,'REVIEWED_APPROVALS',registry)
    assert contracts.reviewed_anchor('isolated-mock-review','research_fit',record)==pin['record_hash']
    with pytest.raises(TypeError):registry['arbitrary']='not-reviewed'


def test_missing_and_malformed_fixed_registry_fail_closed(monkeypatch,tmp_path,no_dispatch):
    monkeypatch.setattr(contracts,'repository_root',lambda:tmp_path)
    assert dict(contracts._load_reviewed_approvals())=={}
    path=tmp_path/'configs/authorizations/reviewed-approvals.json';path.parent.mkdir(parents=True)
    path.write_text(json.dumps({'schema':1,'approvals':{'bad':{'purpose':'research_fit','record_hash':'bad'}}}))
    with pytest.raises((ValueError,EvaluationError)):contracts._load_reviewed_approvals()


@pytest.fixture
def mock_research(monkeypatch):
    data=ex.synthetic_fixture();plan=engine.synthetic_plan(data);record=record_for(data,plan)
    # Isolated synthetic-backed research view. No Task2 matrix or actual research grant.
    view=SimpleNamespace(kind='research',dataset_hash=data.dataset_hash,target_id=data.target_id,
        ids=data.ids,features=data.features,groups=data.groups,verify=data.verify)
    validator=engine.validate_engine_plan
    monkeypatch.setattr(engine,'validate_engine_plan',lambda v,p:validator(data,p))
    return data,view,plan,record


def test_mock_independent_review_pin_positive_and_no_synthetic_bypass(monkeypatch,mock_research,no_dispatch):
    data,view,plan,record=mock_research;pin_mock(monkeypatch,record)
    permit=ex.reviewed_research_permit(record,'isolated-mock-review',data=view,plan=plan)
    assert permit.record['approval_record_hash']==fingerprint(record)
    assert permit.record['partitions']==ex.partition_bindings(data,plan)
    with pytest.raises(EvaluationError):ex.synthetic_permit([view],[lm.Candidate('Ridge',.01)],plan)


@pytest.mark.parametrize('field,value',[
    ('task_id','THESIS_TASK_06'),('datasets',['1'*64]),('targets',['wrong-probe']),('candidates',['2'*64]),
    ('grid_scope','REVIEWED_CORE'),('arms',['P1']),('split_hash','3'*64),('partition_hash','4'*64),
    ('execution_hash','5'*64),('max_fits',55),('max_fit_seconds',601),('protocol_hash','6'*64)])
def test_modified_reviewed_record_rejected(field,value,monkeypatch,mock_research,no_dispatch):
    _,view,plan,record=mock_research;pin_mock(monkeypatch,record);changed={**record,field:value}
    with pytest.raises(EvaluationError,match='RECORD_MISMATCH'):
        ex.reviewed_research_permit(changed,'isolated-mock-review',data=view,plan=plan)


@pytest.mark.parametrize('field,value',[
    ('datasets',[]),('arms',['bad']),('candidates',['not-a-digest']),('max_fits',True),
    ('max_fit_seconds',float('inf')),('task_id','THESIS_TASK_04'),('authorization','METHOD_ACCEPTED')])
def test_even_pinned_mock_record_must_validate_schema(field,value,monkeypatch,mock_research,no_dispatch):
    _,view,plan,record=mock_research;record={**record,field:value}
    # Nonfinite cannot even be canonicalized into an approval pin.
    if field=='max_fit_seconds':
        with pytest.raises((ValueError,EvaluationError)):contracts.validate_research_record(record)
        return
    pin_mock(monkeypatch,record)
    with pytest.raises((ValueError,EvaluationError)):ex.reviewed_research_permit(record,'isolated-mock-review',data=view,plan=plan)


def test_pinned_identity_must_match_verified_plan(monkeypatch,mock_research,no_dispatch):
    _,view,plan,record=mock_research
    for field,value in [('datasets',['1'*64]),('targets',['another-probe']),('split_hash','2'*64),('partition_hash','3'*64),('execution_hash','4'*64)]:
        changed={**record,field:value};pin_mock(monkeypatch,changed)
        with pytest.raises(EvaluationError,match='PLAN_IDENTITY_MISMATCH'):
            ex.reviewed_research_permit(changed,'isolated-mock-review',data=view,plan=plan)


@pytest.mark.parametrize('stage,role,indices',[
    ('L1:outer:0','outer_train',lambda p:p['outer'][0]['train']),
    ('L1:inner:0:1','inner_train',lambda p:p['outer'][0]['inner'][1]['train'])])
def test_exact_approved_fitting_partition_accepted(stage,role,indices):
    data=ex.synthetic_fixture();plan=engine.synthetic_plan(data);c=lm.Candidate('Ridge',.01)
    permit=ex.synthetic_permit([data],[c],plan);slice_=data.fitting_slice(indices(plan),role)
    permit.verify(slice_,c.identity,fingerprint(plan),'P0',stage,shared_budget())


@pytest.mark.parametrize('attack',[
    'outer_test','inner_validation','injected_outer_test','same_count_wrong_ids','reordered',
    'wrong_outer','wrong_inner','wrong_level','wrong_stage','wrong_role','content_tamper','budget','missing_budget'])
def test_wrong_partition_never_reaches_preprocessing_construction_or_fit(attack,no_dispatch,monkeypatch):
    data=ex.synthetic_fixture();plan=engine.synthetic_plan(data);c=lm.Candidate('Ridge',.01);budget=shared_budget()
    permit=ex.synthetic_permit([data],[c],plan);before=budget.snapshot()['attempted'];stage='L1:inner:0:0';role='inner_train'
    rows=plan['outer'][0]['inner'][0]['train'].copy()
    if attack=='outer_test':rows=plan['outer'][0]['test'];stage='L1:outer:0';role='outer_train'
    elif attack=='inner_validation':rows=plan['outer'][0]['inner'][0]['test']
    elif attack in ('injected_outer_test','same_count_wrong_ids'):rows[0]=plan['outer'][0]['test'][0]
    elif attack=='reordered':rows.reverse()
    elif attack=='wrong_outer':stage='L1:inner:1:0'
    elif attack=='wrong_inner':stage='L1:inner:0:1'
    elif attack=='wrong_level':stage='L2:inner:0:0'
    elif attack=='wrong_stage':stage='L1:source_final'
    elif attack=='wrong_role':role='outer_train'
    slice_=data.fitting_slice(rows,role)
    if attack=='content_tamper':slice_=replace(slice_,x=slice_.x+1)
    if attack=='budget':monkeypatch.setattr(budget,'max_fits',261)
    with pytest.raises(EvaluationError):lm.fit_scalar(slice_,c,'P0',fingerprint(plan),permit,None if attack=='missing_budget' else budget,stage)
    assert budget.snapshot()['attempted']==before


@pytest.mark.parametrize('attack',['partial_source','destination_source','wrong_source_stage'])
def test_source_final_exact_population_boundary(attack,no_dispatch):
    source=ex.synthetic_fixture();dest=ex.synthetic_fixture(seed=2,variant='destination');plan=engine.synthetic_plan(source,'L3')
    c=lm.Candidate('Ridge',.01);permit=ex.synthetic_permit([source],[c],plan);budget=shared_budget();before=budget.snapshot()['attempted']
    full=source.fitting_slice(list(range(80)),'source_full')
    permit.verify(full,c.identity,fingerprint(plan),'P0','L3:source_final',budget)
    slice_=source.fitting_slice(list(range(40)),'source_full') if attack=='partial_source' else dest.fitting_slice(list(range(80)),'source_full') if attack=='destination_source' else full
    with pytest.raises(EvaluationError):lm.fit_scalar(slice_,c,'P0',fingerprint(plan),permit,budget,'L3:inner:source:0' if attack=='wrong_source_stage' else 'L3:source_final')
    assert budget.snapshot()['attempted']==before


def test_explicit_synthetic_reference_contract_is_separate_and_exact(no_dispatch):
    data=ex.synthetic_fixture(n=20,p=3);plan=ex.synthetic_reference_plan(data);c=lm.Candidate('Ridge',.01)
    permit=ex.synthetic_permit([data],[c],plan);slice_=data.fitting_slice(list(range(20)),'outer_train')
    permit.verify(slice_,c.identity,fingerprint(plan),'P0','L1:outer:reference',shared_budget())
    with pytest.raises(EvaluationError):lm.fit_scalar(slice_,c,'P0',fingerprint(plan),permit,shared_budget(),'L1:outer:0')
    changed=copy.deepcopy(plan);changed['reference_train'].pop()
    with pytest.raises(EvaluationError):ex.synthetic_permit([data],[c],changed)
    with pytest.raises(EvaluationError):ex.synthetic_permit([data],[c],fingerprint(plan))


@pytest.fixture
def transfer_setup(monkeypatch):
    source=ex.synthetic_fixture();dest=ex.synthetic_fixture(seed=2,variant='destination')
    context=source.fitting_slice(list(range(80)),'source_full').context
    _,_,pre=fit_transform(source.x,source.y,context,'P0')
    meta={'preprocessing':pre,'target_units':'synthetic supplied units'}
    sealed={'status':'completed','science':'a'*64,'manifest_hash':'b'*64,'source_dataset_hash':source.dataset_hash,
        'state':{'context':asdict(context),'target_id':source.target_id,'metadata_hash':fingerprint(meta)}}
    calls=[]
    monkeypatch.setattr(engine,'load_state',lambda *a:(meta,b''))
    def reconstruct(*a):calls.append(True);return np.zeros(len(dest.ids))
    monkeypatch.setattr(engine,'reconstruct',reconstruct)
    grant=synthetic_transfer_permit(source,sealed,dest)
    return source,dest,sealed,grant,calls


def test_declared_synthetic_destination_and_source_units_accepted(transfer_setup):
    _,dest,sealed,grant,calls=transfer_setup
    pred,gates=engine.predict_destination(None,sealed,dest,dest.features,grant)
    assert len(pred)==80 and calls==[True] and gates['S2']=='NOT_VERIFIED'


@pytest.mark.parametrize('attack',['labels','features','rows','dataset','target','source_state','units','no_contract','source_not_sealed'])
def test_destination_identity_rejected_before_reconstruction(attack,transfer_setup):
    source,dest,sealed,grant,calls=transfer_setup;features=dest.features
    if attack=='labels':features=features[::-1]
    elif attack=='no_contract':grant=None
    elif attack=='source_not_sealed':sealed={**sealed,'status':'failed'}
    else:
        changes={'features':('feature_ids',list(features[::-1])),'rows':('destination_rows_hash','1'*64),
            'dataset':('destination_dataset_hash','2'*64),'source_state':('source_state_hash','3'*64),
            'units':('target_units','wrong-units'),'target':('source_target_id','wrong-probe')}
        key,value=changes[attack];record={**grant.record,key:value}
        if attack=='target':record['destination_target_id']='wrong-probe'
        # Isolated signed mock mismatch tests each field, independently of proof-tamper guard.
        grant=replace(grant,record=record,proof=ex._sign(record))
    with pytest.raises(EvaluationError):engine.predict_destination(None,sealed,dest,features,grant)
    assert calls==[]


def test_transfer_no_candidate_digest_anchor_and_mock_positive(monkeypatch,transfer_setup):
    _,_,_,grant,_=transfer_setup;record={**grant.record,'scope':'research'}
    with pytest.raises(EvaluationError):reviewed_transfer_permit(record,fingerprint(record))
    pin_mock(monkeypatch,record,'research_transfer')
    assert reviewed_transfer_permit(record,'isolated-mock-review').record==record
