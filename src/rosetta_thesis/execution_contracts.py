"""Reviewed approval pins and exact fitting partitions, independent of candidate slices."""
from types import MappingProxyType
from .fingerprints import fingerprint,ordered_identity
from .contracts import digest
from .config import ACCEPTED_PROTOCOL_HASH
from .preprocessing import FitContext,EvaluationError
from .paths import repository_root
import json

# Updating this reviewed trust configuration is a separate approval action.
# No runtime argument, candidate record, digest or protocol approval populates it.
def _load_reviewed_approvals():
    # Fixed checkout-owned configuration, never a path/digest supplied by the issuer caller.
    # Kept outside *.py execution identity so pinning a record cannot create a hash cycle.
    path=repository_root()/'configs/authorizations/reviewed-approvals.json'
    if not path.is_file():return MappingProxyType({})
    value=json.loads(path.read_text(encoding='utf-8'))
    if (type(value) is not dict or set(value)!={'schema','approvals'} or type(value['schema']) is not int or value['schema']!=1 or
        type(value['approvals']) is not dict):raise EvaluationError('INVALID_REVIEWED_APPROVAL_REGISTRY')
    for name,anchor in value['approvals'].items():
        if (type(name) is not str or not name or type(anchor) is not dict or set(anchor)!={'purpose','record_hash'} or
            anchor['purpose'] not in ('research_fit','research_transfer')):raise EvaluationError('INVALID_REVIEWED_APPROVAL_PIN')
        digest(anchor['record_hash'])
    return MappingProxyType(value['approvals'])


REVIEWED_APPROVALS=_load_reviewed_approvals()


def reviewed_anchor(approval_id,purpose,record):
    if type(approval_id) is not str or approval_id not in REVIEWED_APPROVALS:
        raise EvaluationError('RESEARCH_NOT_AUTHORIZED_NO_REVIEWED_ANCHOR')
    anchor=REVIEWED_APPROVALS[approval_id]
    if set(anchor)!={'purpose','record_hash'} or anchor['purpose']!=purpose:
        raise EvaluationError('REVIEWED_APPROVAL_PURPOSE_MISMATCH')
    digest(anchor['record_hash'])
    if fingerprint(record)!=anchor['record_hash']:raise EvaluationError('REVIEWED_AUTHORIZATION_RECORD_MISMATCH')
    return anchor['record_hash']


def synthetic_reference_plan(data):
    data.verify()
    if data.kind!='synthetic':raise EvaluationError('SYNTHETIC_REFERENCE_ONLY')
    return {'schema':1,'kind':'SYNTHETIC_REFERENCE_TASK04','level':'L1','dataset_hash':data.dataset_hash,
        'ids':list(data.ids),'groups':list(data.groups),'features':list(data.features),
        'reference_train':list(range(len(data.ids)))}


def partition_bindings(data,plan):
    """Derive expected ordered contexts from verified plans, never from a FitSlice."""
    data.verify()
    reference=plan.get('kind')=='SYNTHETIC_REFERENCE_TASK04'
    if reference:
        if plan!=synthetic_reference_plan(data):raise EvaluationError('INVALID_SYNTHETIC_REFERENCE_PARTITION')
    else:
        from .comparison import validate_engine_plan
        validate_engine_plan(data,plan)
    level=plan['level'];bindings={}
    def add(stage,indices,role,outer=None,inner=None,source=None):
        rows=tuple(data.ids[i] for i in indices)
        context=FitContext(data.dataset_hash,rows,data.features,data.target_id,role,ACCEPTED_PROTOCOL_HASH)
        bindings[stage]={'evaluation_level':level,'role':role,'outer_fold':outer,'inner_fold':inner,'source_stage':source,
            'fit_hash':context.identity,'ordered_rows_hash':ordered_identity(rows),'n_fitting':len(rows),
            'feature_hash':ordered_identity(data.features),'dataset_hash':data.dataset_hash,'target_id':data.target_id}
    if reference:add('L1:outer:reference',plan['reference_train'],'outer_train',outer='reference')
    elif level=='L3':
        for j,p in enumerate(plan['tuning']):add(f'L3:inner:source:{j}',p['train'],'inner_train',inner=j,source='tuning')
        add('L3:source_final',list(range(len(data.ids))),'source_full',source='final')
    else:
        for i,p in enumerate(plan['outer']):
            add(f'{level}:outer:{i}',p['train'],'outer_train',outer=i)
            for j,q in enumerate(p['inner']):add(f'{level}:inner:{i}:{j}',q['train'],'inner_train',outer=i,inner=j)
    return bindings


def validate_research_record(record):
    required={'task_id','scope','datasets','candidates','targets','arms','split_hash','partition_hash','execution_hash',
        'grid_scope','max_fits','max_fit_seconds','authorization','protocol_hash'}
    if type(record) is not dict or set(record)!=required:raise EvaluationError('INVALID_RESEARCH_GRANT_SCHEMA')
    if (record['task_id'] not in tuple(f'THESIS_TASK_0{i}' for i in range(5,10)) or record['scope']!='research' or
        record['authorization']!='EXPLICIT_REVIEWED_EXECUTION' or record['protocol_hash']!=ACCEPTED_PROTOCOL_HASH or
        record['grid_scope'] not in ('REVIEWED_SMOKE','REVIEWED_DIAGNOSTIC','REVIEWED_CORE')):
        raise EvaluationError('INVALID_RESEARCH_GRANT_SCOPE')
    for key in ('datasets','candidates','targets','arms'):
        values=record[key]
        if type(values) is not list or not values or any(type(v) is not str or not v for v in values) or len(set(values))!=len(values):
            raise EvaluationError('INVALID_RESEARCH_GRANT_IDENTITIES')
    if len(record['datasets'])!=1 or len(record['targets'])!=1 or any(a not in ('P0','P1','P2') for a in record['arms']):
        raise EvaluationError('INVALID_RESEARCH_SCALAR_SCOPE')
    for value in record['datasets']+record['candidates']+[record[k] for k in ('split_hash','partition_hash','execution_hash')]:digest(value)
    import math
    if (type(record['max_fits']) is not int or record['max_fits']<1 or type(record['max_fit_seconds']) not in (int,float) or
        not math.isfinite(record['max_fit_seconds']) or record['max_fit_seconds']<=0):raise EvaluationError('INVALID_FIT_BUDGET')
