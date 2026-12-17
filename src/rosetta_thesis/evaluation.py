"""Scientific metric, paired-coverage and conditional cluster-bootstrap utilities."""
from dataclasses import dataclass
from collections import Counter
import math
import numpy as np
from scipy.stats import rankdata
from .fingerprints import ordered_identity
from .preprocessing import EvaluationError


@dataclass(frozen=True)
class Metric:
    status: str
    value: float | None
    reason: str=''

    def __post_init__(self):
        if self.status=='DEFINED':
            if self.value is None or isinstance(self.value,bool) or not np.isfinite(self.value):raise EvaluationError('INVALID_DEFINED_METRIC')
        elif self.status not in ('UNDEFINED','NOT_PROVIDED') or self.value is not None or not self.reason:
            raise EvaluationError('INVALID_UNDEFINED_METRIC')


def defined(value):
    if not np.isfinite(value):return Metric('UNDEFINED',None,'NUMERICAL_OVERFLOW')
    return Metric('DEFINED',float(value))


def group_weights(groups):
    if not groups or any(type(g) is not str or not g.strip() for g in groups):raise EvaluationError('INVALID_GROUPS')
    counts=Counter(groups)
    return np.asarray([1/counts[g] for g in groups],dtype=float)


def _arrays(y,pred,weights=None):
    a=np.asarray(y,dtype=np.float64);b=np.asarray(pred,dtype=np.float64)
    if a.ndim!=1 or b.ndim!=1:raise EvaluationError('NONFINITE_OR_MISALIGNED_METRIC_INPUTS')
    w=np.ones(len(a)) if weights is None else np.asarray(weights,dtype=np.float64)
    if (a.ndim!=1 or a.shape!=b.shape or w.shape!=a.shape or not len(a) or
        not np.isfinite(a).all() or not np.isfinite(b).all() or not np.isfinite(w).all() or (w<=0).any()):
        raise EvaluationError('NONFINITE_OR_MISALIGNED_METRIC_INPUTS')
    return a,b,w


def _scaled(a):
    """Exact power-of-two normalization; never silently discard nonzero values."""
    maximum=float(np.max(np.abs(a)))
    exponent=math.frexp(maximum)[1] if maximum else 0
    scaled=np.ldexp(a,-exponent)
    if ((a!=0)&(scaled==0)).any():raise EvaluationError('NUMERICAL_DYNAMIC_RANGE_UNDERFLOW')
    return scaled,exponent


def _probabilities(w):
    p=w/float(w.max())
    if (p==0).any():raise EvaluationError('NUMERICAL_WEIGHT_UNDERFLOW')
    return p/math.fsum(p)


def _center(a,w):
    scaled,exponent=_scaled(a)
    mean=math.fsum(_probabilities(w)*scaled)
    centered=scaled-mean
    if not np.isfinite(centered).all():raise EvaluationError('NONFINITE_CENTERING')
    return centered,exponent


def _difference(a,b):
    with np.errstate(over='ignore',invalid='ignore'):
        d=a-b
    if np.isfinite(d).all():return _scaled(d)
    maximum=max(float(np.max(np.abs(a))),float(np.max(np.abs(b))))
    exponent=math.frexp(maximum)[1]
    dscaled=np.ldexp(a,-exponent)-np.ldexp(b,-exponent)
    if ((np.isfinite(d)&(d!=0))&(dscaled==0)).any():raise EvaluationError('NUMERICAL_DYNAMIC_RANGE_UNDERFLOW')
    if not np.isfinite(dscaled).all():raise EvaluationError('NONFINITE_DIFFERENCE')
    return dscaled,exponent


def _pair(value,exponent=0):
    if not math.isfinite(value):raise EvaluationError('NONFINITE_NORM')
    if value==0:return (0.,0)
    m,e=math.frexp(value)
    return m,e+exponent


