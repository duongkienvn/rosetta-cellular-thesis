import json
import numpy as np
import pandas as pd
import pytest
from rosetta_thesis.artifacts import ArtifactStore,publish_json
from rosetta_thesis.contracts import RunIdentity
from rosetta_thesis.data_preparation import parquet_bytes,matrix_fingerprint,target_panels
from rosetta_thesis.fingerprints import fingerprint,canonical_bytes
from rosetta_thesis.paths import PathGuard
from rosetta_thesis.provenance import sha256_file
from rosetta_thesis.trusted_data import load_task02


@pytest.fixture
def synthetic_task02(tmp_path):
    features=[f'Cells_synthetic{i}' for i in range(1559)];probes=[f'p{i}_at' for i in range(978)]
    annotation={p:'synthetic' for p in probes};content={};payload={};datasets={}
    for d,n,g in [('LUAD',197,69),('LINCS',1140,511)]:
        ids=[f'{d}-row{i}' for i in range(n)];groups=[f'group{i%g}' for i in range(n)]
        payload[d+'/rows.csv']=pd.DataFrame({'treatment_id':ids,'perturbation_group':groups}).to_csv(index=False).encode()
        for modality,columns in [('CP',features),('GE',probes)]:
            frame=pd.DataFrame(np.tile(np.arange(n,dtype=float)[:,None],(1,len(columns))),columns=columns,index=ids)
            name=d+'/'+modality+'.parquet';payload[name]=parquet_bytes(frame);content[name]=matrix_fingerprint(frame)
            payload[d+'/control_'+modality+'.parquet']=parquet_bytes(frame.iloc[:1])
        for name in ['cohort.json','qc_decisions.json']:payload[d+'/'+name]=b'{}'
        datasets[d]={'synthetic':True}
    binding={'matrix_content':content};science=fingerprint(binding)
    run=RunIdentity('synthetic','core-data','THESIS_TASK_02',science);guard=PathGuard((tmp_path,))
    store=ArtifactStore(guard,tmp_path/'data',run)
    payload['dataset_manifest.json']=canonical_bytes({'dataset_fingerprint':science,'binding':binding,'datasets':datasets})
    payload['universes.json']=canonical_bytes({'common_CP':features,'common_GE':probes,'annotations':annotation})
    payload['panels.json']=canonical_bytes(target_panels(probes,annotation))
    for name in ['data_contracts.json','resources.json','historical_comparison.json']:payload[name]=b'{}'
    for name,data in payload.items():store.publish(name,data)
    mh=store.seal(science,list(payload))
    receipt={'all_reread_verified':True,'run_identity':run.__dict__,'dataset_fingerprint':science,
        'expected_manifest_hash':mh,'matrix_content':content}
    receiptpath=publish_json(guard,store.root/'verification_receipt.json',receipt)
    postpath=publish_json(guard,tmp_path/'post.json',{'status':'PASS','dataset_fingerprint':science,'complete_manifest_hash':mh})
    trust={'root':store.root.relative_to(tmp_path).as_posix(),'run_identity':run.__dict__,'completion_hash':mh,
        'verification_receipt_sha256':sha256_file(receiptpath),'post_verification_path':'post.json','post_verification_sha256':sha256_file(postpath)}
    return tmp_path,store,trust


def test_trusted_positive_load_and_tamper_receipts(synthetic_task02):
    root,store,trust=synthetic_task02
    data,panels=load_task02(root,trust)
    assert data['LUAD']['X'].shape==(197,1559) and len(panels)==978
    p=store.root/'verification_receipt.json';saved=p.read_bytes();p.unlink()
    with pytest.raises(FileNotFoundError):load_task02(root,trust)
    p.write_bytes(saved.replace(b'true',b'false'))
    with pytest.raises(ValueError,match='receipt'):load_task02(root,trust)
    p.write_bytes(saved);(root/'post.json').unlink()
    with pytest.raises(FileNotFoundError):load_task02(root,trust)


def test_trusted_matrix_bytes_cannot_self_authorize(synthetic_task02):
    root,store,trust=synthetic_task02
    p=store.root/'LUAD/rows.csv';p.write_bytes(p.read_bytes().replace(b'LUAD-row0',b'CHANGED-0',1))
    with pytest.raises(ValueError):load_task02(root,trust)


def test_failed_verification_is_rejected_even_with_matching_receipt_hash(synthetic_task02):
    root,store,trust=synthetic_task02;p=store.root/'verification_receipt.json'
    receipt=json.loads(p.read_text());receipt['all_reread_verified']=False;p.write_text(json.dumps(receipt))
    trust['verification_receipt_sha256']=sha256_file(p)
    with pytest.raises(ValueError,match='Unsuccessful'):load_task02(root,trust)
