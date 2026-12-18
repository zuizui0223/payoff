"""Published figure audit. Python 3.10+, standard library only."""
from math import lcm
from statistics import mean
import json
# Tanaka 2017 Fig 13 A,B upper/lower control and C,D paired interval bars.
def expand(freq):
    return [i for i,n in freq.items() for _ in range(n)]
same=({3:1,6:2,15:2,20:1,24:1,25:2,26:3,27:1,28:1,29:3,30:4,31:1,32:2,33:1,34:1,37:1,42:1,45:1,48:1,51:2},
{13:1,14:1,19:1,21:1,24:1,25:2,26:1,29:1,30:1,31:2,33:2,35:2,36:1,38:2,41:1,43:1,44:1,46:2,48:3,51:1},
{1:7,2:2,3:1,4:2,5:1,7:1})
apart=({1:1,6:1,10:1,11:1,13:3,14:3,15:1,16:1,17:1,19:2,20:1,28:1},
{20:1,26:3,28:1,29:2,30:1,31:1,32:2,33:1,36:1,38:1,40:1,46:3,49:1,52:1},
{1:13,2:1,3:1,4:1,5:1,7:2,8:1,9:1})

def compare(data,n):
    a,b,g=map(expand,data)
    assert (len(a),len(b),len(g))==n,(len(a),len(b),len(g))
    k=lcm(*n[:2])
    x,y=[sorted(z*(k//len(z))) for z in (a,b)]
    floor=mean((u-v)**2 for u,v in zip(x,y))
    independent=mean((u-v)**2 for u in a for v in b)
    observed=mean(i*i for i in g)
    # Each control time within one hour, each reported paired gap within one hour.
    worst_floor=mean(max(0,abs(u-v)-2)**2 for u,v in zip(x,y))
    worst_gap=mean((i+1)**2 for i in g)
    return dict(counts=n,mean_times=[mean(a),mean(b)],mean_gap=mean(g),
        independent=independent,minimum=floor,paired=observed,
        below_minimum_pct=100*(1-observed/floor),adverse_floor=worst_floor,
        adverse_paired=worst_gap,robust=worst_floor>worst_gap)
def stress(data,n):
    r=compare(data,n)
    margins=[]
    for j,row in enumerate(data):
        for t in row:
            d=[dict(s) for s in data]
            d[j][t]-=1
            sizes=list(n)
            sizes[j]-=1
            tmp=compare(d,tuple(sizes))
            margins.append(tmp['adverse_floor']-tmp['adverse_paired'])
    r['worst_margin_with_one_deletion_and_rounding']=min(margins)
    return r

if __name__=='__main__':
    # Sakamoto et al. 2019 Fig 7 B–D. Isolated controls and stimulated eggs.
    # For sample variance, averaging squared differences over all distinct pairs gives 2*s².
    playback=[dict(hours_before_control=h,control_s2=c,stim_s2=s,ratio=s/c,
                   all_pairs_difference_if_sample_variance=2*(s-c))
              for h,c,s in [(36,213.5,661.2),(11.5,213.5,80.3),(5,124.9,0.2)]]
    report=dict(same_day=stress(same,(32,28,14)),one_day_apart=stress(apart,(17,20,21)),playback=playback)
    print(json.dumps(report,indent=2))
