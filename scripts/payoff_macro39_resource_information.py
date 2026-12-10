"""Macro39: exact one-sided timing risk and deterministic numerical audit.

All numerical examples are synthetic; no physiological or cue parameters fitted.
"""
import csv
import json
import math
import random
import sys
from pathlib import Path


def loss(a, h, r):
    return max(h - a, 0.0)**2 + r * max(a - h, 0.0)**2


def gradient(a, h, r):
    return 2.0 * (r if a >= h else 1.0) * (a - h)


def prefer(h, w, r):
    """Unique minimizer of weighted asymmetric quadratic loss; zero weights allowed."""
    if sum(w) <= 0 or r <= 0:
        raise ValueError('positive posterior mass and loss ratio required')
    lo, hi = min(h), max(h)
    for _ in range(64):
        a = (lo + hi) / 2.0
        if sum(v * gradient(a, x, r) for x, v in zip(h, w)) < 0:
            lo = a
        else:
            hi = a
    return (lo + hi) / 2.0


def risk(h, p, signal, b, r):
    """Risk, chosen actions, and boundary derivative (unnormalized posterior sums)."""
    total, deriv, actions = 0.0, 0.0, []
    for j in range(len(signal[0])):
        w = [v * row[j] for v, row in zip(p, signal)]
        if sum(w) == 0:
            actions.append(None)
            continue
        a = max(b, prefer(h, w, r))
        actions.append(a)
        total += sum(v * loss(a, x, r) for x, v in zip(h, w))
        deriv += max(0.0, sum(v * gradient(b, x, r) for x, v in zip(h, w)))
    return total, actions, deriv


def binary(q):
    return [[q, 1-q], [1-q, q]]


def uninformative(n):
    return [[1.0] for _ in range(n)]


def closed_value(q, z, d=10.0):
    s = d * (2*q-1)
    return (max(s-z, 0)**2 + max(-s-z, 0)**2)/2 - max(-z, 0)**2


def closed_threshold(z, cost, d=10.0):
    """Threshold for strict V(q,z)>cost; None means even q=1 insufficient."""
    if cost < 0 or d <= 0:
        raise ValueError('invalid cost or spread')
    if closed_value(1.0, z, d) <= cost:
        return None
    if z >= 0:
        s = z + math.sqrt(2*cost)
    elif cost <= z*z:
        s = math.sqrt(cost)
    else:
        s = z + math.sqrt(2*(cost+z*z))
    return (1+s/d)/2


def readiness(t, ready, travel):
    return travel + max(t, ready)


def probability_vector(rng, n):
    x = [rng.expovariate(1) for _ in range(n)]
    return [v/sum(x) for v in x]


def garble(z, kernel):
    return [[sum(row[j]*kernel[j][k] for j in range(len(kernel)))
             for k in range(len(kernel[0]))] for row in z]


