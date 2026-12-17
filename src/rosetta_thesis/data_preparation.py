"""Independent Task02 preparation primitives; no fitted transformations or models."""
import csv
import gzip
import hashlib
from io import BytesIO
from pathlib import Path
import posixpath
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import numpy as np
import pandas as pd
from .fingerprints import canonical_bytes, fingerprint, ordered_identity


def xlsx_table(path, sheet):
    """Read literal cached worksheet values; reject formulas. No Excel execution."""
    ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with ZipFile(path) as z:
        book=ET.fromstring(z.read('xl/workbook.xml'))
        sheets={s.attrib['name']:s.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'] for s in book.findall('m:sheets/m:sheet',ns)}
        relations={r.attrib['Id']:r.attrib['Target'] for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        target=relations[sheets[sheet]]
        member=posixpath.normpath(target.lstrip('/') if target.startswith('/') else 'xl/'+target)
        if not member.startswith('xl/'):
            raise ValueError('Unsafe workbook member')
        shared=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            shared=[''.join(t.text or '' for t in s.findall('.//m:t',ns)) for s in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns)]
        rows=[]
        for row in ET.fromstring(z.read(member)).findall('m:sheetData/m:row',ns):
            cells={}
            for c in row:
                if c.find('m:f',ns) is not None: raise ValueError('Formula requires review')
                col=''.join(v for v in c.attrib['r'] if v.isalpha())
                v=c.find('m:v',ns)
                text=v.text if v is not None else ''.join(t.text or '' for t in c.findall('.//m:t',ns))
                cells[col]=shared[int(text)] if c.attrib.get('t')=='s' else text or ''
            rows.append(cells)
    def ordinal(c):
        n=0
        for letter in c: n=n*26+ord(letter)-64
        return n
    columns=sorted(set().union(*(r.keys() for r in rows)),key=ordinal)
    headers=[rows[0].get(c) or 'identity' for c in columns]
    if len(set(headers))!=len(headers): raise ValueError('Duplicate workbook headers')
    return pd.DataFrame([[r.get(c,'') for c in columns] for r in rows[1:]],columns=headers)


def require_ids(series):
    if any(type(v) is not str or not v.strip() for v in series):
        raise ValueError('Missing exact identities')


def raw_header(path):
    opener=gzip.open if str(path).endswith('.gz') else open
    with opener(path,'rt',encoding='utf-8-sig',newline='') as f:
        names=next(csv.reader(f))
    if len(names)!=len(set(names)) or any(not n for n in names):
        raise ValueError('Duplicate/blank raw headers before parser mangling')
    return names


def schema(names, modality):
    features=[n for n in names if n.startswith(('Cells_','Cytoplasm_','Nuclei_'))] if modality=='CP' else [n for n in names if n.endswith('_at')]
    if modality not in {'CP','GE'} or not features: raise ValueError('Invalid assay/schema')
    return features,[n for n in names if n not in features]


def qc_pass(table):
    ids=table['identity']; require_ids(ids)
    if ids.duplicated().any(): raise ValueError('Duplicate QC identities')
    a=pd.to_numeric(table.RepCor,errors='coerce').to_numpy(float)
    b=pd.to_numeric(table.Rand90Perc,errors='coerce').to_numpy(float)
    good=np.isfinite(a)&np.isfinite(b)&(a>b)
    return set(ids[good])-{'negcon'}


def cohort(cp_ids,ge_ids,cp_pass,ge_pass):
    cp,ge=set(cp_ids)-{'negcon'},set(ge_ids)-{'negcon'}
    keep=sorted(cp&ge&cp_pass&ge_pass)
    if not keep: raise ValueError('Empty matched QC cohort')
    return keep,{'cp_only':sorted(cp-ge),'ge_only':sorted(ge-cp),
                 'qc_not_profile_matched':sorted((cp_pass&ge_pass)-(cp&ge)),
                 'exact_overlap':len(cp&ge),'retained':keep}


def validate_metadata(meta,key,plate,well):
    for col in (key,plate,well): require_ids(meta[col])
    if meta.duplicated([plate,well]).any(): raise ValueError('Duplicate exact plate/well')
    controls=meta[key].eq('negcon')
    if not controls.equals(meta.pert_type.eq('control')) or not controls.equals(meta.control_type.eq('negcon')):
        raise ValueError('Unexpected control annotation')
    if not meta.pert_type.isin(['trt','control']).all(): raise ValueError('Unexpected perturbation type')


def unique_mapping(meta,key,value,ids):
    table=meta.loc[meta[key].isin(ids),[key,value]]
    require_ids(table[key]); require_ids(table[value])
    mapping=table.drop_duplicates()
    if mapping[key].duplicated().any() or set(mapping[key])!=set(ids):
        raise ValueError('Missing/conflicting treatment-group mapping')
    return mapping.set_index(key)[value].loc[ids]


def aggregate(values,ids,modality):
    a=values.astype('float64').copy()
    if modality=='CP': a=a.replace([np.inf,-np.inf],np.nan)
    elif modality!='GE' or not np.isfinite(a.to_numpy()).all():
        raise ValueError('GE nonfinite validity gate')
    a.index=pd.Index(ids,name='treatment_id')
    means=a.groupby(level=0,sort=True).mean()
    if np.isinf(means.to_numpy()).any(): raise ValueError('Aggregate overflow')
    return means,a.groupby(level=0).size()


def read_profile(path,modality,key,plate,well,wanted,chunksize=2000):
    names=raw_header(path); features,metadata=schema(names,modality)
    selected=[]; keys=[]; metas=[]; counts={'rows':0,'missing':0,'infinite':0,'max_abs_finite':0.0}
    dtype={**{c:str for c in metadata},**{c:'float64' for c in features}}
    for frame in pd.read_csv(path,dtype=dtype,keep_default_na=False,na_values={c:['','NaN','nan','NA'] for c in features},chunksize=chunksize):
        v=frame[features].to_numpy(); finite=np.isfinite(v)
        counts['rows']+=len(frame); counts['missing']+=int(np.isnan(v).sum()); counts['infinite']+=int(np.isinf(v).sum())
        counts['max_abs_finite']=max(counts['max_abs_finite'],float(np.max(np.where(finite,np.abs(v),0))))
        if modality=='GE' and not finite.all(): raise ValueError('GE raw nonfinite gate')
        metas.append(frame[metadata])
        mask=frame[key].isin(set(wanted)|{'negcon'})
        selected.append(frame.loc[mask,features]); keys.extend(frame.loc[mask,key])
    meta=pd.concat(metas,ignore_index=True);validate_metadata(meta,key,plate,well)
    means,reps=aggregate(pd.concat(selected,ignore_index=True),keys,modality)
    counts.update({'features':len(features),'metadata':metadata,'feature_names':features,
                   'control_wells':int(meta[key].eq('negcon').sum()),'duplicate_plate_well':0})
    return means,reps,meta,counts


def common_universe(a,b,expected):
    if len(set(a))!=len(a) or len(set(b))!=len(b): raise ValueError('Duplicate scientific names')
    result=sorted(set(a)&set(b))
    if len(result)!=expected: raise ValueError('Universe cardinality discrepancy')
    return result


def probe_mapping(table,probes,probe_column,symbol_column):
    selected=table.loc[table[probe_column].isin(probes),[probe_column,symbol_column]]
    require_ids(selected[probe_column]);require_ids(selected[symbol_column])
    if selected[probe_column].duplicated().any() or set(selected[probe_column])!=set(probes):
        raise ValueError('Missing/ambiguous probe mapping')
    return selected.set_index(probe_column)[symbol_column].loc[probes].to_dict()


def target_panels(probes,annotations):
    if len(probes)!=978 or len(set(probes))!=978: raise ValueError('Expected exact 978 eligible universe')
    universe=ordered_identity(sorted(probes)); rows=[]
    ranked=sorted(probes,key=lambda p:(hashlib.sha256(f'rosetta-thesis-target-v1|20261217|{p}'.encode()).hexdigest(),p))
    for rank,p in enumerate(ranked,1):
        memberships=['full_expansion']
        for name,lo,hi in [('smoke',1,2),('diagnostic',1,32),('locked_core',33,121),('robustness',33,64),('optional_comparator_null',33,36)]:
            if lo<=rank<=hi: memberships.append(name)
        rows.append({'probe_id':p,'rank':rank,'rank_key':hashlib.sha256(f'rosetta-thesis-target-v1|20261217|{p}'.encode()).hexdigest(),
            'memberships':memberships,'gene_annotation':annotations[p],'universe_fingerprint':universe,
            'ranking_protocol':'rosetta-thesis-target-v1','origin':'diagnostic' if rank<=32 else 'locked_core' if rank<=121 else 'remaining'})
    return rows


def matrix_fingerprint(frame):
    if not frame.index.is_unique or not frame.columns.is_unique: raise ValueError('Ambiguous matrix identities')
    values=frame.to_numpy(dtype='<f8',copy=True); values[np.isnan(values)]=np.nan
    return fingerprint({'schema':1,'rows':ordered_identity(frame.index.tolist()),'columns':ordered_identity(frame.columns.tolist()),
                        'shape':list(values.shape),'float64_le_sha256':hashlib.sha256(values.tobytes(order='C')).hexdigest()})


def parquet_bytes(frame):
    data=frame.to_parquet(index=True)
    restored=pd.read_parquet(BytesIO(data))
    pd.testing.assert_frame_equal(frame,restored,check_exact=True)
    if matrix_fingerprint(frame)!=matrix_fingerprint(restored): raise ValueError('Reread content mismatch')
    return data


def diagnostics(frame):
    a=frame.to_numpy(float); finite=np.isfinite(a); sd=frame.std(ddof=1)
    return {'shape':list(a.shape),'missing':int(np.isnan(a).sum()),'infinite':int(np.isinf(a).sum()),
        'finite_per_feature':finite.sum(0).tolist(),'zero_sd':int(sd.eq(0).sum()),'near_zero_sd_le_1e8':int(sd.le(1e-8).sum()),
        'all_missing_features':int((finite.sum(0)==0).sum()),'max_abs_finite':float(np.max(np.where(finite,np.abs(a),0))),
        'above_1e6':int((np.abs(a)>1e6).sum()),'above_1e12':int((np.abs(a)>1e12).sum())}


def compare_historical(new,old,atol=1e-10,rtol=1e-8):
    if set(new.index)!=set(old.index): raise ValueError('Historical cohort identities differ')
    columns=sorted(set(new.columns)&set(old.columns))
    if not columns: raise ValueError('No comparable features')
    a=new.loc[sorted(new.index),columns].to_numpy(float); b=old.loc[sorted(new.index),columns].to_numpy(float)
    masks=np.isnan(a)!=np.isnan(b); finite=np.isfinite(a)&np.isfinite(b)
    diff=np.where(finite,np.abs(a-b),0); scale=np.maximum(np.abs(b),1e-300)
    good=np.isclose(a,b,atol=atol,rtol=rtol,equal_nan=True)
    return {'compared_shape':list(a.shape),'missing_mask_differences':int(masks.sum()),'exact_finite_cells':int(((a==b)&finite).sum()),
        'max_abs_difference':float(diff.max()),'max_relative_difference':float(np.max(diff/np.where(finite,scale,1))),
        'atol':atol,'rtol':rtol,'pass':bool(good.all()),'discrepant_rows':int((~good).any(1).sum()),'discrepant_columns':int((~good).any(0).sum())}
