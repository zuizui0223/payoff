"""PAYOFF Macro02: coverage-first, matched directional forecast engine.
No original environmental outcomes are included. Default: audit support only.
"""
import argparse, csv, gzip, hashlib, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd

YEARS = np.arange(2001, 2025)
TEST = range(2017, 2025)
SPEED = (25, 100, 400)
DIR = ('N','E','S','W')
WINDOW = 30
MIN_TRAIN = 15
GRID_SHA = '1406cd6925cef1dc5a6419fc450903026508ffeaf4fe937f877d264f0c406686'
PAIR_SHA = '09134347d93edb7e4a23edf7a4861535843bf849b210f64291610704440a45b4'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def require(ok, msg):
    if not ok: raise ValueError('HOLD: '+msg)

def read_input(root, normalized):
    gpath=root/'land_grid.csv'; ppath=root/'geometry_pairs.csv'
    require(sha(gpath)==GRID_SHA and sha(ppath)==PAIR_SHA,'geometry changed')
    g=pd.read_csv(gpath); p=pd.read_csv(ppath)
    rec=json.loads((normalized/'coverage_receipt.json').read_text())
    require(rec['status']=='COVERAGE_VALIDATED_NOT_FORECASTED' and rec['mode']=='full','full coverage receipt required')
    require([a['year'] for a in rec['years']]==list(YEARS),'all 2001–2024 years required')
    ids=g.cell_id.tolist(); n=len(ids); H=np.full((n,len(YEARS)),np.nan)
    T=np.full((n,len(YEARS),182),np.nan); hashes={}
    for k,y in enumerate(YEARS):
        hp=normalized/f'target_{y}.csv'; tp=normalized/f'temperature_{y}.csv.gz'
        hashes[hp.name]=sha(hp); hashes[tp.name]=sha(tp)
        h=pd.read_csv(hp); t=pd.read_csv(tp)
        require(h.cell_id.is_unique and set(h.cell_id)==set(ids) and (h.year==y).all(),'target keys')
        h=h.set_index('cell_id').loc[ids]
        dates=pd.date_range(f'{y}-01-01',f'{y}-06-30').strftime('%Y-%m-%d').tolist()
        require(not t.duplicated(['cell_id','date']).any() and set(t.cell_id)==set(ids) and set(t.date)==set(dates) and len(t)==n*len(dates),'daily support')
        require(h.target_eligible.isin([True,False]).all() and (h.H_doy.notna()==h.target_eligible).all(),'target eligibility')
        require(h.H_doy.dropna().between(1,len(dates)).all(),'target DOY')
        require(t.valid_fraction.between(0,1).all() and not ((t.valid_fraction<.5)&t.temperature_c.notna()).any(),'temperature coverage')
        require(t.temperature_c.dropna().between(-100,70).all(),'temperature units')
        H[:,k]=h.H_doy.to_numpy(float)
        T[:,k,:len(dates)]=t.pivot(index='cell_id',columns='date',values='temperature_c').loc[ids,dates].to_numpy(float)
    return g,p,H,T,hashes

def mean_window(T, cell, cutoff):
    # 1-based ordinal days, cutoff included; no padding or imputation.
    if cutoff<WINDOW or cutoff>181: return np.full(T.shape[1],np.nan)
    a=T[cell,:,cutoff-WINDOW:cutoff]
    ok=np.isfinite(a).all(axis=1)
    return np.where(ok,np.sum(np.where(np.isfinite(a),a,0),axis=1)/WINDOW,np.nan)

def fit(X,y,x):
    mu=X.mean(axis=0); sd=X.std(axis=0)
    if (sd<=1e-10).any(): return None
    Z=np.c_[np.ones(len(y)),(X-mu)/sd]
    b,_,rank,_=np.linalg.lstsq(Z,y,rcond=None)
    if rank!=Z.shape[1]: return None
    return float(np.r_[1.,(x-mu)/sd]@b)

