#!/usr/bin/env python3
"""Exact rational two-stage seasonal timing game; no fitted data."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json, sys

REGIMES=('none','unilateral','shared','independent')

def states(q,regime):
    for h in (-1,1):
        if regime=='none': yield h,0,0,F(1,2);continue
        for s in (-1,1):
            w=F(1,2)*(q if s==h else 1-q)
            if regime=='unilateral':yield h,s,0,w
            elif regime=='shared':yield h,s,s,w
            else:
                for t in (-1,1):yield h,s,t,w*(q if t==h else 1-q)

def late(h,p,r,c,k):
    z=1+c+k;det=z*z-k*k
    return ((z*(h+c*p)+k*(h+c*r))/det,(z*(h+c*r)+k*(h+c*p))/det)

def solve(M,v):
    A=[list(row)+[rhs] for row,rhs in zip(M,v)];n=len(A)
    for i in range(n):
        j=next(j for j in range(i,n) if A[j][i]);A[i],A[j]=A[j],A[i]
        z=A[i][i];A[i]=[x/z for x in A[i]]
        for j in range(n):
            if j!=i:
                z=A[j][i];A[j]=[a-z*b for a,b in zip(A[j],A[i])]
    return [row[-1] for row in A]

def direct(q,c,k,regime):
    rows=list(states(q,regime));assert sum(w for _,_,_,w in rows)==1
    types=sorted({(0,s) for h,s,t,w in rows}|{(1,t) for h,s,t,w in rows});n=len(types)
    aa,bb=late(0,1,0,c,k)
    def gradient(x):
        plan=dict(zip(types,x));out={i:F(0) for i in types}
        for h,s,t,w in rows:
            i,j=(0,s),(1,t);p,r=plan[i],plan[j];a,b=late(h,p,r,c,k)
            for l,y,z,g in ((i,a,b,p),(j,b,a,r)):
                out[l]+=w*((y-h)*aa+k*(y-z)*(aa-bb)+c*(y-g)*(aa-1))
        return [out[i] for i in types]
    b=gradient([F(0)]*n);columns=[]
    for i in range(n):
        x=[F(j==i) for j in range(n)];columns.append([a-z for a,z in zip(gradient(x),b)])
    M=list(zip(*columns));assert all(M[i][i]>0 for i in range(n))
    x=solve(M,[-v for v in b]);assert gradient(x)==[0]*n
    return dict(zip(types,x))

def score(q,c,k,regime):
    u=c/(1+c);v=c/(1+c+2*k);e=c*c*k*(c+k+1)/((1+c)*(1+c+2*k)**2)
    r=e/(u+e);t=1-r;G=(2*q-1)**2
    coeff={'none':0,'unilateral':t,'shared':1,'independent':t/(1-r*G)}[regime]
    plans=direct(q,c,k,regime)
    assert all(p==coeff*(2*q-1)*s for (i,s),p in plans.items())
    totals={j:F(0) for j in ('mse_A','mse_B','gap','correction_A','correction_B','loss_A','loss_B','total_loss')}
    for h,s,z,w in states(q,regime):
        p,rr=plans[0,s],plans[1,z];a,b=late(h,p,rr,c,k)
        assert a-h+k*(a-b)+c*(a-p)==b-h+k*(b-a)+c*(b-rr)==0
        assert a+b-2*h==u*(p+rr-2*h) and a-b==v*(p-rr)
        ma,mb,gg,ca,cb=(a-h)**2,(b-h)**2,(a-b)**2,c*(a-p)**2,c*(b-rr)**2
        la,lb=ma+k*gg+ca,mb+k*gg+cb
        assert la==u*(p-h)**2+e*(p-rr)**2 and lb==u*(rr-h)**2+e*(p-rr)**2
        for j,val in zip(totals,(ma,mb,gg,ca,cb,la,lb,la+lb)):totals[j]+=w*val
    if regime=='unilateral':
        assert totals['gap']==v*v*t*t*G
        assert u-totals['loss_A']==u*t*G and totals['loss_B']-u==e*t*t*G
        assert 2*u-totals['total_loss']==u*t*t*G
    if regime=='shared':assert totals['gap']==0 and totals['loss_A']==totals['loss_B']==u*(1-G)
    if regime=='independent':assert totals['gap']==2*v*v*coeff*coeff*G*(1-G)
    return totals

def main(path):
    rows=[];counts={}
    def tally(key,x):
        s='positive' if x>0 else 'negative' if x<0 else 'zero';d=counts.setdefault(key,dict(positive=0,negative=0,zero=0));d[s]+=1
    for q,c,k in product(map(F,('.55','.65','.75','.85','.95')),map(F,('.05','.2','.5','1','2','5','20')),map(F,('0','.1','.5','1','2','5','20'))):
        m={r:score(q,c,k,r) for r in REGIMES};n,a,b,i=[m[r] for r in REGIMES]
        for metric in a:
            for name,l,h in [('unilateral_minus_none',a,n),('shared_minus_unilateral',b,a),('independent_minus_shared',i,b),('independent_minus_unilateral',i,a)]:tally(name+'_'+metric,l[metric]-h[metric])
        rows.append(dict(q=float(q),c=float(c),k=float(k),regimes={r:{j:float(v) for j,v in d.items()} for r,d in m.items()}))
    example=next(r for r in rows if (r['q'],r['c'],r['k'])==(.85,1.,1.))
    out=dict(status='COMPLETE_EXACT_SYNTHETIC_GAME',grid_cells=len(rows),equilibria=len(rows)*4,all_stationarity_decomposition_and_formula_checks=True,sign_counts=counts,example=example,rows=rows)
    Path(path).write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
if __name__=='__main__':main(sys.argv[1])
