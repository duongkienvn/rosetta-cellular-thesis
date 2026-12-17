"""Bounded numerical regressions with independent high-precision arithmetic."""
from decimal import Decimal,localcontext
import math
import numpy as np
import pytest
from rosetta_thesis.evaluation import metrics,r2,Metric,paired_summary,conditional_bootstrap,fitting_mean_predictions
from rosetta_thesis.preprocessing import EvaluationError,FitContext


def decimal_reference(y,p,weights=None,baseline=None):
    with localcontext() as ctx:
        ctx.prec=100
        d=lambda x:Decimal.from_float(float(x))
        a=list(map(d,y));b=list(map(d,p));w=list(map(d,weights if weights is not None else [1]*len(y)))
        total=sum(w);mean=lambda v:sum(t*x for t,x in zip(w,v))/total
        ma,mb=mean(a),mean(b)
        va=sum(t*(x-ma)**2 for t,x in zip(w,a));vb=sum(t*(x-mb)**2 for t,x in zip(w,b))
        cov=sum(t*(x-ma)*(z-mb) for t,x,z in zip(w,a,b));sse=sum(t*(x-z)**2 for t,x,z in zip(w,a,b))
        result={'rmse':float((sse/total).sqrt()),'mae':float(sum(t*abs(x-z) for t,x,z in zip(w,a,b))/total)}
        if va:result['r2']=float(1-sse/va)
        if va and vb:
            result['pearson']=float(cov/(va*vb).sqrt());result['prediction_sd_ratio']=float((vb/va).sqrt())
        if baseline is not None:
            c=list(map(d,baseline));denom=sum(t*(x-z)**2 for t,x,z in zip(w,a,c))
            if denom:result['fit_mean_skill']=float(1-sse/denom)
        return result


@pytest.mark.parametrize('sign',[1,-1])
def test_reported_large_perfect_pearson(sign):
    y=[1e80,2e80,3e80];p=[sign*v for v in y]
    actual=metrics(y,p)
    assert actual['pearson'].status=='DEFINED' and actual['pearson'].value==sign
    assert actual['pearson'].value==decimal_reference(y,p)['pearson']


@pytest.mark.parametrize('scale',[1.,1e80,1e154,1e307])
def test_weighted_correlation_and_metrics_against_decimal(scale):
    y=[scale,2*scale,3*scale];p=[3*scale,scale,2*scale];w=[1.,3.,2.]
    actual=metrics(y,p,w);expected=decimal_reference(y,p,w)
    for name in ['pearson','rmse','mae','r2','prediction_sd_ratio']:
        assert actual[name].status=='DEFINED'
        assert actual[name].value==pytest.approx(expected[name],rel=2e-14,abs=1e-14)


@pytest.mark.parametrize('values',[[1,1,1],[1,1+1e-13,1+2e-13],[1e80,1e80,1e80]])
def test_constant_original_unit_guard_preserved(values):
    result=metrics(values,[1,2,3])
    assert result['pearson'].reason==result['spearman'].reason=='CONSTANT_OR_NEAR_CONSTANT_CORRELATION'


def test_average_ties_spearman_preserved():
    y=[1e80,1e80,2e80,3e80];p=[4e80,4e80,1e80,2e80];weights=[1,2,3,4]
    expected=decimal_reference([1.5,1.5,3,4],[3.5,3.5,1,2],weights)['pearson']
    assert metrics(y,p,weights)['spearman'].value==pytest.approx(expected,abs=1e-14)


def test_reported_baseline_skill():
    y=[1.,2.,3.];pred=[1e154,0,0];base=[1.5e154,1.5e154,0]
    actual=metrics(y,pred,baseline=base)['fit_mean_skill']
    assert actual.status=='DEFINED'
    assert actual.value==pytest.approx(1-1/(2*1.5**2),abs=1e-15)
    assert actual.value==pytest.approx(decimal_reference(y,pred,baseline=base)['fit_mean_skill'],abs=1e-15)


@pytest.mark.parametrize('weights',[[1,1,1],[1,2,3],[1e200,2e200,3e200]])
def test_weighted_large_baseline_skill(weights):
    y=[1.,2.,3.];p=[1e154,0,0];base=[1.5e154,1.5e154,0]
    result=metrics(y,p,weights,base)['fit_mean_skill']
    assert result.status=='DEFINED' and result.value==pytest.approx(decimal_reference(y,p,weights,base)['fit_mean_skill'],abs=1e-14)


def test_ordinary_zero_and_negative_baseline_skill():
    actual=metrics([1,2,3],[2,2,2],baseline=[0,0,0])['fit_mean_skill']
    assert actual.value==pytest.approx(1-2/14)
    assert metrics([1,2,3],[9,9,9],baseline=[2,2,2])['fit_mean_skill'].value<0
    zero=metrics([1,2,3],[2,2,2],baseline=[1,2,3])['fit_mean_skill']
    assert zero.status=='UNDEFINED' and zero.reason=='BASELINE_ERROR_ZERO'


