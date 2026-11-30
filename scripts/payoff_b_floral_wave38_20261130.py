"""McCabe & Caruso, Borealis V1, doi:10.5683/SP3/OJYP9A (CC BY-NC).
Aggregate exploratory reanalysis; original-slot bounds conditional on zero yield.
"""
import argparse, hashlib, itertools, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import ttest_ind
SHA='bb65157775d64824ee00103afd349b93e23572c0e910ed92b4db1cc1e9023aba'
KEY=['treatment','Family','Plant_ID']

def load(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==SHA
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and len(z.namelist())==7
        hashes={n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()}
        a,b,l,m=[pd.read_csv(z.open(f)) for f in ['costs.csv','costs_no_replacements.csv','longevity.csv','biomass.csv']]
    assert [len(d) for d in (a,b,l,m)]==[150,124,94,50]
    assert not a.isna().any().any() and not b.isna().any().any()
    assert a['plant.id'].nunique()==76 and a['plant.id'].str.strip().nunique()==75
    assert (a.groupby(KEY)['poll.trt'].agg(lambda x:tuple(sorted(x)))==(1,5)).all()
    assert (b.groupby(KEY)['poll.trt'].agg(lambda x:tuple(sorted(x)))==(1,5)).all()
    assert not a.duplicated(KEY+['poll.trt']).any()
    assert not b.duplicated(KEY+['poll.trt']).any()
    assert len(b.merge(a,how='inner',validate='one_to_one'))==124
    a['label']=a['plant.id'].str.strip()
    assert a.groupby(KEY).label.nunique().eq(1).all()
    assert len(a[KEY+['label']].drop_duplicates())==a.label.nunique()==75
    p=a.pivot(index=KEY,columns='poll.trt',values='seeds').reset_index().rename(columns={1:'y1',5:'y5'})
    q=b[KEY].drop_duplicates().assign(kept=True)
    p=p.merge(q,on=KEY,how='left',validate='one_to_one');p['affected']=p.kept.isna();p=p.drop(columns='kept')
    assert len(p)==75 and p.groupby('treatment').affected.sum().to_dict()=={'d':9,'w':4}
    assert (a.seeds>=0).all() and (a.seeds%1==0).all()
    assert not l.duplicated(['family','plant','treatment']).any() and l.mean_long.isna().sum()==2
    assert set(l.treatment)=={'Dry','Wet'} and set(m.treatment)=={'d','w'}
    audit=dict(member_sha256=hashes,seed_rows=len(a),plants=len(p),families=int(p.Family.nunique()),no_replacement_plants=int((~p.affected).sum()),affected=p.groupby('treatment').affected.sum().to_dict(),zero_seed_rows=int((a.seeds==0).sum()),raw_labels=76,trimmed_labels=75,longevity_rows=len(l),longevity_missing=int(l.mean_long.isna().sum()),longevity_complete=l.groupby('treatment').mean_long.count().to_dict(),biomass_rows=len(m))
    return p,l,m,audit

def weights(families):
    rng=np.random.default_rng(20261130);n=len(families)
    return rng.multinomial(n,np.full(n,1/n),size=10000)

def interval(v):
    v=np.asarray(v);v=v[np.isfinite(v)]
    return dict(block95=np.quantile(v,[.025,.975]).tolist() if len(v) else None,valid_draws=len(v))

def seed_stats(p):
    fam=sorted(p.Family.unique());W=weights(fam);out={};bs={}
    for t in ['d','w']:
        a=p[p.treatment==t];g=a.groupby('Family').agg(n=('y1','size'),s1=('y1','sum'),s5=('y5','sum'),r=('affected','sum')).reindex(fam,fill_value=0)
        n=W@g.n.to_numpy();s1=W@g.s1.to_numpy();s5=W@g.s5.to_numpy();r=W@g.r.to_numpy()
        with np.errstate(divide='ignore',invalid='ignore'):
            v={'mean1':s1/n,'mean5':s5/n,'difference':(s5-s1)/n,'ratio':s5/s1,'affected_rate':r/n}
        point={'mean1':float(a.y1.mean()),'mean5':float(a.y5.mean()),'difference':float((a.y5-a.y1).mean()),'ratio':float(a.y5.sum()/a.y1.sum()),'affected_rate':float(a.affected.mean())}
        out[t]=dict(n=len(a),**{k:dict(estimate=point[k],**interval(v[k])) for k in v});bs[t]=v
    with np.errstate(divide='ignore',invalid='ignore'):
        out['interaction']={
            'additive':dict(estimate=out['d']['difference']['estimate']-out['w']['difference']['estimate'],**interval(bs['d']['difference']-bs['w']['difference'])),
            'ratio_of_ratios':dict(estimate=out['d']['ratio']['estimate']/out['w']['ratio']['estimate'],**interval(bs['d']['ratio']/bs['w']['ratio'])),
            'replacement_risk_difference':dict(estimate=out['d']['affected_rate']['estimate']-out['w']['affected_rate']['estimate'],**interval(bs['d']['affected_rate']-bs['w']['affected_rate']))}
    out['families']=len(fam);return out

def bounds(p):
    out={}
    for t in ['d','w']:
        a=p[p.treatment==t];u=a[~a.affected];v=a[a.affected];n=len(a)
        fixed=np.array([u.y1.sum(),u.y5.sum()]);y=v[['y1','y5']].to_numpy();states=np.array([(0,1),(1,0),(0,0)])
        totals=np.array([fixed+(y*states[list(s)]).sum(axis=0) for s in itertools.product(range(3),repeat=len(y))])
        assert np.all(totals[:,0]>0)
        lo=fixed/n;hi=(fixed+y.sum(axis=0))/n
        d=(totals[:,1]-totals[:,0])/n;r=totals[:,1]/totals[:,0]
        extrema=lambda x:[float(x.min()),float(x.max())]
        assert np.allclose(extrema(d),[lo[1]-hi[0],hi[1]-lo[0]])
        assert np.allclose(extrema(r),[lo[1]/hi[0],hi[1]/lo[0]])
        out[t]=dict(n=n,affected=len(v),assignments=len(totals),mean1=extrema(totals[:,0]/n),mean5=extrema(totals[:,1]/n),difference=extrema(d),ratio=extrema(r))
    a,b=out['d'],out['w'];out['interaction']={'additive':[a['difference'][0]-b['difference'][1],a['difference'][1]-b['difference'][0]],'ratio_of_ratios':[a['ratio'][0]/b['ratio'][1],a['ratio'][1]/b['ratio'][0]]}
    return out

def longevity(l):
    l=l.dropna(subset=['mean_long']);fam=sorted(l.family.unique());W=weights(fam);out={};bs={}
    for t in ['Dry','Wet']:
        a=l[l.treatment==t];g=a.groupby('family').mean_long.agg(['size','sum']).reindex(fam,fill_value=0)
        with np.errstate(divide='ignore',invalid='ignore'):v=(W@g['sum'].to_numpy())/(W@g['size'].to_numpy())
        out[t]=dict(n=len(a),mean=float(a.mean_long.mean()),**interval(v));bs[t]=v
    d,w=out['Dry']['mean'],out['Wet']['mean'];test=ttest_ind(l[l.treatment=='Dry'].mean_long,l[l.treatment=='Wet'].mean_long,equal_var=False)
    out['difference']=dict(estimate=d-w,**interval(bs['Dry']-bs['Wet']));out['ratio']=dict(estimate=d/w,**interval(bs['Dry']/bs['Wet']));out['welch_p']=float(test.pvalue);return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('zip',type=Path);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args();p,l,m,audit=load(args.zip)
    d=m[m.treatment=='d'].biomass;w=m[m.treatment=='w'].biomass
    result=dict(status='ORIGINAL_DATA_EXPLORATORY_CONDITIONAL_BOUNDS',source_doi='10.5683/SP3/OJYP9A',license='CC BY-NC 4.0',source_sha256=SHA,design_commit='6a0656b47f004148ea5fd6a7e69b49506cb1c340',audit=audit,full=seed_stats(p),no_replacements=seed_stats(p[~p.affected]),conditional_zero_original_bounds=bounds(p),longevity=longevity(l),biomass=dict(n_d=len(d),n_w=len(w),mean_d=float(d.mean()),mean_w=float(w.mean()),welch_p=float(ttest_ind(d,w,equal_var=False).pvalue)),original_assigned_total_seed_yield='NOT_IDENTIFIED',direct_wave31='NOT_IDENTIFIED',primary_theta='HOLD')
    args.out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
