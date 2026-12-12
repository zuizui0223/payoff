#!/usr/bin/env python3
"""Retrospective aggregate identification, Bontekoe et al. (2023), no raw data."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json, sys

DESIGN='2d2bdfd683046285047d06699ffd889eb51ad5ac'
# Results 3a/3b, Figure 1/2 captions, and Methods; samples not linked.
G={'natural':dict(N=40,n=23,migrant=23,far=7,segment=36,median=F('3.0'),survived=13),
   'control':dict(N=19,n=12,migrant=12,far=2,segment=17,median=F('3.1'),survived=6),
   'delayed':dict(N=40,n=32,migrant=15,far=0,segment=15,median=F('1.2'),survived=23)}

def emit(x):
    if isinstance(x,F):return {'exact':str(x),'decimal':float(x)}
    if isinstance(x,dict):return {k:emit(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [emit(v) for v in x]
    return x

def bounds(g,k):return F(g[k],g['N']), F(g[k]+g['N']-g['n'],g['N'])

def contrast(a,b,k):
    ax,ay=bounds(a,k);bx,by=bounds(b,k)
    values=[]
    for i,j in product(range(a['N']-a['n']+1),range(b['N']-b['n']+1)):
        d=F(a[k]+i,a['N'])-F(b[k]+j,b['N'])
        values.append((i,j,d))
    assert min(v[2] for v in values)==ax-by and max(v[2] for v in values)==ay-bx
    # Smallest additional successes in delayed group when comparator missing successes=0.
    # Values can exceed the actual number of unknowns: report infeasibility explicitly.
    need_ge=next(i for i in range(a['N']+1) if F(a[k]+i,a['N'])>=bx)
    need_gt=next(i for i in range(a['N']+1) if F(a[k]+i,a['N'])>bx) if bx<1 else None
    return dict(lower=ax-by,upper=ay-bx,counts=dict(negative=sum(v<0 for i,j,v in values),zero=sum(v==0 for i,j,v in values),positive=sum(v>0 for i,j,v in values)),
        completion_grid=[dict(delayed_missing_successes=i,comparator_missing_successes=j,difference=v) for i,j,v in values],
        minimum_delayed_unknown_successes_for_nonnegative_at_comparator_zero=need_ge,
        minimum_delayed_unknown_successes_for_positive_at_comparator_zero=need_gt,
        delayed_unknown_count=a['N']-a['n'],
        nonnegative_feasible=need_ge<=a['N']-a['n'],positive_feasible=need_gt is not None and need_gt<=a['N']-a['n'])

def main(path):
    for g in G.values():assert 0<=g['far']<=g['migrant']<=g['n']<=g['N'] and g['segment']<=g['N'] and g['survived']<=g['N']
    results={k:{name:bounds(g,k) for name,g in G.items()} for k in ('migrant','far')}
    comp={k:{name:contrast(G['delayed'],G[name],k) for name in ('control','natural')} for k in results}
    a=G['delayed'];other={}
    for name,b in G.items():
        other[name]=dict(classified_migration_fraction=F(b['migrant'],b['n']),classified_far_fraction=F(b['far'],b['n']),documented_segment_coverage=F(b['segment'],b['N']),conditional_segment_median_days=b['median'],first_year_survival=F(b['survived'],b['N']))
    diff={name:dict(conditional_median_duration_relative_change=a['median']/G[name]['median']-1,documented_segment_coverage_difference=other['delayed']['documented_segment_coverage']-other[name]['documented_segment_coverage'],first_year_survival_difference=other['delayed']['first_year_survival']-other[name]['first_year_survival']) for name in ('control','natural')}
    assert comp['migrant']['control']['upper']==F(-43,760)
    assert comp['migrant']['natural']['upper']==0
    assert comp['far']['control']['lower']==F(-9,19) and comp['far']['control']['upper']==F(9,95)
    assert comp['far']['natural']['lower']==F(-3,5) and comp['far']['natural']['upper']==F(1,40)
    out=dict(status='COMPLETE_PUBLISHED_AGGREGATE_ONLY',design_commit=DESIGN,doi='10.1098/rspb.2023.1268',source_counts=G,full_tagged_cohort_bounds=results,delayed_minus_comparator=comp,distinct_descriptive_endpoints=other,descriptive_contrasts=diff,delayed_classified_by_year={'2019':F(14,17),'2020':F(1,15)},raw_rows=0,individual_fits=0,limits='Unlinked published samples; all unclassified outcomes allowed either value, no causal effect, no measured optimal endpoint or observed cue.')
    Path(path).write_text(json.dumps(emit(out),sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps(emit({'bounds':results,'contrasts':{k:{n:{p:v for p,v in z.items() if p!='completion_grid'} for n,z in d.items()} for k,d in comp.items()},'descriptive':other,'difference':diff}),indent=2))
if __name__=='__main__':main(sys.argv[1])