def audit(out):
    out.mkdir(parents=True, exist_ok=True)
    h, p, mu, d = [110., 130.], [.5, .5], 120., 10.
    rows, max_closed, max_grad = [], 0., 0.
    # All cells, not outcome-selected. Boundary relief and signal quality are independent.
    for r in [.25, 1., 4.]:
        for z in range(-10, 11):
            base, a0, _ = risk(h, p, uninformative(2), mu+z, r)
            for i in range(21):
                q = .5 + i/40
                rr, a, der = risk(h, p, binary(q), mu+z, r)
                assert rr <= base + 1e-10
                if r == 1:
                    max_closed = max(max_closed, abs((base-rr)-closed_value(q,z,d)))
                    assert abs(a[0]-max(mu+z,mu-d*(2*q-1))) < 1e-10
                    assert abs(a[1]-max(mu+z,mu+d*(2*q-1))) < 1e-10
                eps = 1e-4
                num = (risk(h,p,binary(q),mu+z+eps,r)[0]-risk(h,p,binary(q),mu+z-eps,r)[0])/(2*eps)
                max_grad = max(max_grad, abs(num-der))
                rows.append([r,z,q,base,rr,base-rr,a0[0],*a,der])
    assert max_closed < 1e-10 and max_grad < 1e-3
    with (out/'grid.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['late_early_ratio','bound_offset_days','q','no_cue_risk','cue_risk','cue_value','no_cue_action','early_cue_action','late_cue_action','bound_derivative']);w.writerows(rows)
    # Random finite experiments: the coarser signal is an actual garbling, not merely lower accuracy.
    rng=random.Random(20261210)
    min_blackwell, min_synergy, min_gradient_gap = math.inf, math.inf, math.inf
    strict, zero, min_margin = 0,0,math.inf
    for _ in range(256):
        h0=sorted(rng.uniform(80,160) for _ in range(4)); p0=probability_vector(rng,4)
        fine=[probability_vector(rng,5) for _ in h0]; kernel=[probability_vector(rng,3) for _ in range(5)]
        coarse=garble(fine,kernel); r=10**rng.uniform(-1,1)
        b1,b0=sorted([rng.uniform(65,175),rng.uniform(65,175)])
        lo0,_,g0=risk(h0,p0,coarse,b0,r); hi0,_,g1=risk(h0,p0,fine,b0,r)
        lo1,_,_=risk(h0,p0,coarse,b1,r); hi1,_,_=risk(h0,p0,fine,b1,r)
        sy=(hi0-hi1)-(lo0-lo1)
        min_blackwell=min(min_blackwell,lo0-hi0,lo1-hi1)
        min_synergy=min(min_synergy,sy);min_margin=min(min_margin,lo0-lo1,hi0-hi1)
        if sy>1e-9: strict+=1
        else: zero+=1
        # Derivative order at all 7 fixed points along the resource expansion.
        for j in range(7):
            b=b1+(b0-b1)*j/6
            c,_,gc=risk(h0,p0,coarse,b,r); f,_,gf=risk(h0,p0,fine,b,r)
            min_gradient_gap=min(min_gradient_gap,gf-gc)
            eps=1e-4
            num=(risk(h0,p0,fine,b+eps,r)[0]-risk(h0,p0,fine,b-eps,r)[0])/(2*eps)
            max_grad=max(max_grad,abs(num-gf))
    assert min(min_blackwell,min_synergy,min_gradient_gap,min_margin)>-1e-8
    assert max_grad<1e-3
    # Analytic threshold checks at pre-fixed offsets and costs, with exact ties assigned no use.
    threshold_rows=[]
    for z in [-10,-5,0,5,10]:
        for cost in [0.,1.,9.,25.,50.]:
            qstar=closed_threshold(z,cost,d)
            if qstar is None:
                assert closed_value(1,z,d)<=cost+1e-10
            else:
                assert abs(closed_value(qstar,z,d)-cost)<1e-10
                assert closed_value((qstar+1)/2,z,d)>cost
            threshold_rows.append({'bound_offset':z,'cue_cost':cost,'strict_threshold_q':qstar})
    # Fixed 2x2 contrast (the cue improvement is from q=.6 to .9, with no extra acquisition cost).
    witness=[]
    for z in [5,-10]:
        for q in [.6,.9]:
            rr,a,_=risk(h,p,binary(q),mu+z,1.)
            witness.append({'bound':mu+z,'q':q,'risk':rr,'actions':a,'value':closed_value(q,z,d)})
    interaction=(witness[1]['risk']-witness[3]['risk'])-(witness[0]['risk']-witness[2]['risk'])
    assert abs(interaction-55.5)<1e-10
    # Resource accumulation example. Before readiness, b stays fixed; no direct costs in this witness.
    ready_rows=[]; n_plateau=0
    for ready in [0,4,8,12]:
        times=list(range(17)); bounds=[readiness(t,ready,4.) for t in times]
        vals=[risk([12.,22.],p,binary(.5+.5*(1-math.exp(-.15*t))),b,1.)[0] for t,b in zip(times,bounds)]
        for t in range(ready):
            assert bounds[t]==bounds[t+1] and vals[t+1]<=vals[t]+1e-10
            n_plateau+=1
        k=min(range(len(vals)),key=vals.__getitem__)
        ready_rows.append({'ready_day':ready,'earliest_arrival_at_start':bounds[0],'grid_minimizer_day':times[k],'minimum_risk':vals[k]})
    # Nonconvex menu: adding an intermediate hedge can reduce value of perfect information.
    menus=[[[0,4],[4,0]],[[0,4],[4,0],[.5,.5]]]
    menu_values=[min(sum(a)/2 for a in m)-sum(min(a[i] for a in m)/2 for i in range(2)) for m in menus]
    assert menu_values==[2.,.5]
    summary={'scope':'SYNTHETIC_THEORY_CHECK_ONLY','grid_rows':len(rows),'symmetric_closed_form_cells':441,
             'random_experiments':256,'random_gradient_order_checks':256*7,'strict_interactions':strict,'zero_interactions_tolerance':zero,
             'min_blackwell_gain':min_blackwell,'min_resource_information_interaction':min_synergy,
             'min_gradient_gap':min_gradient_gap,'min_resource_relaxation_gain':min_margin,
             'max_closed_form_error':max_closed,'max_derivative_fd_error':max_grad,'witness':witness,'interaction':interaction,
             'threshold_rows':threshold_rows,'readiness_examples':ready_rows,'readiness_plateau_checks':n_plateau,
             'nonconvex_menu_information_values':menu_values,'empirical_parameters_fitted':0}
    raw=json.dumps(summary,indent=2,sort_keys=True,allow_nan=False)+'\n'
    (out/'results.json').write_text(raw,encoding='utf-8');print(raw,end='')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