def fold(H,T,i,sources,dist,band,k,mode,score=False):
    past=(YEARS<=YEARS[k]-2)&np.isfinite(H[i]); n_prior=int(past.sum())
    row={'n_prior_target':n_prior,'n_train':0,'last_train_year':None,'status':'HOLD_PRIOR_TARGET'}
    if n_prior<MIN_TRAIN:return row,[]
    # Climatology uses only target labels through t-2, independent of current target and temperatures.
    med=float(np.median(H[i,past])); row['training_median_H']=med
    feature=[];cutoffs=[]
    for v in SPEED:
        for j,d in enumerate(DIR):
            distance=band if mode=='nominal' else dist[j]
            cutoff=math.floor(med)-math.ceil(distance/v)-1
            cutoffs.append(cutoff)
            feature.append(np.column_stack((YEARS,mean_window(T,i,cutoff),mean_window(T,sources[j],cutoff))))
    row['min_cutoff']=min(cutoffs);row['max_cutoff']=max(cutoffs)
    complete=np.logical_and.reduce([np.isfinite(x).all(axis=1) for x in feature])
    tr=past&complete
    row.update(n_train=int(tr.sum()),last_train_year=int(YEARS[tr].max()) if tr.any() else None,train_years=';'.join(map(str,YEARS[tr])))
    if not np.isfinite(H[i,k]):row['status']='HOLD_TARGET';return row,[]
    if not complete[k]:row['status']='HOLD_CUE_WINDOW';return row,[]
    if tr.sum()<MIN_TRAIN:row['status']='HOLD_COMMON_TRAIN';return row,[]
    # Fit-rank checks are covariate-only; no outcome-dependent model selection.
    for x in feature:
        a=x[tr]; sd=a.std(axis=0)
        if (sd<=1e-10).any() or np.linalg.matrix_rank(np.c_[np.ones(len(a)),(a-a.mean(axis=0))/sd])<4:
            row['status']='HOLD_RANK';return row,[]
    row['status']='ELIGIBLE_NOT_SCORED'
    if not score:return row,[]
    pred=[]
    for z,(v,d) in enumerate((v,d) for v in SPEED for d in DIR):
        x=feature[z]; y=H[i,tr]; a,b,c=[fit(x[tr,:j],y,x[k,:j]) for j in (1,2,3)]
        require(all(v is not None and np.isfinite(v) for v in (a,b,c)),'fit failed')
        h=float(H[i,k]); e0=(a-h)**2;e1=(b-h)**2;e2=(c-h)**2
        pred.append(dict(speed=v,direction=d,cutoff=cutoffs[z],H=h,calendar=a,local=b,local_remote=c,calendar_error=e0,local_error=e1,combined_error=e2,remote_gain=e1-e2,local_gain=e0-e1,pretarget=cutoffs[z]<h,planned_arrival_by_target=math.floor(med)<=h))
    return row,pred

def geometry(p,g):
    idx={v:i for i,v in enumerate(g.cell_id)}
    for (target,band),q in p[p.complete_quartet].groupby(['target_id','band_km'],sort=True):
        require(len(q)==4 and set(q.direction)==set(DIR),'quartet key')
        q=q.set_index('direction').loc[list(DIR)]
        yield target,int(band),idx[target],[idx[v] for v in q.source_id],q.distance_km.to_numpy(float)

