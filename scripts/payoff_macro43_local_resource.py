#!/usr/bin/env python3
"""Macro43: same-year site-specific resource alignment; original data loaded separately."""
import argparse,itertools,json,hashlib
from pathlib import Path
import numpy as np
from scripts.payoff_b_tit_pair_tracking_20261130 import prepare,load,SITES
from scripts.payoff_b_2023_filtered_descriptive_join import number

def write(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n")
def build(data):
    p,excluded=prepare(data)
    resource={}
    for r in data['resource']:
        s=str(r.get('AreaName') or '').strip(); y=number(r.get('Year')); h=number(r.get('MidDate'))
        if s in SITES and y is not None and h is not None and np.isfinite([y,h]).all():
            assert y==int(y) and (s,int(y)) not in resource
            resource[s,int(y)]=float(h)
    rows=[]
    for s in SITES:
        for y,a,b,na,nb in p[s]:
            h=resource[s,y]
            rows.append(dict(site=s,year=y,H=h,A=a+h,B=b+h,na=na,nb=nb))
    assert len(rows)==80 and sum(r['na']+r['nb'] for r in rows)==10346
    assert all(len(p[s])==n for s,n in zip(SITES,[41,20,19]))
    return rows,excluded

def support(rows):
    out=[]
    for y in sorted(set(r['year'] for r in rows)):
        test=[]
        for r in rows:
            if r['year']!=y:continue
            hist=[x for x in rows if x['site']==r['site'] and x['year']<y]
            if len(hist)>=8:test.append(dict(site=r['site'],train_years=[x['year'] for x in hist]))
        if len(test)>=2:out.append(dict(year=y,sites=test))
    n=sum(len(t['sites']) for t in out); sites=sorted(set(x['site'] for t in out for x in t['sites']))
    return dict(status='PASS' if len(out)>=12 and n>=25 and len(sites)==3 else 'HOLD_SUPPORT',
                years=len(out),site_years=n,sites=sites,all_three_years=sum(len(t['sites'])==3 for t in out),folds=out)

def reference(hist,y,mode):
    z=np.array([[r[k] for k in ('H','A','B')] for r in hist],float)
    if mode=='mean':return z.mean(axis=0)
    t=np.array([r['year'] for r in hist],float)
    X=np.column_stack([np.ones(len(t)),t-t.mean()])
    assert np.linalg.matrix_rank(X)==2
    return np.array([1,y-t.mean()])@np.linalg.lstsq(X,z,rcond=None)[0]

def score(rows,folds,mode):
    out=[]
    for fold in folds:
        y=fold['year']; d=[]
        for s in fold['sites']:
            site=s['site']; hist=[x for x in rows if x['site']==site and x['year']<y]
            assert [x['year'] for x in hist]==s['train_years']
            actual=next(x for x in rows if x['site']==site and x['year']==y)
            a=np.array([actual[k] for k in ('H','A','B')])
            ref=reference(hist,y,mode)
            # Check against nontraining changes in entire source without reusing test outcomes.
            alt=[{**r,**{k:r[k]+10000 for k in ('H','A','B')}} if r['year']>=y else r for r in rows]
            hist2=[x for x in alt if x['site']==site and x['year']<y]
            assert np.array_equal(ref,reference(hist2,y,mode))
            d.append(a-ref)
        z=np.stack(d); c=z-z.mean(axis=0); h=c[:,0]
        assert np.max(np.abs(c.mean(axis=0)))<1e-10
        base=float(np.mean(h*h))
        for j,sp in [(1,'Great Tit'),(2,'Blue Tit')]:
            x=c[:,j]; loss=float(np.mean((x-h)**2)); v=float(np.mean(x*x)); cov=float(np.mean(x*h)); gain=base-loss
            common=float((z[:,j].mean()-z[:,0].mean())**2)
            full_actual=float(np.mean((z[:,j]-z[:,0])**2))
            full_ref=float(np.mean((z[:,j].mean()-z[:,0])**2))
            perm=float(np.mean([np.mean((x-h[list(p)])**2) for p in itertools.permutations(range(len(h)))]))
            assert abs(gain-(2*cov-v))<1e-9 and abs(full_ref-full_actual-gain)<1e-9
            assert abs(full_actual-(common+loss))<1e-9 and abs(full_ref-(common+base))<1e-9
            assert abs(perm-base-v)<1e-9
            out.append(dict(year=y,k=len(h),species=sp,baseline=base,actual=loss,gain=gain,cov=cov,variance=v,
                specificity=perm-loss,common_loss=common,full_ref=full_ref,full_actual=full_actual))
    return out

def summarize(rows,weighted=False):
    ans={}
    for sp in ['Great Tit','Blue Tit']:
        rr=[r for r in rows if r['species']==sp]
        if not rr:continue
        w=np.array([r['k'] if weighted else 1 for r in rr],float)
        def avg(k):return float(np.average([r[k] for r in rr],weights=w))
        vals={k:avg(k) for k in ['baseline','actual','gain','cov','variance','specificity','common_loss','full_ref','full_actual']}
        vals.update(n_years=len(rr),site_years=sum(r['k'] for r in rr),
            beta_local=vals['cov']/vals['baseline'] if vals['baseline'] else None,
            relative_gain=vals['gain']/vals['baseline'] if vals['baseline'] else None,
            full_relative_gain=vals['gain']/vals['full_ref'] if vals['full_ref'] else None,
            positive_years=sum(r['gain']>0 for r in rr),negative_years=sum(r['gain']<0 for r in rr))
        loo=[float(np.average([r['gain'] for j,r in enumerate(rr) if j!=i],weights=np.delete(w,i))) for i in range(len(rr))] if len(rr)>1 else []
        vals['loo_range']=[min(loo),max(loo)] if loo else None
        ans[sp]=vals
    if len(ans)==2:
        rr1=[r for r in rows if r['species']=='Great Tit'];rr2=[r for r in rows if r['species']=='Blue Tit']
        assert [r['year'] for r in rr1]==[r['year'] for r in rr2]
        v=np.array([a['gain']-b['gain'] for a,b in zip(rr1,rr2)])
        w=np.array([r['k'] if weighted else 1 for r in rr1],float)
        ans['paired_GT_minus_BT']={'mean':float(np.average(v,weights=w)),'positive_years':int((v>0).sum()),'negative_years':int((v<0).sum())}
    return ans

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--source-json',type=Path);a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    # CI uses exact historical source loader. Optional offline JSON produced by same loader.
    data=json.loads(a.source_json.read_text()) if a.source_json else load()
    rows,ex=build(data);s=support(rows)
    s.update(original_rows=len(rows),broods=sum(r['na']+r['nb'] for r in rows),excluded_counts=ex)
    write(a.out/'support.json',s)
    if s['status']!='PASS':
        write(a.out/'results.json',{'status':'HOLD_SUPPORT','effects_fitted':0});return
    res={'status':'COMPLETE_DESCRIPTIVE_SPATIAL_ALIGNMENT','support_sha256':hashlib.sha256((a.out/'support.json').read_bytes()).hexdigest(),
         'scope':'Retrospective same-year spatial alignment relative to historical offsets; no causal or forecast claim'}
    for mode in ['mean','trend']:
        r=score(rows,s['folds'],mode)
        res[mode]={'year_equal':summarize(r),'site_year_equal':summarize(r,True),'all_three_years':summarize([x for x in r if x['k']==3])}
        # Aggregate scores only: no original dates or individual records.
        write(a.out/f'{mode}_annual_scores.json',r)
    write(a.out/'results.json',res)
    print(json.dumps(res,indent=2,allow_nan=False))

if __name__=='__main__':main()
