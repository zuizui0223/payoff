#!/usr/bin/env python3
"""Compute identified annual pair-gap bounds from frozen Macro43 aggregate ZIP."""
import argparse, hashlib, json, math, zipfile
from pathlib import Path
SHA='1d0983d441c1eac8f1c621539ef71ac7cf091f6c6bf3a072c7f2aa89c1714630'
MEMBERS={'support.json':'5349146919835044684f42558e849afee92393906b61ee1362d45fb6d9d17cb9','results.json':'fd9c2f18d7b7adb4b52d6267b72cc44d319aefb47569ba75b83cffc9d1aaaec1','mean_annual_scores.json':'f5a83e013414d85173e9fb12263bae7f5dadd70c677393c83f05611057c28a80','trend_annual_scores.json':'e815ae8e7a30a8d8f2acb874f0f2dc397a5d6e9b0bd9ae2aafda1313070cccab'}
def digest(b):return hashlib.sha256(b).hexdigest()
def close(a,b):return math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9)
def bounds(h,ca,cb,va,vb,k):
    assert h>=0 and va>=0 and vb>=0
    if h==0:
        assert close(ca,0) and close(cb,0)
        d=0.;ra=math.sqrt(va);rb=math.sqrt(vb)
    else:
        d=(ca-cb)**2/h
        a=va-ca*ca/h;b=vb-cb*cb/h
        assert a>=-1e-9*max(1,va) and b>=-1e-9*max(1,vb)
        if k==2:
            assert close(a,0) and close(b,0);a=b=0.
        ra=math.sqrt(max(0,a));rb=math.sqrt(max(0,b))
    return d+(ra-rb)**2,d+(ra+rb)**2

def score(raw,support):
    out=[]
    for y,k in support:
        rr=[r for r in raw if r['year']==y];assert len(rr)==2
        a,b=[next(r for r in rr if r['species']==s) for s in ('Great Tit','Blue Tit')]
        assert a['k']==b['k']==k and close(a['baseline'],b['baseline'])
        h=a['baseline'];va=a['variance'];vb=b['variance'];ga=a['gain'];gb=b['gain']
        assert close(ga,2*a['cov']-va) and close(gb,2*b['cov']-vb)
        lo,hi=bounds(h,a['cov'],b['cov'],va,vb,k)
        out.append(dict(year=y,k=k,resource_var=h,gain_A=ga,gain_B=gb,gain_sum=ga+gb,pair_gap=[lo,hi],A_increment_gap=[lo-vb,hi-vb],B_increment_gap=[lo-va,hi-va],consensus_individual_gain=[(ga+gb)/2+lo/4,(ga+gb)/2+hi/4]))
    assert len(raw)==2*len(out)
    return out

def summarize(rows,weighted=False):
    keys=['gain_A','gain_B','gain_sum','pair_gap','A_increment_gap','B_increment_gap','consensus_individual_gain']
    def avg(rr,key):
        w=[r['k'] if weighted else 1 for r in rr];v=[r[key] for r in rr];n=sum(w)
        return [sum(x[j]*p for x,p in zip(v,w))/n for j in range(2)] if isinstance(v[0],list) else sum(x*p for x,p in zip(v,w))/n
    def vals(rr):return {k:avg(rr,k) for k in keys}
    result=vals(rows);result['loo']={}
    for key in keys:
        a=[avg([r for j,r in enumerate(rows) if j!=i],key) for i in range(len(rows))]
        result['loo'][key]=[min(v[0] for v in a),max(v[1] for v in a)] if isinstance(a[0],list) else [min(a),max(a)]
    result['loo_by_year']={str(r['year']):vals([v for j,v in enumerate(rows) if j!=i]) for i,r in enumerate(rows)}
    for sp in ('A','B'):
        g='gain_'+sp;p=sp+'_increment_gap'
        result[sp+'_joint_gain_gap_increase_years']=sum(r[g]>1e-9 and r[p][0]>1e-9 for r in rows)
        result[sp+'_positive_gain_years']=sum(r[g]>1e-9 for r in rows)
        result[sp+'_guaranteed_gap_increase_years']=sum(r[p][0]>1e-9 for r in rows)
    result['point_identified_years']=sum(close(*r['pair_gap']) for r in rows)
    return result

def tests():
    # Two sites: exact collinearity; three sites: residual directions yield sharp endpoints.
    assert all(close(a,b) for a,b in zip(bounds(1,2,-3,4,9,2),(25,25)))
    assert all(close(a,b) for a,b in zip(bounds(1,1,2,5,13,3),(2,26)))
    assert all(close(a,b) for a,b in zip(bounds(0,0,0,4,9,2),(1,25)))
    # Symmetric response: possible zero gap, but not forced without residual orientation.
    assert all(close(a,b) for a,b in zip(bounds(1,1,1,2,2,3),(0,4)))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('artifact',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();tests()
    assert digest(a.artifact.read_bytes())==SHA
    with zipfile.ZipFile(a.artifact) as z:
        assert z.testzip() is None and set(z.namelist())==set(MEMBERS)
        d={}
        for p,sha in MEMBERS.items():
            b=z.read(p);assert digest(b)==sha;d[p]=json.loads(b)
    s=d['support.json'];support=[(f['year'],len(f['sites'])) for f in s['folds']]
    assert s['status']=='PASS' and len(support)==19 and sum(k for y,k in support)==40 and sum(k==3 for y,k in support)==2
    out={'status':'COMPLETE_POSTHOC_AGGREGATE_IDENTIFICATION_BOUNDS','design_commit':'ab1049b1be7f5b1d2dfab6ea791d5f87e9a08e0e','source_zip_sha256':SHA,'source_members_sha256':MEMBERS,'years':19,'site_years':40,'all_three_years':2,'synthetic_checks':4,'results':{}}
    for mode in ('mean','trend'):
        r=score(d[mode+'_annual_scores.json'],support)
        out['results'][mode]={'year_equal':summarize(r),'site_year_equal':summarize(r,True),'annual':r}
    a.out.write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
