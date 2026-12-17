"""Explicit capabilities, regenerative synthetic fixtures and owner-safe fit budgets."""
from dataclasses import dataclass,field
import hashlib,hmac,secrets,json,time,uuid,math,platform
from pathlib import Path
import importlib.metadata
import numpy as np
from .fingerprints import fingerprint,canonical_bytes,ordered_identity
from .paths import PathGuard
from .provenance import sha256_file
from .artifacts import publish_json
from .lifecycle import ExecutionLock
from .contracts import RunIdentity
from .preprocessing import FitContext,EvaluationError
from .config import ACCEPTED_PROTOCOL_HASH
from .execution_contracts import partition_bindings,synthetic_reference_plan,reviewed_anchor,validate_research_record

_KEY=secrets.token_bytes(32)


def _sign(value):return hmac.new(_KEY,canonical_bytes(value),hashlib.sha256).hexdigest()


def execution_identity():
    from threadpoolctl import threadpool_info
    return {'code':{p.name:sha256_file(p) for p in sorted(Path(__file__).parent.glob('*.py'))},
        'environment':{'python':platform.python_version(),
            'versions':{k:importlib.metadata.version(k) for k in ['numpy','scipy','scikit-learn','threadpoolctl']},
            'numeric_backends':[{k:v for k,v in info.items() if k in ('user_api','internal_api','version','architecture')} for info in threadpool_info()]},
        'BLAS_threads':1,'protocol':ACCEPTED_PROTOCOL_HASH}


def _array_hash(x):
    a=np.asarray(x,dtype='<f8').copy();a[np.isnan(a)]=np.nan
    return hashlib.sha256(a.tobytes()).hexdigest()


def _recipe(seed,n,p,variant):
    if type(seed) is not int or not 2<=n<=100 or not 1<=p<=20 or variant not in ('plain','missing','heldout_y','heldout_x','destination'):
        raise EvaluationError('INVALID_SYNTHETIC_RECIPE')
    rng=np.random.default_rng(seed);x=rng.normal(size=(n,p));beta=np.linspace(-1,1,p)
    y=x@beta+.1*rng.normal(size=n)+2
    if variant=='missing':
        x[0,0]=np.nan
        if p>=3:x[:,p-1]=1
    elif variant in ('heldout_y','heldout_x'):
        from .splits import assignments,namespace
        folds=assignments([f'synthetic-r{i}' for i in range(n)],[f'g{i//4}' for i in range(n)],2,namespace('synthetic','L1','outer'),False)
        heldout=np.asarray(folds)==0
        if variant=='heldout_y':y[heldout]+=100
        else:x[heldout]*=100
    elif variant=='destination':x=x*2+4;y=y-30
    return x,y


@dataclass(frozen=True)
class FitSlice:
    x: np.ndarray=field(repr=False)
    y: np.ndarray=field(repr=False)
    context: FitContext
    kind: str
    proof: str

    def binding(self):return {'context':self.context.identity,'kind':self.kind,'X':_array_hash(self.x),'y':_array_hash(self.y)}

    def verify(self):
        if not hmac.compare_digest(self.proof,_sign(self.binding())):raise EvaluationError('UNVERIFIED_FITTING_SLICE')
        if self.x.shape!=(len(self.context.row_ids),len(self.context.feature_ids)) or self.y.shape!=(len(self.x),):
            raise EvaluationError('SCALAR_FITTING_SHAPE')


