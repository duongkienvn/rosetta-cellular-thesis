"""Authorized non-training Task02 runner; immutable job-specific dataset publication."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import shutil
import time
import importlib.metadata
import numpy as np
import pandas as pd
import psutil
from .artifacts import ArtifactStore
from .config import load_protocol
from .contracts import RunIdentity, DatasetContract, Metadata
from .data_preparation import (xlsx_table,qc_pass,cohort,read_profile,unique_mapping,common_universe,
    probe_mapping,target_panels,matrix_fingerprint,parquet_bytes,diagnostics,compare_historical)
from .fingerprints import fingerprint,ordered_identity,canonical_bytes
from .paths import input_path,repository_root,PathGuard,protected_roots
from .provenance import sha256_file


def prepare(config_path,run_id):
    start=time.perf_counter(); root=repository_root()
    config=json.loads(Path(config_path).read_text(encoding='utf-8'))
    protocol=load_protocol(root/'planning/task0c/PROTOCOL_PROPOSAL.json')
    if config['schema']!=1 or config['protocol']!=protocol['protocol_id']: raise ValueError('Configuration protocol mismatch')
    if shutil.disk_usage(root).free < 5*1024**3+10*1024**3: raise ValueError('Insufficient storage headroom')
    owned=root/'data/processed/thesis/task02'; guard=PathGuard((owned,),protected_roots())
    sources={}; products={}; history={}; summaries={}; peak=0
    def source(name,expected=None):
        p=input_path(name); h=sha256_file(p)
        if expected and h!=expected: raise ValueError('Source fingerprint differs from approved reference')
        sources[name]={'bytes':p.stat().st_size,'sha256':h,'format':''.join(p.suffixes)}
        return p
    qc=source(config['qc'],'431112f1e98faa81366be274cd8993ff63f67db19a571d0f5332e8a2706063b5')
    annotation=xlsx_table(source(config['probe_mapping'],config['probe_mapping_sha256']),'sheet1')
    for label,spec in config['datasets'].items():
        print('Preparing',label,flush=True)
        passes={m:qc_pass(xlsx_table(qc,sheet+'-'+label.lower())) for m,sheet in [('CP','cp'),('GE','l1k')]}
        means={}; replicas={}; metadata={}; stats={}
        for m,profile in spec['profiles'].items():
            p=source(profile['path'],profile['sha256'])
            means[m],replicas[m],metadata[m],stats[m]=read_profile(p,m,profile['key'],profile['plate'],profile['well'],passes['CP']&passes['GE'])
            if (stats[m]['rows'],stats[m]['features'])!=(profile['rows'],profile['features']): raise ValueError('Source shape drift')
            sources[profile['path']].update({'schema':list(metadata[m].columns)+stats[m]['feature_names'],
                'metadata_columns':stats[m]['metadata'],'scientific_features':stats[m]['feature_names'],
                'normalization':'supplied upstream normalized CP; supplied processed GE, no fitted thesis transforms'})
            peak=max(peak,psutil.Process().memory_info().rss)
        cpkey=spec['profiles']['CP']['key']; gekey=spec['profiles']['GE']['key']
        ids,reconciliation=cohort(metadata['CP'][cpkey],metadata['GE'][gekey],passes['CP'],passes['GE'])
        mapping=pd.read_csv(source(spec['group_mapping']),dtype=str,keep_default_na=False)
        if mapping.PERT.duplicated().any() or set(mapping.PERT)!=set(ids): raise ValueError('Historical cohort identity discrepancy')
        mapping=mapping.set_index('PERT').loc[ids]
        if label=='LUAD':
            genes=unique_mapping(metadata['CP'],cpkey,'Metadata_NCBIGeneID',ids)
            if genes.tolist()!=mapping.NCBIGeneID.tolist(): raise ValueError('Perturbation-gene crosswalk mismatch')
            cross=mapping[['perturbation_gene','NCBIGeneID']].drop_duplicates()
            if cross.perturbation_gene.duplicated().any() or cross.NCBIGeneID.duplicated().any(): raise ValueError('Ambiguous gene crosswalk')
            groups=mapping.perturbation_gene
            a=unique_mapping(metadata['CP'],cpkey,'Metadata_broad_sample',ids)
            b=unique_mapping(metadata['GE'],gekey,'pert_mfc_id',ids)
            if a.tolist()!=b.tolist(): raise ValueError('Exact allele construct mismatch')
        else:
            a=unique_mapping(metadata['CP'],cpkey,'Metadata_pert_id',ids)
            b=unique_mapping(metadata['GE'],gekey,'pert_id',ids)
            if a.tolist()!=b.tolist() or a.tolist()!=mapping.compound_id.tolist(): raise ValueError('Compound crosswalk mismatch')
            groups=a
        if groups.eq('').any(): raise ValueError('Missing perturbation group')
        observed={'treatments':len(ids),'groups':groups.nunique(),
                  'cp_wells':int(replicas['CP'].loc[ids].sum()),'ge_wells':int(replicas['GE'].loc[ids].sum())}
        if observed!=spec['expected']: raise ValueError('Cohort cardinality discrepancy; no publication')
        rows=pd.DataFrame({'treatment_id':ids,'perturbation_group':groups.to_list(),
            'cp_replicates':replicas['CP'].loc[ids].to_list(),'ge_replicates':replicas['GE'].loc[ids].to_list()})
        if label=='LUAD': rows['NCBIGeneID']=genes.to_list()
        cp_ids=set(metadata['CP'][cpkey]); ge_ids=set(metadata['GE'][gekey]); retained=set(ids)
        products[label]={'means':{m:means[m].loc[ids].rename_axis('treatment_id') for m in means},
            'controls':{m:means[m].loc[['negcon']].rename_axis('treatment_id') for m in means},'rows':rows,'stats':stats,
            'reconciliation':reconciliation,'cohort':observed,'groups':groups.value_counts().to_dict(),
            'qc_counts':{m:len(passes[m]) for m in passes},
            'qc_decisions':[{'treatment_id':i,'cp_present':i in cp_ids,
                'ge_present':i in ge_ids,'cp_qc_pass':i in passes['CP'],
                'ge_qc_pass':i in passes['GE'],'retained':i in retained,'exact_negcon':i=='negcon'}
                for i in sorted(cp_ids|ge_ids)]}
    features=common_universe(*[products[d]['means']['CP'].columns.tolist() for d in ('LUAD','LINCS')],1559)
    probes=common_universe(*[products[d]['means']['GE'].columns.tolist() for d in ('LUAD','LINCS')],978)
    # Exact pinned probe->symbol rows define eligibility; incomplete taxonomy is
    # retained as annotation uncertainty, never repaired via alias substitution.
    annotations=probe_mapping(annotation,probes,'probe_id','symbol')
    selected_annotations=annotation.loc[annotation.probe_id.isin(probes)]
    if not selected_annotations.taxid.isin(['9606','']).all(): raise ValueError('Nonhuman probe annotation')
    panels=target_panels(probes,annotations)
    output={}; logical={}
    for label,product in products.items():
        for m,cols in [('CP',features),('GE',probes)]:
            new=product['means'][m].loc[:,cols]
            oldspec=config['datasets'][label]['historical'][m]
            old=pd.read_parquet(source(oldspec['path'],oldspec['sha256']))
            comparison=compare_historical(new,old,**config['comparison'])
            history[label+'_'+m]=comparison
            if not comparison['pass']: raise ValueError('Historical mean discrepancy; blocked publication')
            for name,frame in [(m,new),('control_'+m,product['controls'][m].loc[:,cols])]:
                name=label+'/'+name+'.parquet'; output[name]=parquet_bytes(frame);logical[name]=matrix_fingerprint(frame)
            product.setdefault('diagnostics',{})[m]=diagnostics(new)
            if m=='GE' and product['diagnostics'][m]['missing']: raise ValueError('GE target validity')
        summaries[label]={k:product[k] for k in ['cohort','groups','reconciliation','stats','diagnostics','qc_counts']}
        summaries[label]['measurement']={'GE_hours':96 if label=='LUAD' else 24,'CP_time':'NOT_VERIFIED',
             'GE_units':'supplied processed readouts; cross-dataset biological calibration NOT_VERIFIED'}
        output[label+'/rows.csv']=product['rows'].to_csv(index=False).encode()
        output[label+'/qc_decisions.json']=canonical_bytes(product['qc_decisions'])
        output[label+'/cohort.json']=canonical_bytes(summaries[label])
    native={d:{'native_CP':products[d]['stats']['CP']['feature_names'],
        'source_only_CP':sorted(set(products[d]['stats']['CP']['feature_names'])-set(features))} for d in products}
    universe={'common_CP':features,'common_GE':probes,'ordered_CP_hash':ordered_identity(features),
        'ordered_GE_hash':ordered_identity(probes),'native':native,'annotations':annotations,
        'pinned_probe_rows':selected_annotations.to_dict(orient='records'),
        'annotation_limitations':{'incomplete_taxid_rows':int(selected_annotations.taxid.eq('').sum()),
            'policy':'exact pinned probe/symbol preserved, incomplete taxonomy/Entrez not inferred'},
        'CP_families':[{'feature':f,'compartment':f.split('_')[0],'measurement_family':f.split('_')[1],
                        'channel_semantics':'NOT_VERIFIED'} for f in features]}
    environment={k:importlib.metadata.version(k) for k in ['numpy','pandas','pyarrow']}
    code={p.name:sha256_file(p) for p in sorted(Path(__file__).parent.glob('*.py'))}
    binding={'schema':1,'protocol':fingerprint(protocol),'config':fingerprint(config),'inputs':sources,'matrix_content':logical,
             'panels':fingerprint(panels),'universe':fingerprint(universe),'code':code,'environment':environment}
    scientific=fingerprint(binding)
    contracts={}
    for d in products:
        contracts[d]={}
        for m in ('CP','GE'):
            verified=lambda value,evidence: Metadata('VERIFIED',value,evidence)
            unresolved=lambda reason: Metadata('NOT_VERIFIED','',reason)
            contract=DatasetContract(d+'-'+m,m,'genetic' if d=='LUAD' else 'compound',
                verified(ordered_identity(products[d]['means'][m].index.tolist()),'exact retained treatment order'),
                verified(fingerprint(products[d]['rows'].perturbation_group.tolist()),'validated crosswalk with row identities'),
                verified(ordered_identity(features if m=='CP' else probes),'exact ordered schema'),
                verified(config['datasets'][d]['profiles'][m]['path'],'input SHA256 in binding'),
                verified('strict RepCor > Rand90Perc both modalities','pinned QC workbook'),
                unresolved('supplied upstream normalization; original scaler arrays not available'),
                unresolved('CP time unknown') if m=='CP' else verified('96h' if d=='LUAD' else '24h','raw GE metadata'),
                unresolved('supplied assay units; cross-dataset scale not established'),
                verified('exact negcon excluded; separate means','raw control annotations'),
                verified('CP inf->missing, feature-wise mean, no imputation' if m=='CP' else 'nonfinite fail, no imputation','accepted v0.1.0'),
                verified(logical[d+'/'+m+'.parquet'],'canonical matrix content fingerprint'))
            from dataclasses import asdict
            contracts[d][m]=asdict(contract)
    run=RunIdentity(run_id,'core-data','THESIS_TASK_02',scientific)
    store=ArtifactStore(guard,owned,run)
    manifest={'dataset_fingerprint':scientific,'binding':binding,'datasets':{d:{'cohort':summaries[d]['cohort'],
        'X':logical[d+'/CP.parquet'],'y':logical[d+'/GE.parquet']} for d in products},
        'policy':'equal-weight well means; CP nonfinite to missing; no global empirical filtering/scaling/imputation; controls separate',
        'status':'MATERIALIZED_PENDING_REVIEW','warnings':['QC uses both modalities','cross-dataset scale NOT_VERIFIED']}
    peak=max(peak,psutil.Process().memory_info().rss)
    metrics={'wall_seconds':time.perf_counter()-start,'sampled_peak_rss_bytes':peak,
        'windows_process_peak_wset_bytes':getattr(psutil.Process().memory_info(),'peak_wset',None),
        'free_disk_bytes':shutil.disk_usage(root).free,'model_fits':0,'folds_generated':0}
    for name,value in [('dataset_manifest.json',manifest),('data_contracts.json',contracts),('universes.json',universe),('panels.json',panels),
                       ('historical_comparison.json',history),('resources.json',metrics)]: output[name]=canonical_bytes(value)
    if sum(map(len,output.values()))>5*1024**3: raise ValueError('Preparation storage cap')
    for name,data in output.items(): store.publish(name,data)
    mh=store.seal(scientific,list(output)); store.verify(scientific,mh)
    for name in logical:
        loaded=pd.read_parquet(store.root/name)
        if matrix_fingerprint(loaded)!=logical[name]: raise ValueError('Published matrix reread mismatch')
    for name,value in sources.items():
        if sha256_file(input_path(name))!=value['sha256']: raise ValueError('Source changed during run')
    receipt={'root':store.root.relative_to(root).as_posix(),'run_identity':run.__dict__,
             'expected_manifest_hash':mh,'dataset_fingerprint':scientific,'output_count':len(output),
             'matrix_content':logical,'resources':metrics,'all_reread_verified':True}
    from .artifacts import publish_json
    publish_json(guard,store.root/'verification_receipt.json',receipt)
    return receipt


def main():
    parser=argparse.ArgumentParser(description='Authorized Task02 preparation only; no fitting')
    parser.add_argument('--config',required=True); parser.add_argument('--run-id',required=True)
    args=parser.parse_args()
    print(json.dumps(prepare(args.config,args.run_id),indent=2))


if __name__=='__main__': main()
