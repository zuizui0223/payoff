#!/usr/bin/env python3
"""Independent finite-type gradient solve, using no closed-form early policy."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,sys
from payoff_macro47_asymmetric_recourse import model,plans,REG

def solve(M,v):
    A=[list(row)+[rhs] for row,rhs in zip(M,v)];n=len(A)
    for i in range(n):
        j=next(j for j in range(i,n) if A[j][i]);A[i],A[j]=A[j],A[i]
        z=A[i][i];A[i]=[x/z for x in A[i]]
        for j in range(n):
            if j!=i:
                z=A[j][i];A[j]=[a-z*b for a,b in zip(A[j],A[i])]
    return [row[-1] for row in A]

def check(ca,cb,ka,kb,q,reg):
    states=[]
    for h in (-1,1):
        for a in ((0,) if reg=='none' else (-1,1)):
            for b in ((-1,1) if reg=='independent' else (a,) if reg=='shared' else (0,)):
                w=F(1,2)*(1 if a==0 else q if a==h else 1-q)*(1 if reg!='independent' else q if b==h else 1-q)
                states.append((h,a,b,w))
    types=sorted({(0,a) for h,a,b,w in states}|{(1,b) for h,a,b,w in states});n=len(types)
    da,db=1+ca+ka,1+cb+kb;D=da*db-ka*kb
    def loss(h,p,z):
        ya=(db*(h+ca*p)+ka*(h+cb*z))/D;yb=(kb*(h+ca*p)+da*(h+cb*z))/D
        return ((ya-h)**2+ka*(ya-yb)**2+ca*(ya-p)**2,(yb-h)**2+kb*(ya-yb)**2+cb*(yb-z)**2)
    def grad(x):
        pp=dict(zip(types,x));out=dict.fromkeys(types,F(0))
        for h,a,b,w in states:
            p,z=pp[0,a],pp[1,b]
            out[0,a]+=w*(loss(h,p+1,z)[0]-loss(h,p-1,z)[0])/4
            out[1,b]+=w*(loss(h,p,z+1)[1]-loss(h,p,z-1)[1])/4
        return [out[t] for t in types]
    g=grad([F(0)]*n);columns=[]
    for i in range(n):
        v=[F(j==i) for j in range(n)];columns.append([a-b for a,b in zip(grad(v),g)])
    M=list(zip(*columns));assert all(M[i][i]>0 for i in range(n))
    x=solve(M,[-v for v in g]);assert grad(x)==[0]*n
    t,u,_=plans(model(ca,cb,ka,kb),(2*q-1)**2,reg)
    assert x==[(t if i==0 else u)*(2*q-1)*s for i,s in types]

def main(path,previous):
    r=json.loads(Path(path).read_text());p=json.loads(Path(previous).read_text());old={(y['q'],y['c'],y['k']):y for y in p['rows']};n=0
    for y in r['rows']:
        if y['c_A']==y['c_B'] and y['k_A']==y['k_B']:
            v=old[y['q'],y['c_A'],y['k_A']];n+=1
            assert all(z==v['regimes'][g][k] for g,d in y['regimes'].items() for k,z in d.items())
    assert n==245
    cases=[('.2','5','1','1'),('5','.2','1','1'),('1','1','.1','5'),('1','1','5','.1'),('1','1','1','1'),('2','5','.1','5'),('1','20','5','5'),('20','20','0','20')]
    for c in cases:
        for q,g in product(map(F,('.55','.85','.95')),REG):check(*map(F,c),q,g)
    print('PASS: 245 symmetric cells exactly match Macro46; 96 independently solved equilibria')
if __name__=='__main__':main(*sys.argv[1:])
