"""Partition-aware scalar comparison and separately sealed source-only fitting."""
from io import BytesIO
from dataclasses import asdict
import json
import numpy as np
from .execution import DatasetAccess,execution_identity,ExecutionPermit
from .linear_models import fit_scalar,predict_fit,select_candidate
from .linear_state import publish_state,load_state,reconstruct
from .preprocessing import EvaluationError,fitted_mean_baseline,authorize_external_transform,FitContext
from .evaluation import r2,evaluate_oof,Metric
from .fingerprints import fingerprint,canonical_bytes,ordered_identity
from .contracts import RunIdentity,ResultContract,FailureRecord
from .contracts import digest
from .lifecycle import ExecutionLock
from .splits import assignments,namespace,partition,validate


def synthetic_plan(data,level='L1'):
    data.verify()
    if data.kind!='synthetic' or len(data.ids)<80 or level not in ('L1','L2','L3'):raise EvaluationError('TINY_VERIFICATION_PLAN_ONLY')
    ids=list(data.ids);groups=list(data.groups);full=list(range(len(ids)));grouped=level!='L1'
    ns=namespace('synthetic',level,'source' if level=='L3' else 'outer')
    folds=assignments(ids,groups,2,ns,grouped)
    plan={'schema':1,'kind':'SYNTHETIC_TASK04','ids':ids,'groups':groups,'level':level,'dataset_hash':data.dataset_hash,
        'registry_reference':{'scope':'synthetic-only','producer':'task04-fixture-v1'},'outer':[]}
    parts=[partition(ids,groups,[i for i in full if folds[i]!=j],[i for i in full if folds[i]==j]) for j in range(2)]
    if level=='L3':plan['tuning']=parts
    else:
        for j,part in enumerate(parts):
            train=part['train'];inner=assignments([ids[i] for i in train],[groups[i] for i in train],2,namespace('synthetic',level,'inner',j),grouped)
            part['inner']=[partition(ids,groups,[i for a,i in enumerate(train) if inner[a]!=k],[i for a,i in enumerate(train) if inner[a]==k]) for k in range(2)]
        plan['outer']=parts
    validate_engine_plan(data,plan)
    return plan


def validate_engine_plan(data,plan):
    data.verify()
    if plan['ids']!=list(data.ids) or plan['groups']!=list(data.groups) or plan['dataset_hash']!=data.dataset_hash:
        raise EvaluationError('PLAN_DATA_IDENTITY_MISMATCH')
    kind=plan.get('kind')
    if kind not in ('SYNTHETIC_TASK04','REVIEWED_TASK05_SMOKE'):validate(plan);return
    if kind=='SYNTHETIC_TASK04' and data.kind!='synthetic':raise EvaluationError('RESEARCH_CANNOT_USE_SYNTHETIC_PLAN')
    if kind=='REVIEWED_TASK05_SMOKE' and (data.kind!='research' or plan['level']!='L1'):raise EvaluationError('INVALID_REVIEWED_SMOKE_SCOPE')
    nouter=3 if kind=='REVIEWED_TASK05_SMOKE' else 2;ninner=2
    full=set(range(len(data.ids)));grouped=plan['level']!='L1'
    def check(p,parent):
        tr,te=p['train'],p['test']
        if any(type(i) is not int or not 0<=i<len(data.ids) for i in [*tr,*te]):raise EvaluationError('INVALID_PLAN_INDEX')
        if len(set(tr))!=len(tr) or len(set(te))!=len(te) or set(tr)&set(te) or set(tr)|set(te)!=parent or len(tr)<20 or not te:
            raise EvaluationError('PLAN_PARTITION_LEAKAGE')
        expected=partition(list(data.ids),list(data.groups),tr,te)
        if any(p[k]!=expected[k] for k in ('train_ids','test_ids','stats')):raise EvaluationError('PLAN_INDEX_IDENTITY')
        if grouped and (expected['stats']['group_overlap'] or expected['stats']['test_groups']<2):raise EvaluationError('PLAN_GROUP_LEAKAGE')
    parts=plan.get('tuning',[]) if plan['level']=='L3' else plan['outer']
    seen=[]
    for p in parts:
        check(p,full);seen+=p['test']
        if plan['level']!='L3':
            if len(p['inner'])!=ninner:raise EvaluationError('UNAUTHORIZED_INNER_COUNT')
            inner_seen=[]
            for q in p['inner']:check(q,set(p['train']));inner_seen+=q['test']
            if sorted(inner_seen)!=sorted(p['train']):raise EvaluationError('INNER_PLAN_COVERAGE')
    if len(parts)!=nouter or sorted(seen)!=sorted(full):raise EvaluationError('PLAN_COVERAGE')