def run(g,p,H,T,out,score=False):
    out.mkdir(parents=True,exist_ok=False)
    support=[]; count=0; matched_n=0; digest=hashlib.sha256()
    sums=defaultdict(lambda:np.zeros(6)); matched_sums=defaultdict(lambda:np.zeros(6))
    keys=['mode','band_km','speed','direction']
    metrics=['remote_gain','local_error','combined_error','pretarget','planned_arrival_by_target']
    def add(dest,r):
        dest[tuple(r[k] for k in keys)]+=np.array([1]+[r[k] for k in metrics],float)
    def write_summary(dest,path):
        cols=['n','remote_gain','mse_local','mse_combined','pretarget_fraction','planned_arrival_by_target_fraction']
        rows=[dict(zip(keys+cols, list(k)+[int(v[0])]+list(v[1:]/v[0]))) for k,v in sorted(dest.items())]
        pd.DataFrame(rows,columns=keys+cols).to_csv(path,index=False)
    f=gzip.open(out/'predictions.csv.gz','wt',newline='') if score else None
    writer=None
    try:
        for target,band,i,src,dist in geometry(p,g):
            for y in TEST:
                k=int(y-YEARS[0]); pair=[]
                for mode in ('nominal','actual'):
                    a,b=fold(H,T,i,src,dist,band,k,mode,score)
                    key=dict(target_id=target,band_km=band,year=y,mode=mode,block_x=int(g.iloc[i].block_x),block_y=int(g.iloc[i].block_y))
                    receipt={**key,**a};support.append(receipt)
                    digest.update((json.dumps(receipt,sort_keys=True,allow_nan=False)+'\n').encode())
                    for r in b:
                        r={**key,**r};pair.append(r);add(sums,r);count+=1
                        if writer is None:writer=csv.DictWriter(f,fieldnames=list(r));writer.writeheader()
                        writer.writerow(r)
                if len(pair)==24:
                    matched_n+=1
                    for r in pair:add(matched_sums,r)
    finally:
        if f is not None:f.close()
    s=pd.DataFrame(support);s.to_csv(out/'support.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    r={'status':'SCORED_DESCRIPTIVE_ONLY' if score else 'SUPPORT_ONLY_NO_SCORES','folds':len(s),'status_counts':s.groupby(['mode','status']).size().unstack(fill_value=0).to_dict(),'support_digest':digest.hexdigest(),'prediction_rows':count}
    if score:
        require(count>0,'no scored folds')
        write_summary(sums,out/'descriptive_scores.csv');write_summary(matched_sums,out/'matched_sensitivity_scores.csv')
        r['matched_target_band_years']=matched_n
    return r

def self_test():
    rng=np.random.default_rng(20261202); T=rng.normal(10,2,(5,24,182)); H=np.full((5,24),110.0)
    # Nondegenerate history; synthetic fixture for code only, not biological evidence.
    H[0]+=rng.normal(0,4,24); k=16; dist=np.array([490,510,470,540.]); sources=[1,2,3,4]
    a,b=fold(H,T,0,sources,dist,500,k,'nominal',True)
    assert a['status']=='ELIGIBLE_NOT_SCORED' and a['n_train']==15 and a['last_train_year']==2015 and len(b)==12
    assert len({r['cutoff'] for r in b if r['speed']==25})==1
    assert all(abs(r['remote_gain']-(r['local_error']-r['combined_error']))<1e-10 for r in b)
    h=H.copy();h[0,k:]+=1000; c,d=fold(h,T,0,sources,dist,500,k,'nominal',True)
    assert c['training_median_H']==a['training_median_H'] and c['train_years']==a['train_years']
    assert all(x['local_remote']==y['local_remote'] for x,y in zip(b,d))
    t=T.copy();t[:,k,a['max_cutoff']:]+=1000;t[:,k+1:]+=1000
    _,e=fold(H,t,0,sources,dist,500,k,'nominal',True)
    assert all(x['local_remote']==y['local_remote'] for x,y in zip(b,e))
    t=T.copy();t[4,k,:]=np.nan;c,d=fold(H,t,0,sources,dist,500,k,'nominal',True)
    assert c['status']=='HOLD_CUE_WINDOW' and not d
    t=T.copy();t[1,0,:]=np.nan;c,d=fold(H,t,0,sources,dist,500,k,'nominal',True)
    assert c['status']=='HOLD_COMMON_TRAIN' and not d and c['n_train']==14
    c,d=fold(H,T,0,sources,dist,500,k,'actual',True);assert len(d)==12
    assert len({r['cutoff'] for r in d if r['speed']==25})>1
    c,d=fold(H,T,0,sources,dist,500,k,'nominal',False);assert c['status']=='ELIGIBLE_NOT_SCORED' and not d
    assert fold(H,T,0,sources,dist,500,15,'nominal')[0]['status']=='HOLD_PRIOR_TARGET'
    assert np.isnan(mean_window(T,0,29)).all()
    return {'status':'SOFTWARE_FIXTURE_ONLY','checks':'past-label cutoff, shared support, future-outcome/cue invariance, rank and missingness, nominal/actual deadline, no-score default','real_environment_rows':0}

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path);p.add_argument('--normalized',type=Path);p.add_argument('--out',type=Path);p.add_argument('--self-test',action='store_true');p.add_argument('--score',action='store_true');p.add_argument('--approved-support',type=Path);a=p.parse_args()
    if a.self_test: print(json.dumps(self_test(),indent=2));return
    require(a.root and a.normalized and a.out,'root, normalized, out required')
    require(not a.out.exists(),'new output directory required')
    g,p,H,T,hashes=read_input(a.root,a.normalized)
    meta={'normalized_sha256':hashes,'geometry_sha256':[GRID_SHA,PAIR_SHA],'coverage_receipt_sha256':sha(a.normalized/'coverage_receipt.json'),'script_sha256':sha(__file__)}
    if a.score:
        require(a.approved_support is not None,'reviewed support receipt required before scoring')
        approved=json.loads(a.approved_support.read_text())
        require(approved['status']=='SUPPORT_ONLY_NO_SCORES' and all(approved.get(k)==v for k,v in meta.items()),'support receipt and inputs differ')
    r=run(g,p,H,T,a.out,a.score)
    if a.score:require(r['support_digest']==approved['support_digest'],'support changed; output not admitted')
    r.update(meta)
    (a.out/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='normalized_sha256'},indent=2))
if __name__=='__main__':main()