def _norm(scaled,exponent,w):
    v=np.sqrt(w)*scaled
    if ((scaled!=0)&(v==0)).any():raise EvaluationError('NUMERICAL_WEIGHTED_NORM_UNDERFLOW')
    return _pair(math.hypot(*v),exponent)


def _error_norm(a,b,w):return _norm(*_difference(a,b),w)


def _largest(*pairs):return max(pairs,key=lambda p:(p[1],p[0]) if p[0] else (-math.inf,0))


def _ratio(numerator,denominator,*,squared=False):
    if denominator[0]==0:raise EvaluationError('ZERO_NORM_DENOMINATOR')
    if numerator[0]==0:return 0.
    m=numerator[0]/denominator[0];e=numerator[1]-denominator[1]
    if squared:m,e=m*m,2*e
    try:value=math.ldexp(m,e)
    except OverflowError as exc:raise EvaluationError('NUMERICAL_RESULT_OVERFLOW') from exc
    if not math.isfinite(value):raise EvaluationError('NUMERICAL_RESULT_OVERFLOW')
    if value==0 and not squared:raise EvaluationError('NUMERICAL_RESULT_UNDERFLOW')
    return value


def _materialize(pair):
    try:value=math.ldexp(*pair)
    except OverflowError as exc:raise EvaluationError('NUMERICAL_RESULT_OVERFLOW') from exc
    if not math.isfinite(value):raise EvaluationError('NUMERICAL_RESULT_OVERFLOW')
    if value==0 and pair[0]!=0:raise EvaluationError('NUMERICAL_RESULT_UNDERFLOW')
    return value


def _attempt(calculation):
    try:return defined(calculation())
    except EvaluationError as exc:return Metric('UNDEFINED',None,exc.code)


def r2(y,pred,weights=None):
    a,b,w=_arrays(y,pred,weights)
    def calculate():
        sst=_norm(*_center(a,w),w);energy=_norm(*_scaled(a),w)
        # Equivalent to SST <= 1e-12 * max(1, sum(w*y**2)), without squaring huge norms.
        if _ratio(sst,_largest((.5,1),energy),squared=True)<=1e-12:raise EvaluationError('SST_TOO_SMALL')
        return 1-_ratio(_error_norm(a,b,w),sst,squared=True)
    return _attempt(calculate)


def _near_constant(a):
    maximum=float(np.max(np.abs(a)))
    if maximum<=1:return float(np.ptp(a))<=1e-12
    scaled,_=_scaled(a)
    return float(np.ptp(scaled))<=1e-12*float(np.max(np.abs(scaled)))


def _correlation(a,b,w):
    def calculate():
        if _near_constant(a) or _near_constant(b):raise EvaluationError('CONSTANT_OR_NEAR_CONSTANT_CORRELATION')
        u=np.sqrt(w)*_center(a,w)[0];v=np.sqrt(w)*_center(b,w)[0]
        nu=math.hypot(*u);nv=math.hypot(*v)
        if not math.isfinite(nu) or not math.isfinite(nv) or nu==0 or nv==0:
            raise EvaluationError('NUMERICAL_CORRELATION_NORM_FAILURE')
        u=u/nu;v=v/nv
        if np.array_equal(u,v):return 1.
        if np.array_equal(u,-v):return -1.
        result=math.fsum(u*v)
        if not math.isfinite(result) or abs(result)>1+8*np.finfo(float).eps:
            raise EvaluationError('NUMERICAL_CORRELATION_FAILURE')
        return min(1.,max(-1.,result))  # Roundoff only, never clip R²/skill.
    return _attempt(calculate)