def _execution_design(data,plan,grid,permit):
    if not isinstance(permit,ExecutionPermit):raise EvaluationError('EXPLICIT_EXECUTION_AUTHORIZATION_REQUIRED')
    if data.kind=='research':
        ref=plan.get('registry_reference',{})
        if set(ref)!={'scientific_hash','completion_hash','producer_code_hash','split_payload_hash'}:raise EvaluationError('APPROVED_REGISTRY_REFERENCE_REQUIRED')
        for value in ref.values():digest(value)
    if plan.get('kind')=='REVIEWED_TASK05_SMOKE':
        if permit.record.get('grid_scope')!='REVIEWED_SMOKE' or permit.record['task_id']!='THESIS_TASK_05' or len(grid)!=1:
            raise EvaluationError('SMOKE_CONFIGURATION_NOT_AUTHORIZED')
    elif permit.record.get('grid_scope')=='REVIEWED_SMOKE':raise EvaluationError('SMOKE_CANNOT_SUBSTITUTE_CORE_PLAN')


def result_identity(data,plan,grid,arm,run_id):
    spec={'data':data.dataset_hash,'target':data.target_id,'plan_hash':fingerprint(plan),
        'approved_registry':plan.get('registry_reference',{'producer_code':plan.get('generator_code_sha256'),'approved_preparation':plan.get('approved_preparation_hash')}),
        'grid':[c.declaration for c in sorted(grid,key=lambda c:c.identity)],'arm':arm,'execution':execution_identity()}
    return RunIdentity(run_id,'scalar-result','THESIS_TASK_04' if data.kind=='synthetic' else 'REVIEWED_RESEARCH_EXECUTION',fingerprint(spec))


def _select(data,inner,grid,arm,plan_hash,permit,budget,level,outer,ledger):
    records={c.identity:[] for c in grid};hashes=[]
    for number,p in enumerate(inner):
        slice_=data.fitting_slice(p['train'],'inner_train');hashes.append(slice_.context.identity)
        for candidate in grid:
            row={'fold':number,'candidate_id':candidate.identity,'fit_hash':slice_.context.identity,'status':'FAILED','score':None}
            try:
                fit=fit_scalar(slice_,candidate,arm,plan_hash,permit,budget,f'{level}:inner:{outer}:{number}')
                ledger.append(fit['fit_receipt'])
                prediction=predict_fit(fit,data.x[p['test']],data.features)
                score=r2(data.y[p['test']],prediction)
                row.update({'status':score.status,'score':score.value,'reason':score.reason,'fit_diagnostics':fit['fit_receipt']['diagnostics']})
            except Exception as exc:
                if hasattr(exc,'fit_receipt'):ledger.append(exc.fit_receipt)
                row['reason']=getattr(exc,'code',type(exc).__name__)
            records[candidate.identity].append(row)
    return select_candidate(grid,records,hashes)


def _selection_record(selection):
    return {k:(v.declaration if k=='selected' and v is not None else v) for k,v in selection.items()}


