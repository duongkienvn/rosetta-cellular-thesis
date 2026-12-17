"""Read-only loading against externally approved Task02 trust anchors."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from .artifacts import ArtifactStore
from .contracts import RunIdentity
from .data_preparation import matrix_fingerprint, require_ids, target_panels
from .fingerprints import fingerprint
from .paths import PathGuard, safe_relative
from .provenance import sha256_file


def load_task02(checkout, trust):
    root=Path(checkout).resolve()
    directory=(root/safe_relative(trust['root'])).resolve(strict=True)
    if not directory.is_relative_to(root): raise ValueError('Input escaped checkout')
    run=RunIdentity(**trust['run_identity'])
    store=ArtifactStore(PathGuard((directory.parents[2],)),directory.parents[2],run)
    if store.root!=directory: raise ValueError('Task02 job path mismatch')
    manifest=store.verify(run.scientific_hash,trust['completion_hash'])
    required={'dataset_manifest.json','universes.json','panels.json','data_contracts.json','resources.json','historical_comparison.json'}
    for d in ('LUAD','LINCS'):
        required.update(f'{d}/{name}' for name in ['CP.parquet','GE.parquet','control_CP.parquet','control_GE.parquet','rows.csv','cohort.json','qc_decisions.json'])
    if {a['name'] for a in manifest['artifacts']}!=required: raise ValueError('Missing/unexpected required dataset artifacts')
    receipt_path=directory/'verification_receipt.json'
    if sha256_file(receipt_path)!=trust['verification_receipt_sha256']: raise ValueError('Untrusted verification receipt')
    receipt=json.loads(receipt_path.read_text(encoding='utf-8'))
    if (receipt.get('all_reread_verified') is not True or receipt['run_identity']!=trust['run_identity'] or
        receipt['expected_manifest_hash']!=trust['completion_hash'] or receipt['dataset_fingerprint']!=run.scientific_hash):
        raise ValueError('Unsuccessful/mismatched Task02 verification')
    evidence=(root/safe_relative(trust['post_verification_path'])).resolve(strict=True)
    if not evidence.is_relative_to(root) or sha256_file(evidence)!=trust['post_verification_sha256']:
        raise ValueError('Missing/untrusted subsequent scientific verification')
    post=json.loads(evidence.read_text(encoding='utf-8'))
    if post['status']!='PASS' or post['dataset_fingerprint']!=run.scientific_hash or post['complete_manifest_hash']!=trust['completion_hash']:
        raise ValueError('Scientific readiness verification failed')
    dataset=json.loads((directory/'dataset_manifest.json').read_text())
    if dataset['dataset_fingerprint']!=run.scientific_hash or fingerprint(dataset['binding'])!=run.scientific_hash:
        raise ValueError('Dataset binding mismatch')
    universe=json.loads((directory/'universes.json').read_text())
    panels=json.loads((directory/'panels.json').read_text())
    if target_panels(universe['common_GE'],universe['annotations'])!=panels:
        raise ValueError('Panel ranking/membership changed')
    loaded={}
    for d,n,g in [('LUAD',197,69),('LINCS',1140,511)]:
        rows=pd.read_csv(directory/d/'rows.csv',dtype=str,keep_default_na=False)
        ids=rows.treatment_id.tolist();groups=rows.perturbation_group.tolist()
        require_ids(ids);require_ids(groups)
        if len(ids)!=n or len(set(ids))!=n or len(set(groups))!=g: raise ValueError('Invalid cohort/group identities')
        arrays={}
        for m,p,columns in [('CP',1559,universe['common_CP']),('GE',978,universe['common_GE'])]:
            frame=pd.read_parquet(directory/d/(m+'.parquet'))
            if (frame.shape!=(n,p) or frame.index.tolist()!=ids or frame.columns.tolist()!=columns or
                not frame.dtypes.eq(np.dtype('float64')).all()): raise ValueError('Matrix identity/shape/dtype mismatch')
            expected=dataset['binding']['matrix_content'][d+'/'+m+'.parquet']
            if matrix_fingerprint(frame)!=expected or receipt['matrix_content'][d+'/'+m+'.parquet']!=expected:
                raise ValueError('Matrix scientific content mismatch')
            if m=='GE' and not np.isfinite(frame.to_numpy()).all(): raise ValueError('GE nonfinite')
            arrays[m]=frame
        loaded[d]={'ids':ids,'groups':groups,'X':arrays['CP'],'y':arrays['GE'],
                   'dataset_hash':fingerprint(dataset['datasets'][d]),'approved_preparation_hash':run.scientific_hash}
    return loaded,panels