def metrics(y,pred,weights=None,baseline=None):
    a,b,w=_arrays(y,pred,weights);result={'r2':r2(a,b,w)}
    weight_norm=_norm(np.ones_like(w),0,w)
    result['rmse']=_attempt(lambda:_ratio(_error_norm(a,b,w),weight_norm))
    def absolute_mean():
        d,e=_difference(a,b)
        return _materialize(_pair(math.fsum(_probabilities(w)*np.abs(d)),e))
    result['mae']=_attempt(absolute_mean)
    result['pearson']=_correlation(a,b,w)
    # Preserve the ORIGINAL-unit amplitude guard, before average-tie ranking.
    result['spearman']=(result['pearson'] if result['pearson'].reason=='CONSTANT_OR_NEAR_CONSTANT_CORRELATION'
                        else _correlation(rankdata(a),rankdata(b),w))
    def sd_ratio():
        va=_norm(*_center(a,w),w);energy=_norm(*_scaled(a),w)
        if _ratio(va,_largest(weight_norm,energy),squared=True)<=1e-12:raise EvaluationError('OBSERVED_SD_TOO_SMALL')
        return _ratio(_norm(*_center(b,w),w),va)
    result['prediction_sd_ratio']=_attempt(sd_ratio)
    if baseline is None: result['fit_mean_skill']=Metric('NOT_PROVIDED',None,'FITTING_MEAN_PREDICTIONS_REQUIRED')
    else:
        _,base,_=_arrays(a,baseline,w)
        def skill():
            denom=_error_norm(a,base,w)
            if denom[0]==0:raise EvaluationError('BASELINE_ERROR_ZERO')
            return 1-_ratio(_error_norm(a,b,w),denom,squared=True)
        result['fit_mean_skill']=_attempt(skill)
    return result


def fitting_mean_predictions(y_fitting,evaluation_rows,*,context):
    from .preprocessing import FitContext
    a=np.asarray(y_fitting,dtype=float)
    if (not isinstance(context,FitContext) or a.ndim!=1 or len(a)!=len(context.row_ids) or
        not len(a) or not np.isfinite(a).all() or type(evaluation_rows) is not int or evaluation_rows<1):
        raise EvaluationError('INVALID_FIT_MEAN_INPUT')
    scaled,exponent=_scaled(a)
    mean=_materialize(_pair(math.fsum(scaled)/len(a),exponent))
    if not np.isfinite(mean):raise EvaluationError('NONFINITE_FIT_MEAN')
    return np.full(evaluation_rows,mean,dtype=np.float64)


def _finite_difference(a,b):
    value=float(a)-float(b)
    return value if math.isfinite(value) else None


