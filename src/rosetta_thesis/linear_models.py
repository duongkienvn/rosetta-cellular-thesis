"""Approved scalar objectives, immutable candidates and guarded sklearn fitting."""
from dataclasses import dataclass,asdict
import math,time,warnings
import numpy as np
from sklearn.linear_model import Lasso,Ridge,ElasticNet
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits
from .fingerprints import fingerprint,canonical_bytes
from .config import ACCEPTED_PROTOCOL_HASH
from .execution import ExecutionPermit,FitSlice,FitBudget,execution_identity
from .preprocessing import EvaluationError,fit_transform,transform,inverse_target
from .evaluation import r2

GRIDS={'Lasso':(.0001,.001,.01,.1,1.),'Ridge':(.0001,.01,1.,100.,10000.),'ElasticNet':(.0001,.001,.01,.1,1.)}
OBJECTIVES={'Lasso':'SSE/(2*n)+lambda*L1','Ridge':'SSE/(2*n)+(lambda/2)*L2_squared',
            'ElasticNet':'SSE/(2*n)+lambda*r*L1+lambda*(1-r)*L2_squared/2'}


@dataclass(frozen=True)
class Candidate:
    model: str
    lam: float
    l1_ratio: float | None=None

    def __post_init__(self):self.validate()

    def validate(self):
        if self.model not in GRIDS or type(self.lam) not in (float,int) or not math.isfinite(self.lam) or self.lam not in GRIDS[self.model]:raise EvaluationError('UNAPPROVED_MODEL_OR_GRID')
        if (self.model=='ElasticNet' and (type(self.l1_ratio) not in (float,int) or self.l1_ratio not in (.2,.8))) or (self.model!='ElasticNet' and self.l1_ratio is not None):
            raise EvaluationError('INVALID_L1_RATIO')

    def params(self,n_fitting):
        self.validate()
        if type(n_fitting) is not int or n_fitting<2:raise EvaluationError('INVALID_FITTING_SIZE')
        shared={'alpha':float(self.lam*n_fitting if self.model=='Ridge' else self.lam),'fit_intercept':True,'positive':False,'tol':1e-5,'copy_X':True,'random_state':20261219}
        if self.model=='Ridge':return {**shared,'solver':'svd','max_iter':None}
        shared.update({'selection':'cyclic','max_iter':20000,'precompute':False,'warm_start':False})
        if self.model=='ElasticNet':shared['l1_ratio']=float(self.l1_ratio)
        return shared

    @property
    def declaration(self):return {**asdict(self),'grid_version':'core-v0.1.0','objective':OBJECTIVES[self.model],
        'protocol_hash':ACCEPTED_PROTOCOL_HASH,'solver_settings':{k:v for k,v in self.params(2).items() if k!='alpha'}}

    @property
    def identity(self):return fingerprint(self.declaration)


def candidates(model):
    if model not in GRIDS:raise EvaluationError('UNKNOWN_MODEL')
    return tuple(Candidate(model,float(lam),ratio) for lam in GRIDS[model] for ratio in ((.2,.8) if model=='ElasticNet' else (None,)))


def construct(candidate,n):return {'Lasso':Lasso,'Ridge':Ridge,'ElasticNet':ElasticNet}[candidate.model](**candidate.params(n))


