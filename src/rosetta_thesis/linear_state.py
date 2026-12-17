"""Portable scalar numeric states; inference requires no sklearn estimator object."""
from io import BytesIO
from dataclasses import asdict
import hashlib,json
import numpy as np
from .preprocessing import FitContext,validate_state,transform,inverse_target,EvaluationError
from .fingerprints import fingerprint,canonical_bytes,ordered_identity


def numeric_bytes(coefficients,intercept):
    out=BytesIO();np.savez(out,coef_z=np.asarray(coefficients,dtype=np.float64),intercept_z=np.asarray([intercept],dtype=np.float64))
    return out.getvalue()


def state_from_fit(fitted,heldout_ids,units):
    pre=fitted['preprocessing'];context=fitted['context'];model=fitted['estimator']
    coef=np.asarray(model.coef_,dtype=np.float64);intercept=float(model.intercept_)
    mask=pre['variance_mask'];flags=[];j=0
    for eligible in mask:
        if not eligible:flags.append('FILTERED')
        else:
            flags.append('ELIGIBLE_NONZERO' if abs(coef[j])>1e-8 else 'ELIGIBLE_ZERO');j+=1
    data=numeric_bytes(coef,intercept)
    meta={'schema':1,'kind':'scalar_estimator','optimizer_resume':False,'target_id':context.target_id,'target_units':units,
        'candidate':fitted['candidate'].declaration,'candidate_id':fitted['candidate'].identity,
        'resolved_parameters':fitted['binding']['resolved_params'],'fit_context':asdict(context),'preprocessing':pre,
        'preprocessing_hash':fingerprint(pre),'fit_binding':fitted['binding'],
        'heldout_ids':[] if context.role=='source_full' else list(heldout_ids),
        'heldout_hash':None if context.role=='source_full' else ordered_identity(list(heldout_ids)),
        'reconstruction_row_ids':list(heldout_ids),'reconstruction_rows_hash':ordered_identity(list(heldout_ids)),
        'reconstruction_role':'source_self_check' if context.role=='source_full' else 'outer_test',
        'original_features':list(context.feature_ids),'feature_status':flags,
        'fit_diagnostics':fitted['fit_receipt']['diagnostics'],'numeric_sha256':hashlib.sha256(data).hexdigest()}
    validate_model(meta,data,context,context.target_id)
    return meta,data


def validate_model(meta,data,expected_context,expected_target):
    if meta.get('schema')!=1 or meta.get('kind')!='scalar_estimator' or meta.get('optimizer_resume') is not False:
        raise EvaluationError('MODEL_STATE_SCHEMA')
    if meta['target_id']!=expected_target or fingerprint(meta['fit_context'])!=expected_context.identity:
        raise EvaluationError('MODEL_TARGET_OR_PARTITION_MISMATCH')
    if meta['original_features']!=list(expected_context.feature_ids) or not meta['target_units']:
        raise EvaluationError('MODEL_FEATURE_OR_UNIT_MISMATCH')
    validate_state(meta['preprocessing'],expected_context)
    candidate=meta['candidate'];binding=meta['fit_binding']
    if (fingerprint(candidate)!=meta['candidate_id'] or binding['candidate_id']!=meta['candidate_id'] or
        candidate['model'] not in ('Lasso','Ridge','ElasticNet') or candidate['protocol_hash']!=expected_context.protocol_hash or
        binding['n_fitting']!=len(expected_context.row_ids) or binding['resolved_params']!=meta['resolved_parameters'] or
        meta['resolved_parameters']['alpha']!=candidate['lam']*(binding['n_fitting'] if candidate['model']=='Ridge' else 1)):
        raise EvaluationError('MODEL_CANDIDATE_OR_ALPHA_BINDING')
    if (meta['preprocessing_hash']!=fingerprint(meta['preprocessing']) or meta['fit_binding']['fit_hash']!=expected_context.identity or
        meta['fit_binding']['preprocessing_hash']!=meta['preprocessing_hash'] or
        meta['fit_binding']['arm']!=meta['preprocessing']['arm']):
        raise EvaluationError('MODEL_TRANSFORM_BINDING_MISMATCH')
    if expected_context.role!='source_full' and set(meta['heldout_ids'])&set(expected_context.row_ids):
        raise EvaluationError('MODEL_HELDOUT_FITTING_OVERLAP')
    if hashlib.sha256(data).hexdigest()!=meta['numeric_sha256']:raise EvaluationError('MODEL_NUMERIC_CHECKSUM')
    with np.load(BytesIO(data),allow_pickle=False) as arrays:
        if set(arrays.files)!={'coef_z','intercept_z'}:raise EvaluationError('MODEL_ARRAY_NAMES')
        beta=arrays['coef_z'].copy();b=arrays['intercept_z'].copy()
    p=sum(meta['preprocessing']['variance_mask'])
    if beta.dtype!=np.dtype('float64') or b.dtype!=np.dtype('float64') or beta.shape!=(p,) or b.shape!=(1,) or not np.isfinite(beta).all() or not np.isfinite(b).all():
        raise EvaluationError('INVALID_MODEL_NUMERIC_ARRAYS')
    expected=[];j=0
    for mask in meta['preprocessing']['variance_mask']:
        if mask:expected.append('ELIGIBLE_NONZERO' if abs(beta[j])>1e-8 else 'ELIGIBLE_ZERO');j+=1
        else:expected.append('FILTERED')
    if (meta['feature_status']!=expected or
        (meta['heldout_ids'] and ordered_identity(meta['heldout_ids'])!=meta['heldout_hash']) or
        (not meta['heldout_ids'] and (expected_context.role!='source_full' or meta['heldout_hash'] is not None)) or
        ordered_identity(meta['reconstruction_row_ids'])!=meta['reconstruction_rows_hash']):
        raise EvaluationError('MODEL_STATUS_OR_HELDOUT_BINDING')
    return beta,float(b[0])


