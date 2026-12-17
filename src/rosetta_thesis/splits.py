"""Versioned, outcome-free deterministic split construction and leakage validation."""
from collections import Counter
import hashlib
from .fingerprints import canonical_bytes, fingerprint, ordered_identity
from .contracts import digest

VERSION='rosetta-thesis-split-v1'
SEED=20261218


def namespace(dataset,level,stage,outer=None):
    if (type(dataset) is not str or not dataset.strip() or level not in ('L1','L2','L3') or
        stage not in ('outer','inner','source') or
        (stage=='inner' and (type(outer) is not int or outer<0)) or (stage!='inner' and outer is not None)):
        raise ValueError('Unknown split namespace')
    return {'generator':VERSION,'seed':SEED,'dataset':dataset,'level':level,'stage':stage,'outer_fold':outer}


def rank_key(ns,identity):
    # Canonical JSON is collision-free for separators occurring in exact IDs.
    return hashlib.sha256(canonical_bytes({'namespace':ns,'identity':identity})).hexdigest()


def validate_ids(ids,groups):
    if (not ids or len(ids)!=len(groups) or len(set(ids))!=len(ids) or
        any(type(i) is not str or not i.strip() for i in [*ids,*groups])):
        raise ValueError('Invalid/duplicate treatment/group identities')


def assignments(ids,groups,k,ns,grouped):
    validate_ids(ids,groups)
    if type(k) is not int or k<2: raise ValueError('Invalid fold count')
    units=groups if grouped else ids
    counts=Counter(units)
    if len(counts)<k: raise ValueError('Insufficient splitting units')
    ordered=sorted(counts,key=lambda u:((-counts[u],rank_key(ns,u),u) if grouped else (rank_key(ns,u),u)))
    result={};row_load=[0]*k;group_load=[0]*k
    for number,u in enumerate(ordered):
        fold=min(range(k),key=lambda j:(row_load[j],group_load[j],j)) if grouped else number%k
        result[u]=fold;row_load[fold]+=counts[u];group_load[fold]+=1
    return [result[u] for u in units]


def partition(ids,groups,train,test):
    return {'train':list(train),'test':list(test),'train_ids':[ids[i] for i in train],
            'test_ids':[ids[i] for i in test],
            'stats':{'train_rows':len(train),'test_rows':len(test),'train_groups':len({groups[i] for i in train}),
                     'test_groups':len({groups[i] for i in test}),
                     'group_overlap':len({groups[i] for i in train}&{groups[i] for i in test})}}


def generate(dataset,ids,groups,level,dataset_hash,protocol_hash,*,destination=None):
    validate_ids(ids,groups);digest(dataset_hash);digest(protocol_hash)
    if level not in ('L1','L2','L3'): raise ValueError('Unknown level')
    base={'schema':1,'generator':VERSION,'seed':SEED,'dataset':dataset,'level':level,'ids':list(ids),'groups':list(groups),
          'dataset_hash':dataset_hash,'protocol_hash':protocol_hash,'ordered_rows_hash':ordered_identity(ids),
          'group_mapping_hash':fingerprint(list(zip(ids,groups))),'outer':[]}
    full=list(range(len(ids)))
    if level=='L3':
        if destination is None or destination['dataset']==dataset: raise ValueError('Distinct destination required')
        validate_ids(destination['ids'],destination['groups'])
        base['destination']={'dataset':destination['dataset'],'ids':list(destination['ids']),
            'ordered_rows_hash':ordered_identity(destination['ids']),'dataset_hash':destination['dataset_hash']}
        base['source_final']={'dataset':dataset,'indices':full,'ids':list(ids)}
        ns=namespace(dataset,level,'source');folds=assignments(ids,groups,3,ns,True)
        base['namespace']=ns
        base['tuning']=[partition(ids,groups,[i for i in full if folds[i]!=j],[i for i in full if folds[i]==j]) for j in range(3)]
    else:
        ns=namespace(dataset,level,'outer');folds=assignments(ids,groups,5,ns,level=='L2');base['namespace']=ns
        for j in range(5):
            tr=[i for i in full if folds[i]!=j];te=[i for i in full if folds[i]==j]
            outer=partition(ids,groups,tr,te);inner_ns=namespace(dataset,level,'inner',j)
            inner=assignments([ids[i] for i in tr],[groups[i] for i in tr],3,inner_ns,level=='L2')
            outer['inner_namespace']=inner_ns
            outer['inner']=[partition(ids,groups,[i for a,i in enumerate(tr) if inner[a]!=k],
                [i for a,i in enumerate(tr) if inner[a]==k]) for k in range(3)]
            base['outer'].append(outer)
    validate(base)
    return base