class DatasetAccess:
    """Owns data; fit methods receive signed slice copies, never this complete view."""
    def __init__(self,x,y,ids,features,groups,dataset_hash,kind,recipe=None,target_id='synthetic-y',_origin=None):
        if kind=='research' and _origin is not _KEY:raise EvaluationError('TRUSTED_RESEARCH_LOADER_REQUIRED')
        self.x=np.asarray(x,dtype=np.float64).copy();self.y=np.asarray(y,dtype=np.float64).copy()
        self.ids=tuple(ids);self.features=tuple(features);self.groups=tuple(groups);self.dataset_hash=dataset_hash;self.kind=kind;self.recipe=recipe;self.target_id=target_id
        ordered_identity(self.ids);ordered_identity(self.features)
        if self.x.shape!=(len(ids),len(features)) or self.y.shape!=(len(ids),):raise EvaluationError('SCALAR_DATA_SHAPE')
        self._proof=_sign(self._binding());self.x.flags.writeable=False;self.y.flags.writeable=False

    def _binding(self):return {'data':self.dataset_hash,'kind':self.kind,'target':self.target_id,'ids':self.ids,'features':self.features,'groups':self.groups,'X':_array_hash(self.x),'y':_array_hash(self.y)}

    def verify(self):
        if not hmac.compare_digest(self._proof,_sign(self._binding())):raise EvaluationError('DATA_CONTENT_CHANGED')
        if self.kind=='synthetic':
            if self.recipe is None:raise EvaluationError('SYNTHETIC_RECIPE_REQUIRED')
            x,y=_recipe(**self.recipe)
            if not np.array_equal(x,self.x,equal_nan=True) or not np.array_equal(y,self.y):raise EvaluationError('NOT_REGENERATIVE_SYNTHETIC_DATA')
            expected=fingerprint({'recipe':self.recipe,'X':_array_hash(x),'y':_array_hash(y)})
            if (self.target_id!='synthetic-y' or self.dataset_hash!=expected or self.ids!=tuple(f'synthetic-r{i}' for i in range(len(x))) or
                self.features!=tuple(f'f{i}' for i in range(x.shape[1])) or self.groups!=tuple(f'g{i//4}' for i in range(len(x)))):
                raise EvaluationError('SYNTHETIC_IDENTITY_MISMATCH')
        elif self.kind!='research':raise EvaluationError('UNKNOWN_DATA_KIND')

    def fitting_slice(self,indices,role):
        self.verify();ix=list(indices)
        if not ix or len(set(ix))!=len(ix) or any(type(i) is not int or not 0<=i<len(self.ids) for i in ix):raise EvaluationError('INVALID_FIT_INDICES')
        c=FitContext(self.dataset_hash,tuple(self.ids[i] for i in ix),self.features,self.target_id,role,ACCEPTED_PROTOCOL_HASH)
        x=self.x[ix].copy();y=self.y[ix].copy();x.flags.writeable=False;y.flags.writeable=False
        binding={'context':c.identity,'kind':self.kind,'X':_array_hash(x),'y':_array_hash(y)}
        return FitSlice(x,y,c,self.kind,_sign(binding))


def synthetic_fixture(seed=20261219,n=80,p=6,variant='plain'):
    recipe={'seed':seed,'n':n,'p':p,'variant':variant};x,y=_recipe(**recipe)
    identity=fingerprint({'recipe':recipe,'X':_array_hash(x),'y':_array_hash(y)})
    return DatasetAccess(x,y,[f'synthetic-r{i}' for i in range(n)],[f'f{i}' for i in range(p)],
        [f'g{i//4}' for i in range(n)],identity,'synthetic',recipe)


def research_access(checkout,trust,dataset,target):
    from .trusted_data import load_task02
    data,_=load_task02(checkout,trust);d=data[dataset]
    if target not in d['y'].columns:raise EvaluationError('UNKNOWN_RESEARCH_TARGET')
    return DatasetAccess(d['X'].to_numpy(),d['y'][target].to_numpy(),d['ids'],d['X'].columns,d['groups'],d['dataset_hash'],
        'research',target_id=target,_origin=_KEY)


@dataclass(frozen=True)
class ExecutionPermit:
    record: dict
    proof: str

    def verify(self,slice_,candidate_id,split_hash,arm,stage,budget=None):
        if not hmac.compare_digest(self.proof,_sign(self.record)):raise EvaluationError('UNVERIFIED_EXECUTION_PERMIT')
        slice_.verify();r=self.record
        if (slice_.kind!=r['scope'] or slice_.context.dataset_hash not in r['datasets'] or candidate_id not in r['candidates'] or
            split_hash!=r['split_hash'] or arm not in r['arms'] or slice_.context.target_id not in r['targets'] or
            fingerprint(execution_identity())!=r['execution_hash']):raise EvaluationError('EXECUTION_IDENTITY_NOT_AUTHORIZED')
        if slice_.kind=='synthetic' and (len(slice_.x)>100 or slice_.x.shape[1]>20):raise EvaluationError('SYNTHETIC_SIZE_CAP')
        expected=r['partitions'].get(stage)
        if (expected is None or slice_.context.identity!=expected['fit_hash'] or slice_.context.role!=expected['role'] or
            ordered_identity(slice_.context.row_ids)!=expected['ordered_rows_hash'] or
            ordered_identity(slice_.context.feature_ids)!=expected['feature_hash']):
            raise EvaluationError('FITTING_PARTITION_NOT_AUTHORIZED_FOR_STAGE')
        if budget is not None and (budget.run.experiment_id!=r['task_id'] or budget.max_fits!=r['max_fits'] or budget.max_seconds!=r['max_fit_seconds']):
            raise EvaluationError('EXECUTION_BUDGET_IDENTITY_MISMATCH')


