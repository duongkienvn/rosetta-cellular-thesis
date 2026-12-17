"""Task03 split-only materialization. No actual preprocessing or model execution."""
import argparse
import json
from pathlib import Path
import time
import psutil
from .artifacts import ArtifactStore,publish_json
from .contracts import RunIdentity
from .config import load_protocol
from .fingerprints import fingerprint,canonical_bytes
from .paths import PathGuard,protected_roots,repository_root
from .provenance import sha256_file
from .trusted_data import load_task02
from .splits import generate,validate


def materialize(trust_path,run_id):
    start=time.perf_counter();root=repository_root();trust=json.loads(Path(trust_path).read_text())
    protocol_hash=fingerprint(load_protocol(root/'planning/task0c/PROTOCOL_PROPOSAL.json'))
    if protocol_hash!=trust['protocol_hash']:raise ValueError('Protocol changed')
    datasets,panels=load_task02(root,trust)
    plans={}
    for dataset,data in datasets.items():
        for level in ('L1','L2','L3'):
            destination=None
            if level=='L3':
                other=next(d for d in datasets if d!=dataset);dest=datasets[other]
                destination={'dataset':other,'ids':dest['ids'],'groups':dest['groups'],'dataset_hash':dest['dataset_hash']}
            p=generate(dataset,data['ids'],data['groups'],level,data['dataset_hash'],protocol_hash,destination=destination)
            p['approved_preparation_hash']=data['approved_preparation_hash']
            p['generator_code_sha256']=sha256_file(Path(__file__).with_name('splits.py'))
            p['validation']=validate(p)
            plans[dataset+'_'+level]=p
    counts={'outer':sum(len(p['outer']) for p in plans.values()),
        'inner':sum(len(o['inner']) for p in plans.values() for o in p['outer']),
        'source_tuning':sum(len(p.get('tuning',[])) for p in plans.values()),
        'source_final':sum('source_final' in p for p in plans.values())}
    if counts!={'outer':20,'inner':60,'source_tuning':6,'source_final':2}:raise ValueError('Unexpected split registry population')
    code={p.name:sha256_file(p) for p in sorted(Path(__file__).parent.glob('*.py'))}
    binding={'schema':1,'protocol_hash':protocol_hash,'trust_config_hash':fingerprint(trust),'plans_hash':fingerprint(plans),'code':code}
    science=fingerprint(binding);run=RunIdentity(run_id,'split-registry','THESIS_TASK_03',science)
    owned=root/'.local/task03/artifacts'
    guard=PathGuard((owned,),(*protected_roots(),root/trust['root']))
    store=ArtifactStore(guard,owned,run);names=[]
    for name,plan in plans.items():
        relative='splits/'+name+'.json';store.publish(relative,canonical_bytes(plan));names.append(relative)
    registry={'binding':binding,'counts':counts,'plans':{n:fingerprint(p) for n,p in plans.items()},
        'authorization':'split definitions only; no actual preprocessing/model fitting/scoring',
        'resources':{'wall_seconds_before_publication':time.perf_counter()-start,'rss_bytes':psutil.Process().memory_info().rss,
                     'windows_peak_wset_bytes':getattr(psutil.Process().memory_info(),'peak_wset',None)}}
    store.publish('registry.json',canonical_bytes(registry));names.append('registry.json')
    mh=store.seal(science,names);store.verify(science,mh)
    receipt={'run_identity':run.__dict__,'root':store.root.relative_to(root).as_posix(),'expected_manifest_hash':mh,
             'counts':counts,'protocol_hash':protocol_hash,'Task02_verified':True,'actual_preprocessing_runs':0,'model_fits':0}
    publish_json(guard,store.root/'verification_receipt.json',receipt)
    return receipt


def main():
    parser=argparse.ArgumentParser(description='Task03 split definitions only; no model or actual preprocessing execution')
    parser.add_argument('--trust',required=True);parser.add_argument('--run-id',required=True)
    args=parser.parse_args();print(json.dumps(materialize(args.trust,args.run_id),indent=2))


if __name__=='__main__':main()
