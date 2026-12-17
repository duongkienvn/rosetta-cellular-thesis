import numpy as np
import pytest
from rosetta_thesis.evaluation import (Metric,metrics,r2,group_weights,evaluate_oof,paired_summary,cluster_draws,
    conditional_bootstrap,fitting_mean_predictions)
from rosetta_thesis.preprocessing import EvaluationError


def test_reference_arithmetic_negative_undefined_and_baseline():
    from rosetta_thesis.preprocessing import FitContext
    context=FitContext('0'*64,('fit-a','fit-b'),('feature',),'t','inner_train','1'*64)
    m=metrics([1,2,3,4],[1,2,2,5],baseline=fitting_mean_predictions([0,2],4,context=context))
    assert m['r2'].value==pytest.approx(.6) and m['rmse'].value==pytest.approx(np.sqrt(.5)) and m['mae'].value==.5
    assert m['fit_mean_skill'].value==pytest.approx(1-2/14)
    assert r2([1,2,3],[9,9,9]).value<0
    m=metrics([1,1],[2,2]);assert m['r2'].value is None and m['pearson'].value is None and m['rmse'].value==1
    assert r2([1,1+1e-8],[1,1]).status=='UNDEFINED'


@pytest.mark.parametrize('attack',['missing','duplicate','order','target','units','folds','nonfinite'])
def test_oof_rejects_invalid_predictions(attack):
    args={'expected_ids':['a','b','c','d'],'actual_ids':['a','b','c','d'],'expected_target':'t','actual_target':'t',
        'expected_units':'u','actual_units':'u','y':[1,2,3,4],'pred':[1,2,2,5],'fold_ids':[0,0,1,1],'expected_fold_ids':[0,0,1,1]}
    if attack=='missing':args['actual_ids'].pop()
    elif attack=='duplicate':args['actual_ids'][0]='b'
    elif attack=='order':args['actual_ids'].reverse()
    elif attack=='target':args['actual_target']='other'
    elif attack=='units':args['actual_units']='other'
    elif attack=='folds':args['fold_ids']=[0,1,1,1]
    else:args['pred'][0]=np.inf
    with pytest.raises(ValueError):evaluate_oof(**args)


def test_pooled_not_median_fold_and_weighted_groups():
    ids=list('abcd');m=evaluate_oof(ids,ids,'t','t','u','u',[1,2,3,4],[1,2,2,5],[0,0,1,1],expected_fold_ids=[0,0,1,1])
    assert m['r2'].value==pytest.approx(.6) and m['median_fold_r2'].value==-1
    w=group_weights(['large','large','large','small']);assert w.tolist()==[1/3]*3+[1]
    y=np.array([0,1,2,4]);p=np.array([0,0,0,0]);mu=np.average(y,weights=w)
    assert r2(y,p,w).value==pytest.approx(1-np.sum(w*(y-p)**2)/np.sum(w*(y-mu)**2))


def test_paired_difference_before_median_fixed_denominators():
    targets=['a','b','c'];left={t:Metric('DEFINED',v) for t,v in zip(targets,[1,10,100])};right={t:Metric('DEFINED',v) for t,v in zip(targets,[0,90,99])}
    result=paired_summary(targets,left,right,'Ridge-Lasso',left_rows=['row'],right_rows=['row'],left_units='u',right_units='u')
    assert result['complete_case_median']==1 and np.median([1,10,100])-np.median([0,90,99])==-80
    right['a']=Metric('UNDEFINED',None,'failed')
    result=paired_summary(targets,left,right,'Ridge-Lasso',left_rows=['row'],right_rows=['row'],left_units='u',right_units='u')
    assert result['planned_targets']==3 and result['paired_evaluable']==2 and not result['superiority_summary_valid']
    with pytest.raises(EvaluationError):paired_summary(targets,left,right,'Ridge-Lasso',left_rows=['a'],right_rows=['b'],left_units='u',right_units='u')


def test_bootstrap_shared_clusters_and_undefined_no_redraw():
    groups=['a','a','b','b'];draws=cluster_draws(groups,20)
    assert all(sum(ix<2) in (0,2,4) and len(ix)==4 for ix in draws)
    y={'one':[0,0,1,1],'two':[0,1,2,3]};left={k:list(v) for k,v in y.items()};right={k:[0]*4 for k in y}
    result=conditional_bootstrap(y,left,right,groups,['one','two'],draws=20,shared_draws=draws)
    assert result['planned_draws']==20 and result['undefined_draws']>0 and result['status']=='NOT_ESTIMABLE'
    assert result==conditional_bootstrap(y,left,right,groups,['one','two'],draws=20,shared_draws=draws)
    with pytest.raises(EvaluationError):conditional_bootstrap(y,left,right,groups,['one'],draws=20)
    bad=[np.array([0,0,2,3])]*2
    with pytest.raises(EvaluationError):conditional_bootstrap(y,left,right,groups,['one','two'],draws=2,shared_draws=bad)


def test_bootstrap_valid_interval():
    y={'t':[0,1,2,3]};a={'t':[0,1,2,3]};b={'t':[0,0,0,0]}
    result=conditional_bootstrap(y,a,b,['a','a','b','b'],['t'],draws=10)
    assert result['valid_draws']==10 and len(result['interval'])==2


def test_completion_accounting_is_separate_from_estimability():
    from rosetta_thesis.evaluation import evaluation_coverage
    rows=['a','b'];targets=['one','two','three']
    records={'one':{'status':'completed','row_ids':rows,'metric':Metric('UNDEFINED',None,'SST_TOO_SMALL')},
             'two':{'status':'failed','row_ids':[],'metric':Metric('UNDEFINED',None,'FIT_FAILURE')}}
    result=evaluation_coverage(targets,rows,records)
    assert result['planned_targets']==3 and result['completed']==1 and result['failed']==1 and result['not_attempted']==1 and result['evaluable']==0
    records['one']['row_ids']=['a']
    with pytest.raises(EvaluationError):evaluation_coverage(targets,rows,records)


def test_group_weights_are_recomputed_for_each_evaluated_fold():
    ids=list('abcdef');groups=['g','g','h','g','j','j'];y=[0,1,3,2,4,7];pred=[0,0,2,1,3,6];fold=[0,0,0,1,1,1]
    result=evaluate_oof(ids,ids,'t','t','u','u',y,pred,fold,expected_fold_ids=fold,groups=groups)
    assert result['per_fold_r2']['0'].value==r2(y[:3],pred[:3],group_weights(groups[:3])).value
    assert result['per_fold_r2']['1'].value==r2(y[3:],pred[3:],group_weights(groups[3:])).value
    with pytest.raises(EvaluationError):metrics(1.,1.)


def test_rank_correlation_does_not_hide_original_unit_near_constancy():
    result=metrics([1.,1.+1e-13],[0.,1.])
    assert result['pearson'].status==result['spearman'].status=='UNDEFINED'
