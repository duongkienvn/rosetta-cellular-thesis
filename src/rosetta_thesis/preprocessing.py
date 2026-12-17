"""Fold-local P0/P1/P2 transforms. Task03 execution is synthetic only."""
from dataclasses import dataclass,asdict
import json
import numpy as np
from .contracts import digest
from .fingerprints import fingerprint,canonical_bytes,ordered_identity


class EvaluationError(ValueError):
    def __init__(self,code):
        self.code=code
        super().__init__(code)


@dataclass(frozen=True)
class FitContext:
    dataset_hash: str
    row_ids: tuple[str,...]
    feature_ids: tuple[str,...]
    target_id: str
    role: str
    protocol_hash: str

    def __post_init__(self):
        if type(self.row_ids) is not tuple or type(self.feature_ids) is not tuple:raise EvaluationError('ORDERED_CONTEXT_REQUIRED')
        digest(self.dataset_hash);digest(self.protocol_hash)
        ordered_identity(self.row_ids);ordered_identity(self.feature_ids)
        if self.role not in ('inner_train','outer_train','source_full') or not self.target_id.strip():
            raise EvaluationError('INVALID_FITTING_ROLE_OR_TARGET')

    @property
    def identity(self):return fingerprint(asdict(self))


def estimable_target(y):
    y=np.asarray(y,dtype=np.float64)
    if y.ndim!=1 or len(y)<2 or not np.isfinite(y).all(): raise EvaluationError('NONFINITE_OR_INVALID_TARGET')
    with np.errstate(over='raise',invalid='raise'):
        try:
            if np.ptp(y)<=1e-12*max(1,float(np.max(np.abs(y)))): raise EvaluationError('CONSTANT_TRAIN_TARGET')
        except FloatingPointError as e: raise EvaluationError('TARGET_STATISTIC_OVERFLOW') from e
    return y


def _finite(*arrays):
    if not all(np.isfinite(a).all() for a in arrays): raise EvaluationError('NONFINITE_STATISTICS_OR_TRANSFORM')


def fit_transform(x,y,context,arm='P0'):
    if not isinstance(context,FitContext) or arm not in ('P0','P1','P2'): raise EvaluationError('INVALID_CONTEXT_OR_ARM')
    x=np.asarray(x,dtype=np.float64);y=estimable_target(y)
    if x.shape!=(len(context.row_ids),len(context.feature_ids)) or len(y)!=len(x): raise EvaluationError('FITTING_SHAPE_MISMATCH')
    try:
        with np.errstate(over='raise',invalid='raise',divide='raise'):
            counts={'fit_infinite':int(np.isinf(x).sum()),'fit_missing':int(np.isnan(x).sum())}
            x=x.copy();x[~np.isfinite(x)]=np.nan
            valid=np.isfinite(x)
            # Integer missing counts avoid floating-point boundary drift at 5%.
            missing=((~valid).sum(0)<=.05*len(x))&(valid.sum(0)>=2)
            if not missing.any(): raise EvaluationError('EMPTY_MISSINGNESS_MASK')
            medians=np.zeros(x.shape[1]);medians[missing]=np.nanmedian(x[:,missing],axis=0)
            z=np.where(np.isfinite(x[:,missing]),x[:,missing],medians[missing])
            lo=np.zeros(x.shape[1]);hi=np.zeros(x.shape[1]);counts['fit_clipped']=0
            if arm=='P1':
                bounds=np.quantile(z,[.001,.999],axis=0,method='linear');lo[missing],hi[missing]=bounds
                counts['fit_clipped']=int(((z<bounds[0])|(z>bounds[1])).sum());z=np.clip(z,*bounds)
            sd=np.std(z,axis=0,ddof=1);_finite(sd)
            variance=np.zeros(x.shape[1],dtype=bool);variance[missing]=sd>1e-8
            if not variance.any(): raise EvaluationError('EMPTY_VARIANCE_MASK')
            z=z[:,sd>1e-8]
            if arm=='P2':
                center=np.median(z,axis=0);q=np.quantile(z,[.25,.75],axis=0,method='linear')
                scale=q[1]-q[0];zero=scale==0;counts['zero_IQR']=int(zero.sum());scale[zero]=1
            else:
                center=z.mean(0);scale=z.std(0,ddof=0);counts['zero_IQR']=0
            yc=float(y.mean());ys=float(y.std(ddof=0));_finite(center,scale,np.array([yc,ys]),medians,lo,hi)
            if (scale<=0).any() or ys<=0: raise EvaluationError('INVALID_SCALE')
            state={'schema':1,'arm':arm,'context':asdict(context),'fit_hash':context.identity,
                'feature_hash':ordered_identity(context.feature_ids),'missing_mask':missing.tolist(),'variance_mask':variance.tolist(),
                'eligible_features':[v for v,keep in zip(context.feature_ids,variance) if keep],
                'medians':medians.tolist(),'lower':lo.tolist(),'upper':hi.tolist(),
                'x_center':center.tolist(),'x_scale':scale.tolist(),'y_center':yc,'y_scale':ys,'counts':counts,
                'warnings':(['CP_INFINITY_TO_MISSING'] if counts['fit_infinite'] else [])+
                           (['ZERO_IQR_SCALE_ONE'] if counts['zero_IQR'] else [])}
            validate_state(state,context)
            tx=(z-center)/scale;ty=(y-yc)/ys;_finite(tx,ty)
    except FloatingPointError as e: raise EvaluationError('NUMERICAL_FITTING_FAILURE') from e
    return tx,ty,state