def synthetic_permit(fixtures,candidates,plan,arms=('P0','P1','P2')):
    if not fixtures or not candidates or not arms or any(a not in ('P0','P1','P2') for a in arms):raise EvaluationError('EMPTY_OR_INVALID_SYNTHETIC_GRANT')
    if len(fixtures)!=1 or not isinstance(plan,dict):raise EvaluationError('EXPLICIT_SCALAR_PARTITION_PLAN_REQUIRED')
    for fixture in fixtures:
        fixture.verify()
        if fixture.kind!='synthetic':raise EvaluationError('RESEARCH_NOT_SYNTHETIC')
    for candidate in candidates:candidate.validate()
    record={'task_id':'THESIS_TASK_04_CORRECTIONS','scope':'synthetic','datasets':[f.dataset_hash for f in fixtures],
        'candidates':[c.identity for c in candidates],'targets':['synthetic-y'],'arms':list(arms),'split_hash':fingerprint(plan),
        'partitions':partition_bindings(fixtures[0],plan),'protocol_hash':ACCEPTED_PROTOCOL_HASH,
        'authorization':'TASK04_REVIEW_CORRECTIONS_SUPPLEMENT_260',
        'execution_hash':fingerprint(execution_identity()),'grid_scope':'TINY_SYNTHETIC_VERIFICATION','max_fits':260,'max_fit_seconds':600}
    return ExecutionPermit(record,_sign(record))


def reviewed_research_permit(record,approval_id,*,data=None,plan=None):
    """Approval ID resolves only through separately reviewed pins; no digest argument."""
    trusted=reviewed_anchor(approval_id,'research_fit',record)
    validate_research_record(record)
    if data is None or plan is None or data.kind!='research':raise EvaluationError('VERIFIED_RESEARCH_PLAN_REQUIRED')
    partitions=partition_bindings(data,plan)
    if (record['datasets']!=[data.dataset_hash] or record['targets']!=[data.target_id] or record['split_hash']!=fingerprint(plan) or
        record['partition_hash']!=fingerprint(partitions) or record['execution_hash']!=fingerprint(execution_identity())):
        raise EvaluationError('REVIEWED_RESEARCH_PLAN_IDENTITY_MISMATCH')
    sealed={**json.loads(json.dumps(record)),'partitions':partitions,'approval_id':approval_id,'approval_record_hash':trusted}
    return ExecutionPermit(sealed,_sign(sealed))


class FitBudget:
    def __init__(self,guard,root,max_fits=500,max_seconds=600,task_id='THESIS_TASK_04'):
        if type(max_fits) is not int or max_fits<1 or not math.isfinite(max_seconds) or max_seconds<=0:raise EvaluationError('INVALID_FIT_BUDGET')
        self.guard=guard;self.root=guard.check(root);guard.mkdir(self.root);self.max_fits=max_fits;self.max_seconds=max_seconds
        self.run=RunIdentity('fit-budget','ledger',task_id,fingerprint({'max_fits':max_fits,'max_seconds':max_seconds,'task':task_id}))

    def snapshot(self):
        attempts=[json.loads(p.read_text()) for p in self.root.glob('attempt-*.json')]
        finished=[json.loads(p.read_text()) for p in self.root.glob('finish-*.json')]
        return {'attempted':len(attempts),'successful':sum(v['status']=='successful' for v in finished),
            'failed':sum(v['status']=='failed' for v in finished),'pending':len(attempts)-len(finished),
            'convergence_warning_fits':sum(v.get('convergence_warning',False) for v in finished),
            'elapsed_fit_seconds':sum(v['elapsed_seconds'] for v in finished),'research':sum(v['scope']=='research' for v in attempts),
            'synthetic':sum(v['scope']=='synthetic' for v in attempts)}

    def reserve(self,binding,permit):
        if permit.record['task_id']!=self.run.experiment_id:raise EvaluationError('BUDGET_TASK_AUTHORIZATION_MISMATCH')
        lock=ExecutionLock(self.guard,self.root/'budget.lock',self.run).acquire()
        try:
            current=self.snapshot()
            if current['attempted']>=min(self.max_fits,permit.record['max_fits']) or current['elapsed_fit_seconds']>=min(self.max_seconds,permit.record['max_fit_seconds']):
                raise EvaluationError('FIT_BUDGET_EXHAUSTED')
            token=uuid.uuid4().hex
            publish_json(self.guard,self.root/('attempt-'+token+'.json'),{'scope':permit.record['scope'],'binding':binding,'owner_token':token})
            return token
        finally:lock.release()

    def finish(self,token,record):publish_json(self.guard,self.root/('finish-'+token+'.json'),record)