def validate(plan):
    ids,groups=plan['ids'],plan['groups'];validate_ids(ids,groups);n=len(ids)
    level=plan['level'];grouped=level!='L1';full=set(range(n))
    if plan['schema']!=1 or plan['generator']!=VERSION or plan['seed']!=SEED or level not in ('L1','L2','L3'):
        raise ValueError('Incompatible split binding')
    if (plan['ordered_rows_hash']!=ordered_identity(ids) or plan['group_mapping_hash']!=fingerprint(list(zip(ids,groups)))):
        raise ValueError('Row/group fingerprint mismatch')
    digest(plan['dataset_hash']);digest(plan['protocol_hash'])
    def check(p,parent,outer=False):
        tr,te=p['train'],p['test']
        if any(type(i) is not int or i<0 or i>=n for i in [*tr,*te]): raise ValueError('Invalid index')
        if len(set(tr))!=len(tr) or len(set(te))!=len(te) or set(tr)&set(te) or set(tr)|set(te)!=parent:
            raise ValueError('Partition overlap/coverage')
        expected=partition(ids,groups,tr,te)
        if any(p.get(k)!=expected[k] for k in ['train_ids','test_ids','stats']): raise ValueError('Index/identity/stat mismatch')
        stats=expected['stats']
        if len(tr)<20 or len(te)<(5 if outer else 1): raise ValueError('Structural row gate')
        if grouped and (stats['group_overlap'] or stats['test_groups']<2): raise ValueError('Grouped leakage/structural gate')
        return te
    def deterministic(parts,parent,ns,k):
        indices=sorted(parent)
        assignment=assignments([ids[i] for i in indices],[groups[i] for i in indices],k,ns,grouped)
        for j,p in enumerate(parts):
            expected=[i for a,i in enumerate(indices) if assignment[a]==j]
            if p['test']!=expected:raise ValueError('Assignments do not match bound generator')
    if level=='L3':
        d=plan['destination'];require=set(plan['source_final']['indices'])
        if (d['dataset']==plan['dataset'] or not d['ids'] or len(set(d['ids']))!=len(d['ids']) or
            d['ordered_rows_hash']!=ordered_identity(d['ids']) or require!=full or
            plan['source_final']!={'dataset':plan['dataset'],'indices':list(range(n)),'ids':ids}):
            raise ValueError('Source/destination confusion')
        digest(d['dataset_hash'])
        if plan['namespace']!=namespace(plan['dataset'],level,'source') or len(plan['tuning'])!=3:
            raise ValueError('Invalid tuning namespace/count')
        seen=[i for p in plan['tuning'] for i in check(p,full)]
        deterministic(plan['tuning'],full,plan['namespace'],3)
    else:
        if len(plan['outer'])!=5 or plan['namespace']!=namespace(plan['dataset'],level,'outer'):
            raise ValueError('Outer namespace/count mismatch')
        seen=[]
        for j,p in enumerate(plan['outer']):
            seen.extend(check(p,full,True))
            if p['inner_namespace']!=namespace(plan['dataset'],level,'inner',j) or len(p['inner'])!=3:
                raise ValueError('Inner namespace/count mismatch')
            inner_seen=[i for inner in p['inner'] for i in check(inner,set(p['train']))]
            if sorted(inner_seen)!=sorted(p['train']): raise ValueError('Inner exact-once coverage')
            deterministic(p['inner'],set(p['train']),p['inner_namespace'],3)
        deterministic(plan['outer'],full,plan['namespace'],5)
    if sorted(seen)!=list(range(n)): raise ValueError('Outer/tuning exact-once coverage')
    return {'status':'PASS','planned_rows':n,'grouped':grouped,'fallback_used':False}