def validate_state(state,expected_context):
    expected_keys={'schema','arm','context','fit_hash','feature_hash','missing_mask','variance_mask','eligible_features',
                   'medians','lower','upper','x_center','x_scale','y_center','y_scale','counts','warnings'}
    if set(state)!=expected_keys or type(state['schema']) is not int or state['schema']!=1 or state['arm'] not in ('P0','P1','P2'):
        raise EvaluationError('INCOMPATIBLE_TRANSFORM_SCHEMA')
    if fingerprint(state['context'])!=expected_context.identity or state['fit_hash']!=expected_context.identity:
        raise EvaluationError('FITTING_IDENTITY_MISMATCH')
    features=expected_context.feature_ids;p=len(features)
    if state['feature_hash']!=ordered_identity(features):raise EvaluationError('FEATURE_IDENTITY_MISMATCH')
    for name in ('missing_mask','variance_mask'):
        if len(state[name])!=p or any(type(b) is not bool for b in state[name]): raise EvaluationError('INVALID_MASK')
    mask=np.asarray(state['variance_mask']);missing=np.asarray(state['missing_mask'])
    if not mask.any() or (mask&~missing).any() or state['eligible_features']!=[f for f,b in zip(features,mask) if b]:
        raise EvaluationError('INVALID_ELIGIBLE_FEATURES')
    for name,n in [('medians',p),('lower',p),('upper',p),('x_center',int(mask.sum())),('x_scale',int(mask.sum()))]:
        if not isinstance(state[name],list) or any(type(v) not in (int,float) for v in state[name]):
            raise EvaluationError('INVALID_NUMERIC_STATE_TYPE')
        a=np.asarray(state[name],dtype=float)
        if a.shape!=(n,):raise EvaluationError('INVALID_STATE_SHAPE')
        _finite(a)
    if any(type(state[k]) not in (int,float) for k in ('y_center','y_scale')):raise EvaluationError('INVALID_TARGET_STATE_TYPE')
    _finite(np.asarray([state['y_center'],state['y_scale']],dtype=float))
    if any(s<=0 for s in state['x_scale']) or state['y_scale']<=0:raise EvaluationError('INVALID_STATE_SCALE')
    if state['arm']=='P1' and (np.asarray(state['lower'])[missing]>np.asarray(state['upper'])[missing]).any():
        raise EvaluationError('INVALID_CLIPPING_BOUNDS')
    if (set(state['counts'])!={'fit_infinite','fit_missing','fit_clipped','zero_IQR'} or
        any(type(v) is not int or v<0 for v in state['counts'].values()) or
        not isinstance(state['warnings'],list) or any(type(v) is not str for v in state['warnings'])):
        raise EvaluationError('INVALID_STATE_DIAGNOSTICS')
    return True


