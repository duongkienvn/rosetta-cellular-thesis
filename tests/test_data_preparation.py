from io import BytesIO
import hashlib
import json
import numpy as np
import pandas as pd
import pytest
from rosetta_thesis.data_preparation import (raw_header,schema,validate_metadata,unique_mapping,qc_pass,cohort,
    aggregate,common_universe,probe_mapping,target_panels,matrix_fingerprint,parquet_bytes,compare_historical,read_profile,xlsx_table)
from rosetta_thesis.artifacts import ArtifactStore
from rosetta_thesis.paths import PathGuard
from rosetta_thesis.contracts import RunIdentity


def test_exact_schema_and_duplicate_header(tmp_path):
    p=tmp_path/'duplicate.csv';p.write_text('Cells_A,Cells_A\n1,2\n')
    with pytest.raises(ValueError): raw_header(p)
    assert schema(['Metadata_number','Cells_A','x','g_at'],'CP')==(['Cells_A'],['Metadata_number','x','g_at'])
    assert common_universe(['Cells_B','Cells_A'],['Cells_A','Cells_C'],1)==['Cells_A']


def metadata():
    return pd.DataFrame({'key':['a','a','negcon'],'plate':['p']*3,'well':['1','2','3'],
         'pert_type':['trt','trt','control'],'control_type':['','','negcon'],'group':['gene','gene','']})


@pytest.mark.parametrize('column,value',[('key',''),('plate',''),('well',''),('pert_type','control'),('control_type','negcon')])
def test_metadata_invalid(column,value):
    m=metadata();m.loc[0,column]=value
    with pytest.raises(ValueError): validate_metadata(m,'key','plate','well')


def test_duplicate_wells_and_mapping():
    m=metadata();m.loc[1,'well']='1'
    with pytest.raises(ValueError): validate_metadata(m,'key','plate','well')
    m=metadata(); assert unique_mapping(m,'key','group',['a']).to_list()==['gene']
    m.loc[1,'group']='other'
    with pytest.raises(ValueError): unique_mapping(m,'key','group',['a'])
    with pytest.raises(ValueError): unique_mapping(metadata(),'key','group',['missing'])


def test_qc_strict_and_exact_cohort():
    table=pd.DataFrame({'identity':['a','equal','missing','inf','negcon','dose_20.0'],
        'RepCor':[.8,.5,np.nan,np.inf,1,.9],'Rand90Perc':[.5]*6})
    cp=qc_pass(table); assert cp=={'a','dose_20.0'}
    ids,audit=cohort(['a','dose_20.0','negcon'],['a','dose_20','negcon'],cp,{'a','dose_20'})
    assert ids==['a'] and audit['cp_only']==['dose_20.0'] and audit['ge_only']==['dose_20']
    with pytest.raises(ValueError): qc_pass(pd.concat([table,table.iloc[:1]]))


def test_equal_well_means_missing_policy():
    values=pd.DataFrame({'Cells_B':[1,np.inf,5],'Cells_A':[np.nan,np.nan,3.]})
    result,n=aggregate(values,['b','b','a'],'CP')
    assert result.index.tolist()==['a','b'] and n.to_dict()=={'a':1,'b':2}
    assert result.loc['b','Cells_B']==1 and np.isnan(result.loc['b','Cells_A'])
    assert result.loc['a','Cells_B']==5
    with pytest.raises(ValueError): aggregate(values,['b','b','a'],'GE')
    result,_=aggregate(pd.DataFrame({'g_at':[1.,3.,5.]}),['a','a','b'],'GE')
    assert result.loc['a','g_at']==2


def test_chunked_profile_and_control_separation(tmp_path):
    m=metadata();m['Cells_A']=[1.,3.,20.]
    p=tmp_path/'tiny.csv';m.to_csv(p,index=False)
    means,reps,meta,stats=read_profile(p,'CP','key','plate','well',{'a'},chunksize=1)
    assert stats['rows']==3 and means.loc['a','Cells_A']==2 and means.loc['negcon','Cells_A']==20
    assert reps.loc['a']==2


@pytest.mark.parametrize('rows',[ [('p','G'),('p','H')], [('p','G'),('p','G')], [('x','G')] ])
def test_probe_ambiguity(rows):
    with pytest.raises(ValueError): probe_mapping(pd.DataFrame(rows,columns=['probe','symbol']),['p'],'probe','symbol')