def fit_scalar(slice_,candidate,arm,split_hash,permit,budget,stage):
    if not isinstance(slice_,FitSlice) or not isinstance(permit,ExecutionPermit):raise EvaluationError('EXPLICIT_EXECUTION_AUTHORIZATION_REQUIRED')
    if not isinstance(budget,FitBudget):raise EvaluationError('EXPLICIT_FIT_BUDGET_REQUIRED')
    candidate.validate();permit.verify(slice_,candidate.identity,split_hash,arm,stage,budget)
    role=('inner_train' if ':inner:' in stage else 'outer_train' if ':outer:' in stage else 'source_full' if stage=='L3:source_final' else None)
    if role!=slice_.context.role or stage.split(':')[0] not in ('L1','L2','L3'):raise EvaluationError('FITTING_STAGE_ROLE_MISMATCH')
    # Preprocessing sees only the physically isolated, signed fitting slice.
    tx,ty,pre=fit_transform(slice_.x,slice_.y,slice_.context,arm)
    if ty.ndim!=1 or not np.isfinite(tx).all() or not np.isfinite(ty).all():raise EvaluationError('SCALAR_FINITE_FIT_REQUIRED')
    model=construct(candidate,len(tx));params=model.get_params(deep=False)
    execution=execution_identity()
    binding={'dataset_hash':slice_.context.dataset_hash,'target_id':slice_.context.target_id,'fit_hash':slice_.context.identity,
        'fitting_rows':list(slice_.context.row_ids),'features':list(slice_.context.feature_ids),'arm':arm,'stage':stage,
        'candidate_id':candidate.identity,'candidate':candidate.declaration,'split_hash':split_hash,
        'n_fitting':len(tx),'resolved_params':params,'execution':execution,'preprocessing_hash':fingerprint(pre),
        'evaluation_level':stage.split(':')[0],'seed':20261219,'code_hash':fingerprint(execution['code']),
        'environment_hash':fingerprint({'versions':execution['environment'],'BLAS_threads':1}),
        'config_hash':fingerprint({'candidate':candidate.declaration,'arm':arm,'protocol':slice_.context.protocol_hash}),
        'authorization_hash':fingerprint(permit.record)}
    binding['partition_authorization']=permit.record['partitions'][stage]
    token=budget.reserve(binding,permit);started=time.perf_counter();caught=[]
    try:
        with warnings.catch_warnings(record=True) as caught,threadpool_limits(limits=1):
            warnings.simplefilter('always');model.fit(tx,ty)
        coef=np.asarray(model.coef_);intercept=float(model.intercept_)
        if coef.shape!=(tx.shape[1],) or not np.isfinite(coef).all() or not math.isfinite(intercept):raise EvaluationError('NONFINITE_OR_INVALID_ESTIMATOR_STATE')
        diagnostics={'n_iter':None if not hasattr(model,'n_iter_') or model.n_iter_ is None else int(model.n_iter_),
            'dual_gap':None if not hasattr(model,'dual_gap_') else float(model.dual_gap_),
            'iteration_cap_hit':bool(hasattr(model,'n_iter_') and model.n_iter_ is not None and model.n_iter_>=20000),
            'warnings':[{'category':w.category.__name__,'message':str(w.message)} for w in caught]}
        if diagnostics['dual_gap'] is not None and not math.isfinite(diagnostics['dual_gap']):raise EvaluationError('NONFINITE_CONVERGENCE_DIAGNOSTIC')
        record={'status':'successful','elapsed_seconds':time.perf_counter()-started,
            'attempt_id':token,'convergence_warning':any(issubclass(w.category,ConvergenceWarning) for w in caught),'diagnostics':diagnostics,'binding':binding}
        budget.finish(token,record)
        return {'estimator':model,'preprocessing':pre,'context':slice_.context,'candidate':candidate,'binding':binding,'fit_receipt':record}
    except Exception as exc:
        record={'status':'failed','elapsed_seconds':time.perf_counter()-started,'attempt_id':token,
            'convergence_warning':any(issubclass(w.category,ConvergenceWarning) for w in caught),
            'reason':getattr(exc,'code',type(exc).__name__),'binding':binding}
        budget.finish(token,record)
        failure=EvaluationError(record['reason']);failure.fit_receipt=record
        raise failure from exc


def predict_fit(fitted,x,features):
    z,_=transform(x,features,fitted['preprocessing'],fitted['context'])
    with np.errstate(over='raise',invalid='raise'):
        values=np.asarray(fitted['estimator'].predict(z),dtype=np.float64)
    if values.shape!=(len(z),) or not np.isfinite(values).all():raise EvaluationError('NONFINITE_PREDICTIONS')
    return inverse_target(values,fitted['preprocessing'],fitted['context'])


def select_candidate(grid,records,expected_fit_hashes):
    valid=[];receipts=[]
    if not grid or len({c.identity for c in grid})!=len(grid):raise EvaluationError('DUPLICATE_OR_EMPTY_GRID')
    for candidate in grid:
        candidate.validate();rows=records.get(candidate.identity,[])
        complete=(len(rows)==len(expected_fit_hashes) and {r.get('fold') for r in rows}==set(range(len(expected_fit_hashes))))
        if complete:
            ordered=sorted(rows,key=lambda r:r['fold'])
            complete=all(r.get('candidate_id')==candidate.identity and r.get('fit_hash')==expected_fit_hashes[i] and
                r.get('status')=='DEFINED' and type(r.get('score')) in (int,float) and math.isfinite(r['score']) for i,r in enumerate(ordered))
        mean=math.fsum(r['score']/len(rows) for r in rows) if complete else None
        if mean is not None and math.isfinite(mean):valid.append((candidate,mean))
        else:mean=None
        receipts.append({'candidate_id':candidate.identity,'valid':mean is not None,'mean_inner_r2':mean,'inner':rows})
    if not valid:return {'status':'failed','reason':'NO_VALID_CANDIDATE','selected':None,'candidates':receipts}
    maximum=max(v for c,v in valid)
    tied=[c for c,v in valid if maximum-v<=1e-10]
    winner=sorted(tied,key=lambda c:(-c.lam,-(c.l1_ratio or 0),canonical_bytes(c.declaration)))[0]
    return {'status':'completed','selected':winner,'max_mean_inner_r2':maximum,'candidates':receipts}


def diagnostic_summary(selections,fit_records,model):
    choices=[s['selected'] for s in selections if s['status']=='completed']
    edges=sum(c.lam in (min(GRIDS[model]),max(GRIDS[model])) for c in choices)
    warning=sum(r.get('convergence_warning',False) for r in fit_records)
    return {'searches':len(choices),'boundary_hits':edges,'boundary_fraction':edges/len(choices) if choices else None,
        'fits':len(fit_records),'convergence_warning_fraction':warning/len(fit_records) if fit_records else None,
        'review_requested':bool((choices and edges/len(choices)>=.2) or (fit_records and warning/len(fit_records)>.05)),
        'automatic_amendment':False}
