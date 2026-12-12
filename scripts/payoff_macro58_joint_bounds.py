#!/usr/bin/env python3
"""Sharp integer overlap bounds from published Bontekoe et al. (2023) margins."""
import json, sys
from fractions import Fraction as F
from pathlib import Path
from itertools import product

GROUPS = {
    'natural': dict(N=40, segment=36, low='1.0', median='3.0', high='23.8', destination=(0,16,7,17)),
    'control': dict(N=19, segment=17, low='1.2', median='3.1', high='9.1', destination=(0,10,2,7)),
    'delayed': dict(N=40, segment=15, low='1.2', median='1.2', high='5.1', destination=(17,15,0,8)),
}
THRESHOLDS = ('1.5','2.0','2.5')
SCENARIOS = ('unrestricted','common_exclusion','geographic_consistency')

# Exact feasibility of duration summaries in the closure of the reported
# rounding bands; the chosen thresholds do not touch any band or boundary.
# For a count k, constrain ordered observations 1..k <= t and others >= t.
# For even samples the median is the arithmetic mean of middle order stats.
def possible_fast(g, t):
    n=g['segment']; eps=F(1,20); low,med,high=map(lambda k:F(g[k]),('low','median','high'))
    possible=[]
    for k in range(n+1):
        lo=[low-eps]*n; hi=[high+eps]*n
        lo[-1]=max(lo[-1],high-eps); hi[0]=min(hi[0],low+eps)
        for i in range(n):
            if i<k: hi[i]=min(hi[i],t)
            else: lo[i]=max(lo[i],t)
        for i in range(1,n):lo[i]=max(lo[i],lo[i-1])
        for i in range(n-2,-1,-1):hi[i]=min(hi[i],hi[i+1])
        if any(a>b for a,b in zip(lo,hi)):continue
        ix=[n//2] if n%2 else [n//2-1,n//2]
        l=sum(lo[i] for i in ix)/len(ix); u=sum(hi[i] for i in ix)/len(ix)
        if l<=med+eps and u>=med-eps: possible.append(k)
    return possible

def allocations(total,caps):
    if len(caps)==1:
        if 0<=total<=caps[0]:yield (total,)
        return
    for a in range(max(0,total-sum(caps[1:])),min(total,caps[0])+1):
        for rest in allocations(total-a,caps[1:]):yield (a,)+rest

# Rows: documented fast, other documented complete, no documented complete.
# Cols: classified <=200, classified 200..3000, classified >3000, unknown.
def enumerate_tables(name,g,fast,scenario):
    cols=g['destination'];n=g['segment'];N=g['N'];assert sum(cols)==N
    for k in fast:
        for a in allocations(k,cols):
            rem=tuple(x-y for x,y in zip(cols,a))
            for b in allocations(n-k,rem):
                c=tuple(x-y for x,y in zip(rem,b));assert sum(c)==N-n
                if scenario!='unrestricted' and name=='delayed' and c[3]<7:continue
                if scenario=='geographic_consistency' and name in ('delayed','control') and a[0]+b[0]:continue
                yield a,b,c

def metrics(a,b,c):
    complete=tuple(x+y for x,y in zip(a,b)); k=sum(a)
    return {
        'documented_fast':(k,k),
        'fast_classified_nonfar':(a[0]+a[1],a[0]+a[1]),
        'fast_classified_migrant_nonfar':(a[1],a[1]),
        'fast_classified_far':(a[2],a[2]),
        'fast_unknown_destination':(a[3],a[3]),
        'fast_true_nonfar_given_unknown_either':(a[0]+a[1],a[0]+a[1]+a[3]),
        'complete_classified_nonfar':(complete[0]+complete[1],complete[0]+complete[1]),
        'complete_classified_migrant_nonfar':(complete[1],complete[1]),
        'complete_classified_far':(complete[2],complete[2]),
        'complete_unknown_destination':(complete[3],complete[3]),
        'complete_true_nonfar_given_unknown_either':(complete[0]+complete[1],complete[0]+complete[1]+complete[3]),
    }

def bounds(name,g,t,scenario):
    fast=possible_fast(g,t);out={};witness={};n=0
    for a,b,c in enumerate_tables(name,g,fast,scenario):
        n+=1
        for k,(lo,hi) in metrics(a,b,c).items():
            if k not in out:out[k]=[lo,hi];witness[k]=[[a,b,c],[a,b,c]]
            if lo<out[k][0]:out[k][0]=lo;witness[k][0]=[a,b,c]
            if hi>out[k][1]:out[k][1]=hi;witness[k][1]=[a,b,c]
    assert n and set(out)==set(witness)
    for k,(lo,hi) in out.items():
        assert metrics(*witness[k][0])[k][0]==lo and metrics(*witness[k][1])[k][1]==hi
    return dict(fast_counts_from_duration=fast,feasible_count_tables=n,bounds=out,endpoint_witnesses=witness)

def main(path):
    out=dict(status='COMPLETE_AGGREGATE_JOINT_BOUNDS_ONLY',paper='10.1098/rspb.2023.1268',groups=GROUPS,thresholds=THRESHOLDS,scenarios=SCENARIOS,results={},individual_rows=0,individual_fits=0)
    for t,sc in product(THRESHOLDS,SCENARIOS):
        groups={name:bounds(name,g,F(t),sc) for name,g in GROUPS.items()}
        # Across groups the feasible margin tables are independent, so interval differences are sharp.
        diffs={}
        for comp in ('control','natural'):
            diffs[comp]={}
            for k,(lo,hi) in groups['delayed']['bounds'].items():
                l,h=groups[comp]['bounds'][k];v=[F(lo,GROUPS['delayed']['N'])-F(h,GROUPS[comp]['N']),F(hi,GROUPS['delayed']['N'])-F(l,GROUPS[comp]['N'])]
                diffs[comp][k]=dict(exact=list(map(str,v)),decimal=list(map(float,v)))
        out['results'][t+'/'+sc]=dict(groups=groups,delayed_minus_comparator=diffs)
    # Sanity controls, independent Fréchet limits and source-exclusion arithmetic.
    for t in THRESHOLDS:
        for name,g in GROUPS.items():
            z=out['results'][t+'/unrestricted']['groups'][name];lo,hi=z['fast_counts_from_duration'][0],z['fast_counts_from_duration'][-1]
            nonfar=sum(g['destination'][:2]);N=g['N'];n=g['segment']
            assert z['bounds']['complete_classified_nonfar']==[max(0,n+nonfar-N),min(n,nonfar)]
            assert z['bounds']['fast_classified_nonfar']==[max(0,lo+nonfar-N),min(hi,nonfar)]
        d=out['results'][t+'/common_exclusion']['groups']['delayed']['bounds']
        assert d['complete_classified_nonfar']==[14,15] and d['fast_classified_nonfar']==[7,14]
        g=out['results'][t+'/geographic_consistency']['groups']['delayed']['bounds']
        assert g['fast_classified_migrant_nonfar']==[7,14] and g['complete_classified_migrant_nonfar']==[14,15]
    # Published delayed sample split; each year started with 20 tagged birds.
    y1=(F(14,20),F(17,20));y2=(F(1,20),F(6,20));delta=(y1[0]-y2[1],y1[1]-y2[0]);assert delta==(F(2,5),F(4,5))
    out['year_bounds']=dict(y2019=list(map(float,y1)),y2020=list(map(float,y2)),difference=list(map(float,delta)))
    Path(path).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    for sc in SCENARIOS:
        x=out['results']['2.0/'+sc];print(sc)
        for n,g in x['groups'].items():print(n,g['fast_counts_from_duration'],g['feasible_count_tables'],g['bounds'])
        print('fast_nonfar_delayed_minus_control',x['delayed_minus_comparator']['control']['fast_classified_nonfar'])
    print('year',out['year_bounds'])

if __name__=='__main__':main(sys.argv[1])