def _median(values):
    ordered=sorted(values);n=len(ordered)
    if not n:raise EvaluationError('EMPTY_MEDIAN')
    if any(not math.isfinite(v) for v in ordered):raise EvaluationError('NONFINITE_MEDIAN_INPUT')
    if n%2:return ordered[n//2]
    a,b=ordered[n//2-1:n//2+1]
    # Same-sign subtraction cannot overflow; opposite-sign addition cannot overflow.
    return a+(b-a)/2 if (a>=0)==(b>=0) else (a+b)/2


def _linear_quantile(values,q):
    ordered=sorted(values);position=(len(ordered)-1)*q;lo=math.floor(position);hi=math.ceil(position);f=position-lo
    value=math.fsum([(1-f)*ordered[lo],f*ordered[hi]])
    if not math.isfinite(value):raise EvaluationError('NONFINITE_INTERVAL')
    return value


def evaluate_oof(expected_ids,actual_ids,expected_target,actual_target,expected_units,actual_units,y,pred,fold_ids,*,expected_fold_ids,groups=None,baseline=None):
    ordered_identity(expected_ids);ordered_identity(actual_ids)
    if (list(expected_ids)!=list(actual_ids) or expected_target!=actual_target or expected_units!=actual_units or
        len(y)!=len(expected_ids) or len(fold_ids)!=len(expected_ids) or list(fold_ids)!=list(expected_fold_ids)):
        raise EvaluationError('INCOMPLETE_OR_MISALIGNED_OOF')
    if not expected_target or not expected_units or any(type(f) is not int or f<0 for f in fold_ids):
        raise EvaluationError('INVALID_METRIC_IDENTITIES')
    if groups is not None and len(groups)!=len(expected_ids):raise EvaluationError('GROUP_ALIGNMENT')
    w=None if groups is None else group_weights(groups)
    result=metrics(y,pred,w,baseline)
    a=np.asarray(y);b=np.asarray(pred);folds=np.asarray(fold_ids)
    per_fold={str(f):r2(a[folds==f],b[folds==f],None if groups is None else
              group_weights([g for i,g in enumerate(groups) if folds[i]==f])) for f in sorted(set(fold_ids))}
    result['per_fold_r2']=per_fold
    result['median_fold_r2']=defined(_median([v.value for v in per_fold.values()])) if all(v.status=='DEFINED' for v in per_fold.values()) else Metric('UNDEFINED',None,'REQUIRED_FOLD_UNDEFINED')
    return result


CONTRASTS={'Ridge-Lasso','ElasticNet-Lasso','Level1-Level2','external-destination_Level2','P1-P0','P2-P0'}


def paired_summary(planned_targets,left,right,contrast,*,left_rows,right_rows,left_units,right_units):
    ordered_identity(planned_targets);ordered_identity(left_rows);ordered_identity(right_rows)
    if contrast not in CONTRASTS or list(left_rows)!=list(right_rows) or left_units!=right_units or not left_units:
        raise EvaluationError('PAIRED_IDENTITY_OR_UNIT_MISMATCH')
    if set(left)-set(planned_targets) or set(right)-set(planned_targets):raise EvaluationError('UNEXPECTED_TARGET')
    paired=[t for t in planned_targets if t in left and t in right and left[t].status==right[t].status=='DEFINED']
    diffs={t:_finite_difference(left[t].value,right[t].value) for t in paired}
    numerical_failures=[t for t in paired if diffs[t] is None]
    evaluable=len(paired)-len(numerical_failures)
    coverage=evaluable/len(planned_targets)
    valid_summary=coverage>=.95 and not numerical_failures
    status='VALID' if valid_summary else 'INVALID_PENDING_REVIEW'
    return {'status':status,'planned_targets':len(planned_targets),'expected_rows':len(left_rows),
        'left_attempted':len(left),'right_attempted':len(right),'left_evaluable':sum(v.status=='DEFINED' for v in left.values()),
        'right_evaluable':sum(v.status=='DEFINED' for v in right.values()),'paired_evaluable':evaluable,
        'left_non_evaluable_or_missing':len(planned_targets)-sum(v.status=='DEFINED' for v in left.values()),
        'right_non_evaluable_or_missing':len(planned_targets)-sum(v.status=='DEFINED' for v in right.values()),
        'paired_targets':paired,'per_target_differences':diffs,'paired_coverage':coverage,
        'complete_case_median':_median(list(diffs.values())) if diffs and not numerical_failures else None,
        'numerical_failure_targets':numerical_failures,'summary_reason':'NUMERICAL_CONTRAST_OVERFLOW' if numerical_failures else '',
        'superiority_summary_valid':valid_summary,'expected_target_ids':list(planned_targets)}


def cluster_draws(groups,draws=2000,seed=20261221):
    group_weights(groups)
    if type(draws) is not int or draws<1 or seed!=20261221:raise EvaluationError('INVALID_BOOTSTRAP_CONFIGURATION')
    unique=sorted(set(groups));rng=np.random.default_rng(seed)
    positions={g:np.flatnonzero(np.asarray(groups)==g) for g in unique}
    return [np.concatenate([positions[unique[i]] for i in draw]) for draw in rng.integers(0,len(unique),size=(draws,len(unique)))]


def conditional_bootstrap(y,left,right,groups,fixed_targets,*,draws=2000,seed=20261221,shared_draws=None):
    ordered_identity(fixed_targets)
    if type(draws) is not int or draws<1 or seed!=20261221:raise EvaluationError('INVALID_BOOTSTRAP_CONFIGURATION')
    if set(y)!=set(left) or set(y)!=set(right) or set(y)!=set(fixed_targets):raise EvaluationError('BOOTSTRAP_FIXED_TARGET_POPULATION')
    for t in fixed_targets:
        a,_,_=_arrays(y[t],left[t]);_arrays(a,right[t])
        if len(a)!=len(groups):raise EvaluationError('BOOTSTRAP_ROW_ALIGNMENT')
    indices=cluster_draws(groups,draws,seed) if shared_draws is None else shared_draws
    if len(indices)!=draws:raise EvaluationError('BOOTSTRAP_DRAW_COUNT')
    # Supplied draws must carry whole clusters with equal multiplicity per row.
    for ix in indices:
        if any(type(i) not in (int,np.int64,np.int32) or i<0 or i>=len(groups) for i in ix):raise EvaluationError('INVALID_BOOTSTRAP_INDEX')
        counts=Counter(int(i) for i in ix);multiplicities=[]
        for group in sorted(set(groups)):
            rowcounts={counts[i] for i,g in enumerate(groups) if g==group}
            if len(rowcounts)!=1:raise EvaluationError('PARTIAL_BOOTSTRAP_CLUSTER')
            multiplicities.append(next(iter(rowcounts)))
        if sum(multiplicities)!=len(set(groups)):raise EvaluationError('INVALID_CLUSTER_MULTIPLICITY')
    values=[]
    for ix in indices:
        diffs=[]
        for t in fixed_targets:
            a=r2(np.asarray(y[t])[ix],np.asarray(left[t])[ix]);b=r2(np.asarray(y[t])[ix],np.asarray(right[t])[ix])
            if a.status!='DEFINED' or b.status!='DEFINED':break
            diff=_finite_difference(a.value,b.value)
            if diff is None:break
            diffs.append(diff)
        values.append(_median(diffs) if len(diffs)==len(fixed_targets) else None)
    valid=[v for v in values if v is not None];enough=len(valid)/draws>=.95
    return {'status':'ESTIMABLE' if enough else 'NOT_ESTIMABLE','planned_draws':draws,'valid_draws':len(valid),
        'undefined_draws':draws-len(valid),'values':values,'fixed_targets':list(fixed_targets),
        'interval':[_linear_quantile(valid,q) for q in (.025,.975)] if enough else None,
        'inference':'conditional on saved fitted predictions and observed cohorts; no training/selection uncertainty'}


def evaluation_coverage(planned_targets,planned_rows,records):
    """Execution completion is distinct from metric estimability; no denominator shrink."""
    ordered_identity(planned_targets);ordered_identity(planned_rows)
    if set(records)-set(planned_targets):raise EvaluationError('UNEXPECTED_TARGET')
    result={'planned_targets':len(planned_targets),'planned_rows_per_target':len(planned_rows),
        'planned_prediction_cells':len(planned_targets)*len(planned_rows),'attempted':0,'completed':0,'failed':0,
        'interrupted':0,'blocked':0,'not_attempted':0,'evaluable':0,'completed_prediction_cells':0}
    for target in planned_targets:
        if target not in records:result['not_attempted']+=1;continue
        record=records[target];status=record['status'];ids=record['row_ids']
        if status not in ('attempted','completed','failed','interrupted','blocked'):raise EvaluationError('INVALID_EXECUTION_STATUS')
        if ids:ordered_identity(ids)
        if set(ids)-set(planned_rows):raise EvaluationError('UNEXPECTED_EVALUATION_ROWS')
        result['attempted']+=1
        if status!='attempted':result[status]+=1
        if status=='completed':
            if list(ids)!=list(planned_rows):raise EvaluationError('INCOMPLETE_COMPLETION')
            result['completed_prediction_cells']+=len(ids)
        if record['metric'].status=='DEFINED':
            if status!='completed':raise EvaluationError('METRIC_WITHOUT_COMPLETION')
            result['evaluable']+=1
    return result