def nested_compare(data,plan,grid,arm,permit,budget,store,units='synthetic supplied units'):
    validate_engine_plan(data,plan)
    if plan['level'] not in ('L1','L2') or not grid or len({c.model for c in grid})!=1:raise EvaluationError('SCALAR_WITHIN_GRID_REQUIRED')
    expected=result_identity(data,plan,grid,arm,store.run.run_id)
    if expected!=store.run:raise EvaluationError('RESULT_IDENTITY_MISMATCH')
    if (store.root/'complete.json').exists():raise FileExistsError('Canonical result already complete')
    _execution_design(data,plan,grid,permit)
    lock=ExecutionLock(store.guard,store.root/'execution.lock',store.run).acquire()
    try:
        n=len(data.ids);pred=np.full(n,np.nan);baseline=np.full(n,np.nan);valid=np.zeros(n,dtype=bool);folds=np.full(n,-1,dtype=int)
        selection_records=[];states=[];ledger=[];failures=[];names=[];completed=0;plan_hash=fingerprint(plan)
        for outer,p in enumerate(plan['outer']):
            for i in p['test']:folds[i]=outer
            selection=_select(data,p['inner'],grid,arm,plan_hash,permit,budget,plan['level'],outer,ledger)
            selection_records.append(_selection_record(selection))
            if selection['status']!='completed':failures.append({'outer':outer,'reason':'NO_VALID_CANDIDATE'});continue
            try:
                slice_=data.fitting_slice(p['train'],'outer_train')
                fit=fit_scalar(slice_,selection['selected'],arm,plan_hash,permit,budget,f"{plan['level']}:outer:{outer}")
                ledger.append(fit['fit_receipt']);values=predict_fit(fit,data.x[p['test']],data.features)
                reference=publish_state(store,f'states/outer-{outer}',fit,data.x[p['test']],p['test_ids'],units,values)
                states.append(reference);names+=reference['names'];pred[p['test']]=values;valid[p['test']]=True
                baseline[p['test']]=fitted_mean_baseline(fit['preprocessing'],fit['context'],len(p['test']));completed+=1
            except Exception as exc:
                if hasattr(exc,'fit_receipt') and not any(r['attempt_id']==exc.fit_receipt['attempt_id'] for r in ledger):ledger.append(exc.fit_receipt)
                failures.append({'outer':outer,'reason':getattr(exc,'code',type(exc).__name__)})
        complete=bool(valid.all() and completed==len(plan['outer']) and not failures)
        outcome=evaluate_oof(data.ids,data.ids,data.target_id,data.target_id,units,units,data.y,pred,folds.tolist(),expected_fold_ids=folds.tolist(),baseline=baseline) if complete else {'r2':Metric('UNDEFINED',None,'INCOMPLETE_OOF')}
        from dataclasses import is_dataclass
        def plain(value):
            if is_dataclass(value):return asdict(value)
            if isinstance(value,dict):return {k:plain(v) for k,v in value.items()}
            return value
        planned=sum(len(p['inner'])*len(grid)+1 for p in plan['outer'])
        result={'schema':1,'scientific_complete':complete,'status':'completed' if complete else 'failed',
            'expected_rows':n,'valid_rows':int(valid.sum()),'expected_targets':1,'valid_targets':int(complete),
            'planned_outer_folds':len(plan['outer']),'completed_outer_folds':completed,'metrics':plain(outcome),
            'selections':selection_records,'failures':failures,'states':states,'fit_ledger':ledger,
            'accounting':{'planned':planned,'attempted':len(ledger),'successful':sum(r['status']=='successful' for r in ledger),
                'failed':sum(r['status']=='failed' for r in ledger),'not_run':planned-len(ledger),'actual_research_fits':len(ledger) if data.kind=='research' else 0},
            'run_identity':asdict(store.run),'target_id':data.target_id,'units':units,'alignment_hash':fingerprint(data.ids)}
        data_bytes=BytesIO();np.savez(data_bytes,row_ids=np.asarray(data.ids),observed_y=data.y,predicted_y=pred,valid_mask=valid,fold_ids=folds,fitting_mean_baseline=baseline)
        store.publish('predictions.npz',data_bytes.getvalue());store.publish('result.json',canonical_bytes(result));names+=['predictions.npz','result.json']
        from .provenance import sha256_file
        ResultContract(store.run,'completed' if complete else 'failed',n,1,len(plan['outer']),int(valid.sum()),int(complete),completed,complete,
            result['alignment_hash'],(),tuple(FailureRecord('OUTER_FAILED',f"outer={f['outer']}; {f['reason']}",()) for f in failures),
            tuple(sha256_file(store.root/name) for name in names),('exact_once_OOF','all_states_reconstructed','identities_verified'))
        mh=store.seal(store.run.scientific_hash,names)
        return {'result':result,'expected_manifest_hash':mh,'science':store.run.scientific_hash}
    finally:lock.release()