def reconstruct(meta,data,x,features,expected_context,expected_target):
    beta,b=validate_model(meta,data,expected_context,expected_target)
    z,_=transform(x,features,meta['preprocessing'],expected_context)
    try:
        with np.errstate(over='raise',invalid='raise'):p=z@beta+b
    except FloatingPointError as exc:raise EvaluationError('MODEL_PREDICTION_OVERFLOW') from exc
    if not np.isfinite(p).all():raise EvaluationError('MODEL_PREDICTION_NONFINITE')
    return inverse_target(p,meta['preprocessing'],expected_context)


def coefficient_units(meta,data,context):
    beta,b=validate_model(meta,data,context,context.target_id);pre=meta['preprocessing']
    with np.errstate(over='raise',invalid='raise'):
        converted=pre['y_scale']*beta/np.asarray(pre['x_scale'])
        intercept=float(pre['y_center']+pre['y_scale']*b-np.dot(converted,pre['x_center']))
    if not np.isfinite(converted).all() or not np.isfinite(intercept):raise EvaluationError('COEFFICIENT_CONVERSION_NONFINITE')
    by_feature={};j=0
    for feature,status in zip(meta['original_features'],meta['feature_status']):
        by_feature[feature]={'status':status,'beta_original':None if status=='FILTERED' else float(converted[j])}
        if status!='FILTERED':j+=1
    return {'features':by_feature,'intercept_original':intercept,
        'interpretation':'imputed/clipped input units; slopes inside clipping bounds only' if pre['arm']=='P1' else 'imputed supplied input units',
        'support_threshold':1e-8,'statistical_significance':False}


def publish_state(store,prefix,fitted,x,ids,units,reference_predictions):
    meta,data=state_from_fit(fitted,ids,units)
    predicted=reconstruct(meta,data,x,fitted['context'].feature_ids,fitted['context'],fitted['context'].target_id)
    expected=np.asarray(reference_predictions,dtype=np.float64)
    if predicted.shape!=expected.shape or not np.isfinite(expected).all() or not np.allclose(predicted,expected,atol=1e-10,rtol=1e-8):
        raise EvaluationError('MODEL_RECONSTRUCTION_MISMATCH')
    indices=sorted(set([0,len(ids)//2,len(ids)-1]));difference=np.abs(predicted-expected)
    receipt={'status':'PASS','atol':1e-10,'rtol':1e-8,'max_absolute_error':float(difference.max()),
        'max_relative_error':float(np.max(difference/np.maximum(np.abs(expected),1e-300))),
        'checked_rows':len(ids),'first_middle_last_indices':indices,'fitting_identity':fitted['context'].identity}
    names=[prefix+'/state.json',prefix+'/state.npz',prefix+'/reconstruction.json']
    store.publish(names[0],canonical_bytes(meta));store.publish(names[1],data);store.publish(names[2],canonical_bytes(receipt))
    return {'names':names,'metadata_hash':fingerprint(meta),'numeric_sha256':meta['numeric_sha256'],
            'context':asdict(fitted['context']),'target_id':meta['target_id'],'reconstruction':receipt}


def load_state(store,reference,expected_science,expected_manifest_hash,expected_context,expected_target):
    manifest=store.verify(expected_science,expected_manifest_hash)
    if len(reference['names'])!=3 or not set(reference['names'])<={r['name'] for r in manifest['artifacts']}:raise EvaluationError('MODEL_ARTIFACT_MEMBERSHIP')
    meta=json.loads(store.guard.child(store.root,reference['names'][0]).read_text());data=store.guard.child(store.root,reference['names'][1]).read_bytes()
    if fingerprint(meta)!=reference['metadata_hash'] or meta['numeric_sha256']!=reference['numeric_sha256']:
        raise EvaluationError('MODEL_TRUSTED_HASH_MISMATCH')
    validate_model(meta,data,expected_context,expected_target)
    return meta,data
