import copy
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import r2_score
from rosetta_thesis import paths
from rosetta_thesis.provenance import canonical_hash, save_checkpoint, load_checkpoint, sha256_file


def test_external_read_only_and_traversal(tmp_path, monkeypatch):
    (tmp_path/'input.txt').write_text('input')
    monkeypatch.setenv('ROSETTA_NCKH_ROOT',str(tmp_path))
    with paths.open_input('input.txt') as f:
        assert f.read()==b'input'
        assert not f.writable()
    outside=tmp_path.parent/'outside.txt';outside.write_text('outside')
    with pytest.raises(ValueError): paths.input_path('../outside.txt')
    with pytest.raises(ValueError): paths.output_path('../outside.txt')


def test_checkpoint_integrity_and_no_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(paths,'repository_root',lambda:tmp_path)
    monkeypatch.setattr(paths,'settings',lambda:{})
    monkeypatch.delenv('ROSETTA_NCKH_ROOT',raising=False)
    monkeypatch.delenv('ROSETTA_DATA_ROOT',raising=False)
    payload={'experiment':'synthetic-no-training','folds':[0,1],'score':0.25}
    p=save_checkpoint('results/test/checkpoint.json',payload)
    assert load_checkpoint(p)==payload
    with pytest.raises(FileExistsError):save_checkpoint('results/test/checkpoint.json',payload)
    envelope=json.loads(p.read_text());envelope['payload']['score']=5;p.write_text(json.dumps(envelope))
    with pytest.raises(ValueError):load_checkpoint(p)
    assert canonical_hash({'a':1,'b':2})==canonical_hash({'b':2,'a':1})


def test_r2_definition():
    y=np.array([1.,2.,3.,4.]); pred=np.array([1.,2.,2.,5.])
    assert r2_score(y,pred,force_finite=False)==pytest.approx(0.6)
    assert r2_score(y,y,force_finite=False)==1


@pytest.fixture
def legacy():
    return pytest.importorskip('rosetta_thesis._inherited.cp_to_ge_lasso')


def test_legacy_nested_fold_isolation(legacy):
    from rosetta_thesis._inherited.cp_to_ge_mlp import validate_plan
    plan=legacy.make_fold_plan([f't{i}' for i in range(36)],outer_folds=3,inner_folds=3)
    validate_plan(plan,3,3)
    bad=copy.deepcopy(plan);bad['outer'][0]['inner'][0]['train'].append(plan['outer'][0]['test'][0])
    with pytest.raises(ValueError):validate_plan(bad,3,3)
    with pytest.raises(ValueError):legacy.make_fold_plan(['a']*36,3,3)


def test_legacy_model_defaults_without_fit(legacy):
    from rosetta_thesis._inherited import mlp_v2
    pipe=legacy.pipeline();assert pipe.named_steps['target'].regressor.max_iter==20000
    assert pipe.named_steps['target'].regressor.tol==1e-5
    assert len(legacy.DEFAULT_ALPHAS)==28
    candidates=mlp_v2.candidates(mlp_v2.GRID,mlp_v2.SETTINGS)
    assert len(candidates)==12
    model=mlp_v2.make_model(candidates[0],mlp_v2.SETTINGS,42)
    assert model.named_steps['target'].regressor.early_stopping
    assert not hasattr(model.named_steps['target'].regressor,'coefs_')


def test_legacy_matching_qc_and_means(legacy):
    from rosetta_thesis._inherited.prepare_luad import quality_overlap,align_means
    from rosetta_thesis._inherited.compare_luad_upstream import key_map
    qc=pd.DataFrame({'allele':['A','B'],'RepCor':[.7,.5],'Rand90Perc':[.5,.5]})
    keep,counts=quality_overlap(qc,qc);assert keep=={'A'} # strict comparison
    # Historical preparation uses group means, then exact identity alignment.
    cp=pd.DataFrame({'f':[1.,3.,7.]},index=['A','A','B']).groupby(level=0).mean()
    ge=pd.DataFrame({'g':[4.,8.]},index=['B','A'])
    x,y=align_means(cp,ge,{'A','B'});assert list(x.index)==list(y.index)==['A','B']
    assert x.loc['A','f']==2 and y.loc['A','g']==8
    with pytest.raises(ValueError):align_means(cp.replace(2,np.nan),ge,{'A'})


def test_migration_hash_integrity():
    import csv
    root=paths.repository_root()
    with (root/'docs/migration/MIGRATION_MANIFEST.csv').open(encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    for row in rows:
        if row['destination_path']:
            p=root/row['destination_path']
            if not p.exists():pytest.skip('Private migration is not distributed')
            assert sha256_file(p)==row['destination_sha256']
            if row['classification']=='REFERENCE_ONLY':assert row['source_sha256']==row['destination_sha256']


def test_legacy_null_threshold_and_strict_decision(legacy):
    from rosetta_thesis._inherited.evaluate_repeated_null import distribution
    values=np.array([-.2,0.,.1,.2])
    threshold=float(np.quantile(values,.99,method='linear'))+.2
    result=distribution(values,np.array([threshold,threshold+.01]),np.array([False,True]))
    assert result['threshold']==pytest.approx(threshold)
    assert result['predictable_count']==1


def test_legacy_atomic_checkpoint_publication(legacy,tmp_path):
    from rosetta_thesis._inherited.cp_to_ge_lasso_parallel import atomic_json
    p=tmp_path/'legacy-result.json'
    record={'experiment':'synthetic','status':'success','folds':[]}
    atomic_json(p,record,exclusive=True)
    assert json.loads(p.read_text())==record
    with pytest.raises(FileExistsError):atomic_json(p,record,exclusive=True)