def test_large_numerator_and_denominator_ratio_stays_finite():
    a=metrics([0,0],[1e308,1e308],baseline=[5e307,5e307])
    assert a['fit_mean_skill'].value==pytest.approx(-3)
    assert a['rmse'].value==pytest.approx(1e308)
    assert a['mae'].value==pytest.approx(1e308)


def test_adjacent_r2_rmse_mae_sd_ratio_and_mean():
    assert r2([1e154,2e154,3e154],[1e154,2e154,3e154]).value==1.
    assert metrics([0,0],[1e154,1e154])['rmse'].value==pytest.approx(1e154)
    assert metrics([0,0],[1e308,1e308])['mae'].value==pytest.approx(1e308)
    assert metrics([0,1e-5,2e-5],[0,1e150,2e150])['prediction_sd_ratio'].value==pytest.approx(1e155)
    context=FitContext('0'*64,('a','b'),('feature',),'t','inner_train','1'*64)
    assert fitting_mean_predictions([1e308,1e308],1,context=context).tolist()==[1e308]


def test_original_sst_threshold_and_negative_r2_preserved():
    assert r2([-.5e-6,.5e-6],[0,0]).reason=='SST_TOO_SMALL'
    assert r2([-1e-6,1e-6],[0,0]).status=='DEFINED'
    assert r2([1,2,3],[9,9,9]).value<0
    # Finite inputs can have an unrepresentable range/sum of squares yet valid R².
    m=np.finfo(float).max
    assert r2([-m,0,m],[-m,0,m]).value==1.


@pytest.mark.parametrize('bad',[[np.inf,1,2],[np.nan,1,2]])
def test_nonfinite_inputs_rejected(bad):
    with pytest.raises(EvaluationError):metrics(bad,[1,2,3])


def test_unrepresentable_and_unreliable_are_explicitly_undefined():
    m=np.finfo(float).max
    actual=metrics([m,m],[-m,-m],baseline=[m/2,m/2])
    assert actual['rmse'].status==actual['mae'].status=='UNDEFINED'
    assert 'NUMERICAL' in actual['rmse'].reason
    skill=metrics([1,2,3],[m,m,m],baseline=[0,0,0])['fit_mean_skill']
    assert skill.status=='UNDEFINED' and 'NUMERICAL' in skill.reason
    extreme=metrics([1e-300,1.,1e308],[1e-300,1.,1e308])['pearson']
    assert extreme.status=='UNDEFINED' and 'UNDERFLOW' in extreme.reason
    weights=metrics([0,1,2],[0,1,2],[1e-300,1,1e300])['pearson']
    assert weights.status=='UNDEFINED' and 'WEIGHT_UNDERFLOW' in weights.reason


def test_paired_median_finite_and_unrepresentable_difference():
    ids=['a','b'];kwargs={'contrast':'Ridge-Lasso','left_rows':['row'],'right_rows':['row'],'left_units':'u','right_units':'u'}
    result=paired_summary(ids,{t:Metric('DEFINED',1.) for t in ids},{t:Metric('DEFINED',-1e308) for t in ids},**kwargs)
    assert result['complete_case_median']==1e308 and result['superiority_summary_valid']
    result=paired_summary(ids,{t:Metric('DEFINED',1.7e308) for t in ids},{t:Metric('DEFINED',-1.7e308) for t in ids},**kwargs)
    assert result['complete_case_median'] is None and not result['superiority_summary_valid']
    assert result['planned_targets']==2 and result['paired_targets']==ids and result['numerical_failure_targets']==ids


def test_bootstrap_large_finite_median_fixed_population():
    y={t:[-1e-6,0,1e-6] for t in ['a','b']};p={t:[1e148]*3 for t in y}
    result=conditional_bootstrap(y,y,p,['group']*3,list(y),draws=2)
    assert result['status']=='ESTIMABLE' and result['fixed_targets']==['a','b']
    assert all(math.isfinite(v) for v in result['values']+result['interval'])
    assert result['values'][0]==pytest.approx(1.5e308)


def test_bootstrap_numerical_failure_keeps_undefined_draws(monkeypatch):
    import rosetta_thesis.evaluation as ev
    monkeypatch.setattr(ev,'r2',lambda y,p:Metric('DEFINED',1.7e308 if p[0]>0 else -1.7e308))
    result=conditional_bootstrap({'t':[0,1]},{'t':[1,1]},{'t':[-1,-1]},['g','g'],['t'],draws=3)
    assert result['status']=='NOT_ESTIMABLE' and result['valid_draws']==0 and result['undefined_draws']==3
    assert result['values']==[None]*3 and result['fixed_targets']==['t'] and result['interval'] is None


def test_bootstrap_opposite_sign_interval_uses_safe_linear_interpolation(monkeypatch):
    import rosetta_thesis.evaluation as ev
    values=iter([Metric('DEFINED',-1.7e308),Metric('DEFINED',0.),Metric('DEFINED',1.7e308),Metric('DEFINED',0.)])
    monkeypatch.setattr(ev,'r2',lambda y,p:next(values))
    result=conditional_bootstrap({'t':[0,1]},{'t':[0,1]},{'t':[0,1]},['g','g'],['t'],draws=2)
    assert result['interval']==pytest.approx([-1.615e308,1.615e308])