def fit_source(data,plan,grid,arm,permit,budget,store,units='synthetic supplied units'):
    validate_engine_plan(data,plan)
    if plan['level']!='L3' or len({c.model for c in grid})!=1:raise EvaluationError('SOURCE_ONLY_PLAN_REQUIRED')
    if result_identity(data,plan,grid,arm,store.run.run_id)!=store.run:raise EvaluationError('SOURCE_RESULT_IDENTITY')
    if (store.root/'complete.json').exists():raise FileExistsError('Canonical source already sealed')
    _execution_design(data,plan,grid,permit)
    lock=ExecutionLock(store.guard,store.root/'execution.lock',store.run).acquire()
    ledger=[]
    try:
        plan_hash=fingerprint(plan);selection=_select(data,plan['tuning'],grid,arm,plan_hash,permit,budget,'L3','source',ledger)
        if selection['status']!='completed':raise EvaluationError('SOURCE_SELECTION_FAILED')
        fit=fit_scalar(data.fitting_slice(list(range(len(data.ids))),'source_full'),selection['selected'],arm,plan_hash,permit,budget,'L3:source_final')
        ledger.append(fit['fit_receipt']);values=predict_fit(fit,data.x,data.features)
        reference=publish_state(store,'source-final',fit,data.x,data.ids,units,values)
        store.publish('source-result.json',canonical_bytes({'selection':_selection_record(selection),'fit_ledger':ledger,'state':reference,'semantic_gate':'S2_NOT_VERIFIED'}))
        mh=store.seal(store.run.scientific_hash,[*reference['names'],'source-result.json'])
        return {'status':'completed','state':reference,'science':store.run.scientific_hash,'manifest_hash':mh,'source_dataset_hash':data.dataset_hash}
    except Exception as exc:
        if hasattr(exc,'fit_receipt') and not any(r['attempt_id']==exc.fit_receipt['attempt_id'] for r in ledger):ledger.append(exc.fit_receipt)
        store.publish('source-failure.json',canonical_bytes({'status':'failed','scientific_complete':False,
            'reason':getattr(exc,'code',type(exc).__name__),'fit_ledger':ledger,'runner_up_fallback':False}))
        mh=store.seal(store.run.scientific_hash,['source-failure.json'])
        return {'status':'failed','reason':getattr(exc,'code',type(exc).__name__),'science':store.run.scientific_hash,'manifest_hash':mh}
    finally:lock.release()


def predict_destination(source_store,sealed,destination,feature_ids,authorization):
    if sealed.get('status')!='completed':raise EvaluationError('UNSEALED_OR_FAILED_SOURCE')
    from .transfer_contracts import TransferPermit
    if not isinstance(authorization,TransferPermit):raise EvaluationError('EXPLICIT_TRANSFER_AUTHORIZATION_REQUIRED')
    authorization.verify(sealed,destination,feature_ids)
    context=FitContext(**{**sealed['state']['context'],'row_ids':tuple(sealed['state']['context']['row_ids']),
        'feature_ids':tuple(sealed['state']['context']['feature_ids'])})
    meta,data=load_state(source_store,sealed['state'],sealed['science'],sealed['manifest_hash'],context,sealed['state']['target_id'])
    if meta['target_units']!=authorization.record['target_units']:raise EvaluationError('TRANSFER_TARGET_UNIT_MISMATCH')
    destination.verify()
    gates=authorize_external_transform(context,fingerprint(meta['preprocessing']),fingerprint(meta['preprocessing']),destination.dataset_hash,
        model_state_hash=sealed['state']['metadata_hash'],approved_model_hash=sealed['state']['metadata_hash'])
    return reconstruct(meta,data,destination.x,destination.features,context,context.target_id),gates


def resume_result(data,plan,grid,arm,store,expected_manifest_hash):
    expected=result_identity(data,plan,grid,arm,store.run.run_id)
    if expected!=store.run:raise EvaluationError('RESUME_EXECUTION_FINGERPRINT_MISMATCH')
    lock=ExecutionLock(store.guard,store.root/'execution.lock',expected).acquire()
    try:
        lock.verify_resume(store,expected_manifest_hash)
        return json.loads(store.guard.child(store.root,'result.json').read_text())
    finally:lock.release()