def transform(x,feature_ids,state,expected_context):
    validate_state(state,expected_context)
    if tuple(feature_ids)!=expected_context.feature_ids: raise EvaluationError('FEATURE_ORDER_MISMATCH')
    a=np.asarray(x,dtype=np.float64)
    if a.ndim!=2 or a.shape[1]!=len(feature_ids): raise EvaluationError('TRANSFORM_SHAPE_MISMATCH')
    mask=np.asarray(state['variance_mask']);counts={'heldout_infinite':int(np.isinf(a).sum()),'heldout_missing':int(np.isnan(a).sum()),'clipped':0}
    try:
        with np.errstate(over='raise',invalid='raise',divide='raise'):
            z=a[:,mask].copy();med=np.asarray(state['medians'])[mask]
            z=np.where(np.isfinite(z),z,med)
            if state['arm']=='P1':
                lo=np.asarray(state['lower'])[mask];hi=np.asarray(state['upper'])[mask]
                counts['clipped']=int(((z<lo)|(z>hi)).sum());z=np.clip(z,lo,hi)
            z=(z-np.asarray(state['x_center']))/np.asarray(state['x_scale']);_finite(z)
    except FloatingPointError as e:raise EvaluationError('TRANSFORM_OVERFLOW') from e
    return z,counts


def inverse_target(y,state,expected_context):
    validate_state(state,expected_context)
    try:
        with np.errstate(over='raise',invalid='raise'):
            result=np.asarray(y,dtype=np.float64)*state['y_scale']+state['y_center'];_finite(result)
    except FloatingPointError as e:raise EvaluationError('INVERSE_TARGET_OVERFLOW') from e
    return result


def fitted_mean_baseline(state,expected_context,evaluation_rows):
    validate_state(state,expected_context)
    if type(evaluation_rows) is not int or evaluation_rows<1:raise EvaluationError('INVALID_BASELINE_ROWS')
    return np.full(evaluation_rows,state['y_center'],dtype=np.float64)


def serialize_state(state,context):
    validate_state(state,context)
    return canonical_bytes({'schema':1,'state':state,'sha256':fingerprint(state)})


def deserialize_state(encoded,expected_context,expected_state_hash):
    digest(expected_state_hash)
    envelope=json.loads(encoded)
    if (set(envelope)!={'schema','state','sha256'} or envelope['schema']!=1 or
        envelope['sha256']!=expected_state_hash or fingerprint(envelope['state'])!=envelope['sha256']):
        raise EvaluationError('TRANSFORM_STATE_INTEGRITY')
    validate_state(envelope['state'],expected_context)
    return envelope['state']


def authorize_external_transform(source_context,state_digest,approved_state_digest,destination_dataset_hash,*,model_state_hash,approved_model_hash):
    """Phase gate only; authorization is not evidence of biological calibration."""
    if (source_context.role!='source_full' or state_digest!=approved_state_digest or model_state_hash!=approved_model_hash):
        raise EvaluationError('UNSEALED_SOURCE_STATE')
    digest(model_state_hash);digest(approved_model_hash)
    digest(state_digest);digest(destination_dataset_hash)
    if destination_dataset_hash==source_context.dataset_hash: raise EvaluationError('DESTINATION_SOURCE_CONFUSION')
    return {'S0':'COMPUTATIONAL_ONLY','S1':'SUPPLIED_REPRESENTATION','S2':'NOT_VERIFIED',
            'CP_time':'NOT_VERIFIED','GE_time':'LUAD96h_LINCS24h','destination_fit_allowed':False}
