#!/usr/bin/env python3
"""Exact finite-space audit of the shared-bound bridge; no empirical data.
Use Fraction to verify algebra rather than a floating tolerance.
"""
from fractions import Fraction as F
from itertools import product
import json

def evaluate(atoms,b,c=None):
    # Each tuple is (mass, H, E[H|I], E[H|J]).
    old=F(0); new=F(0); gap=F(0); gap_before=F(0); gap_after=F(0); correction=F(0)
    for p,h,m,n in atoms:
        u,v=max(b,m),max(b,n)
        w=max(b if c is None else c,m)
        old+=p*(h-u)**2; new+=p*(h-v)**2
        gap+=p*(v-u)**2; correction+=2*p*(v-u)*(n-v)
        gap_before+=p*(u-w)**2; gap_after+=p*(v-w)**2
    assert old-new==gap+correction
    assert correction>=0
    return old-new,gap,gap_after-gap_before

def binary(q):
    # H=110/130, equally likely; posterior means for each cue use exact q.
    return [(F(1,2)*(q if st==cue else 1-q), F(120+10*st),
             F(120),F(120)+10*cue*(2*q-1)) for st,cue in product((-1,1),repeat=2)]

def nested_nonbinary():
    # Two initial groups with different priors. Each has two rich groups,
    # each rich group contains two possible target states.
    out=[]
    for i,p_i in [(0,F(2,5)),(1,F(3,5))]:
        rows=[]
        for j,p_j in [(0,F(1,3)),(1,F(2,3))]:
            v=[F(108+8*i+7*j), F(113+8*i+7*j)]
            n=(v[0]+3*v[1])/4
            rows.extend((p_j*w,h,n) for w,h in [(F(1,4),v[0]),(F(3,4),v[1])])
        m=sum(p*h for p,h,n in rows)
        out.extend((p_i*p,h,m,n) for p,h,n in rows)
    assert sum(p for p,h,m,n in out)==1
    return out

def main():
    shared=0; adjacent=0; unequal=0
    # 21 fixed cue precisions; 31 integer common lower bounds; separate nested multistate check.
    cases=[binary(F(1,2)+F(i,40)) for i in range(21)]+[nested_nonbinary()]
    for atoms in cases:
        last=None
        for b in map(F,range(105,136)):
            g,m,change=evaluate(atoms,b)
            assert change==m and 0<=m<=g
            # In the B-already-informed control, updating A removes exactly this gap.
            informed_before=sum(p*(max(b,m0)-max(b,n))**2 for p,h,m0,n in atoms)
            assert informed_before==m
            # Pointwise monotonicity of gap under relaxation.
            if last is not None:
                assert g<=last[0] and m<=last[1]
                for p,h,m0,n in atoms:
                    assert abs(max(b,m0)-max(b,n))<=abs(max(b-1,m0)-max(b-1,n))
                adjacent+=1
            last=(g,m);shared+=1
            prev=None
            for c in map(F,range(105,136)):
                _,_,change=evaluate(atoms,b,c)
                if c<=b: assert change>=m
                if prev is not None: assert change<=prev
                prev=change;unequal+=1
    tight=evaluate(binary(F(9,10)),F(125))
    relaxed=evaluate(binary(F(9,10)),F(110))
    other=evaluate(binary(F(9,10)),F(125),F(130))
    assert tight==(F(9,2),F(9,2),F(9,2))
    assert relaxed==(64,64,64)
    assert other==(F(9,2),F(9,2),F(-21,2))
    print(json.dumps(dict(status="PASS_EXACT_CONDITIONAL_BRIDGE",shared_bound_checks=shared,adjacent_relaxation_checks=adjacent,unequal_bound_checks=unequal,witness=dict(tight=[str(x) for x in tight],relaxed=[str(x) for x in relaxed],different_B=[str(x) for x in other]),new_empirical_fits=0,scope="Exact finite probability arithmetic; not a field validation or priority proof."),indent=2))
if __name__=="__main__":main()
