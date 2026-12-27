"""Standard library, Python 3. Exact inference conditional on fixed margins."""
from math import log,sqrt,erfc,comb,exp
import json
from fractions import Fraction
# Schausberger and Hoffmann Fig. 1. Each row is [survived, cannibalized].
data={'absent':[[21,4],[13,12]],'present':[[24,4],[22,3]]} # 48,24 hours
def support(tab):
    (a,b),(c,d)=tab
    return {x:comb(a+b,x)*comb(c+d,a+c-x) for x in range(max(0,a-d),min(a+b,a+c)+1)}
def pexact(w,k):
    return float(Fraction(sum(v for v in w.values() if v<=w[k]),sum(w.values())))
def interval(w,k):
    # Equal-tailed exact inversion for noncentrality exp(b).
    def root(upper):
        lo,hi=-40,40
        for _ in range(100):
            b=(lo+hi)/2
            d={x:v*exp(b*(x-k)) for x,v in w.items()}
            tail=sum(v for x,v in d.items() if (x<=k if upper else x>=k))/sum(d.values())
            if (tail>.025 if upper else tail<.025):lo=b
            else:hi=b
        return exp(b)
    return [root(False),root(True)]
def calc(t):
    (a,b),(c,d)=t
    raw=(a,b,c,d)
    aa,bb,cc,dd=[i+.5 for i in raw]
    z=log(aa*dd/bb/cc)/sqrt(sum(1/(i+.5) for i in raw))
    w=support(t)
    assert sum(w.values())==comb(sum(raw),a+c)
    return dict(survival48=a/(a+b),survival24=c/(c+d),difference_pp=100*(a/(a+b)-c/(c+d)),
        raw_OR=a*d/(b*c),z_with_half=z,p_with_half=erfc(abs(z)/sqrt(2)),
        fisher_two_sided=pexact(w,a),conditional_CI95_OR=interval(w,a))
def interaction(d):
    u,v=d.values()
    a,b=map(support,(u,v))
    k=u[0][0]
    total=k+v[0][0]
    weights={x:c*b[total-x] for x,c in a.items() if total-x in b}
    return dict(fisher_style_two_sided=pexact(weights,k),exact_CI95_OR_ratio=interval(weights,k))
r={k:calc(v) for k,v in data.items()}
a,b=r.values()
assert [round(t['z_with_half'],3) for t in (a,b)]==[2.287,-.216]
assert [round(t['p_with_half'],3) for t in (a,b)]==[.022,.829]
it=interaction(data)
it.update(raw_OR_ratio=a['raw_OR']/b['raw_OR'],difference_in_differences_pp=a['difference_pp']-b['difference_pp'])
assert abs(it['fisher_style_two_sided']-interaction(dict(reversed(list(data.items()))))['fisher_style_two_sided'])<1e-10
# Willink et al. 2014 experiment 1. Differences on the published mortality scale.
frog=dict(early_mm=9.84,late_mm=12,relative_length_change_pct=100*(9.84/12-1),
          early_minus_late_mortality_reported_pct={'belostomatids':7.1,'aeshnids':-16.3})
# Experiment 2, reported survival differences at day 7. Threshold = gap / late survival.
# Unknown late survival is at most 1, so each gap is a necessary lower limit.
frog["day7_late_minus_early_pp"]={"belostomatids":53.5,"aeshnids":23.5,"libellulids":9.0}
frog["hypothetical_egg_mortality_needed_pct"]={}
for k,gap in frog["day7_late_minus_early_pp"].items():
    frog["hypothetical_egg_mortality_needed_pct"][k]={str(late):gap/late for late in (1,.9,.8)}
print(json.dumps(dict(mite_counts=data,mite=r,interaction=it,frog=frog),indent=2))