def test_panels_reference_and_invariants():
    probes=[f'p{i}_at' for i in range(978)]; annotations={p:'annotation' for p in probes}
    actual=target_panels(probes,annotations)
    # Independent reference arithmetic over raw UTF8 concatenation, not helper sort.
    reference=[(hashlib.sha256(b'rosetta-thesis-target-v1|20261217|'+p.encode('utf-8')).hexdigest(),p) for p in probes]
    reference.sort()
    assert [r['probe_id'] for r in actual]==[p for _,p in reference]
    assert actual==target_panels(list(reversed(probes)),annotations)
    panels={n:{r['probe_id'] for r in actual if n in r['memberships']} for n in
        ['smoke','diagnostic','locked_core','robustness','optional_comparator_null','full_expansion']}
    assert [len(s) for s in panels.values()]==[2,32,89,32,4,978]
    assert panels['smoke']<=panels['diagnostic']
    assert not panels['diagnostic']&panels['locked_core']
    assert panels['robustness']<=panels['locked_core'] and panels['optional_comparator_null']<=panels['locked_core']
    assert panels['full_expansion']==set(probes)
    with pytest.raises(ValueError): target_panels(probes[:120],annotations)


def test_content_fingerprint_and_roundtrip():
    a=pd.DataFrame({'Cells_A':[1.,np.nan],'Cells_B':[2.,3.]},index=pd.Index(['a','b'],name='treatment_id'))
    data=parquet_bytes(a); b=pd.read_parquet(BytesIO(data))
    assert matrix_fingerprint(a)==matrix_fingerprint(b)
    assert matrix_fingerprint(a)!=matrix_fingerprint(a.iloc[::-1])
    assert matrix_fingerprint(a)!=matrix_fingerprint(a.rename(index={'a':'new'}))
    assert matrix_fingerprint(a)!=matrix_fingerprint(a[['Cells_B','Cells_A']])
    comparison=compare_historical(a,b);assert comparison['pass']
    assert np.isfinite(comparison['max_relative_difference'])
    b.loc['a','Cells_A']+=1
    assert not compare_historical(a,b)['pass']


def test_dataset_artifacts_integrity_and_source_guard(tmp_path):
    source=tmp_path/'source';source.mkdir()
    guard=PathGuard((tmp_path/'owned',),(source,))
    run=RunIdentity('synthetic','data','THESIS_TASK_02','0'*64)
    with pytest.raises(ValueError): ArtifactStore(guard,source,run)
    store=ArtifactStore(guard,tmp_path/'owned',run)
    with pytest.raises(ValueError): store.verify(run.scientific_hash,'0'*64)
    frame=pd.DataFrame({'g_at':[1.]},index=['a'])
    store.publish('GE.parquet',parquet_bytes(frame));h=store.seal(run.scientific_hash,['GE.parquet'])
    assert store.verify(run.scientific_hash,h)
    (store.root/'GE.parquet').write_bytes(b'tamper')
    with pytest.raises(ValueError): store.verify(run.scientific_hash,h)


def test_xlsx_blank_index_header_and_formula_gate(tmp_path):
    from zipfile import ZipFile
    ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
    rel='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    p=tmp_path/'tiny.xlsx'
    with ZipFile(p,'w') as z:
        z.writestr('xl/workbook.xml',f'<workbook xmlns="{ns}" xmlns:r="{rel}"><sheets><sheet name="QC" r:id="r1"/></sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels','<Relationships><Relationship Id="r1" Target="worksheets/s.xml"/></Relationships>')
        z.writestr('xl/worksheets/s.xml',f'<worksheet xmlns="{ns}"><sheetData><row><c r="B1" t="inlineStr"><is><t>RepCor</t></is></c></row><row><c r="A2" t="inlineStr"><is><t>exact</t></is></c><c r="B2"><v>0.9</v></c></row></sheetData></worksheet>')
    a=xlsx_table(p,'QC');assert a.identity.tolist()==['exact'] and a.RepCor.tolist()==['0.9']


def test_pinned_mapping_incomplete_annotation_does_not_replace_probe():
    table=pd.DataFrame({'probe':['p_at'],'symbol':['GENE'],'taxid':['']})
    assert probe_mapping(table,['p_at'],'probe','symbol')=={'p_at':'GENE'}
