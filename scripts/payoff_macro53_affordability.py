#!/usr/bin/env python3
"""Exact fee intervals for Macro52's finite private observation-day game."""
from itertools import product
from pathlib import Path
import json,sys
import numpy as np
DESIGN='24d9999cb260cfca46adcb6339b5a0008442b014'
P=list((m,1,a,b) for m,a,b in product(range(2),range(2,5),range(2,5)))+list((m,2,a,b) for m,a,b in product(range(2),range(3,5),range(3,5)))
DAY=np.array([p[1]-1 for p in P]); D=80000; U=2*D; INF=10**18
COST=list(product((25,100,300),(25,100,300),(25,100,400),(25,100,400),(0,50,200,800),(0,50,200,800)))
CENTER=(26,300,25,400,50,800); Q=(18,19,20)

def moment(qd,qw,t):
    p=np.array(P); m=p[:,0]; day=p[:,1]; q=np.where(day==1,np.where(m==0,18 if t else 15,15),np.where(m==0,qd,qw))
    M=np.zeros((26,26,2,7),dtype=np.int64); E=np.zeros((26,26,2),dtype=np.int64); mass=np.zeros((26,26),dtype=np.int64)
    for h,x,y in product((2,4),range(2),range(2)):
        u=np.where(x==int(h==4),q,20-q); v=np.where(y==int(h==4),q,20-q); w=u[:,None]*v[None,:]; a=p[:,x+2]; b=p[:,y+2]; mass+=w
        for j,z,o in ((0,a[:,None],b[None,:]),(1,b[None,:],a[:,None])):
            md=m[:,None] if j==0 else m[None,:]; d=day[:,None] if j==0 else day[None,:]; e=w*(z-h)**2
            E[:,:,j]+=e; M[:,:,j,0]+=100*e+25*w*np.where(md==0,0,np.where(d==2,2,1+(z==4)))
            M[:,:,j,1+j]+=w*np.where(md==0,z-2,0); M[:,:,j,3+j]+=w*((md==1)&(z==d+1)); M[:,:,j,5+j]+=w*(z-o)**2
    assert (mass==800).all(); return M,E

def matrix(m,c): return m[0]@np.array((1,*c),dtype=np.int64),m[1]

def direct(qd,qw,t,c):
    sa,sb,fa,fb,ka,kb=c; L=np.zeros((26,26,2),dtype=np.int64); E=np.zeros_like(L)
    def q(m,d):return ((18 if t else 15) if m==0 else 15) if d==1 else (qd if m==0 else qw)
    def pc(m,d,a,s,f):return (a-2)*s if m==0 else ((25+f,25,50)[a-2] if d==1 else 50+(f if a==3 else 0))
    for i,(m,d,a0,a1) in enumerate(P):
        for j,(n,e,b0,b1) in enumerate(P):
            for h,x,y in product((2,4),range(2),range(2)):
                a=(a0,a1)[x]; b=(b0,b1)[y]; u=q(m,d); v=q(n,e); w=(u if x==int(h==4) else 20-u)*(v if y==int(h==4) else 20-v)
                ea=(a-h)**2; eb=(b-h)**2; g=(a-b)**2
                E[i,j,0]+=w*ea; E[i,j,1]+=w*eb; L[i,j,0]+=w*(100*ea+ka*g+pc(m,d,a,sa,fa)); L[i,j,1]+=w*(100*eb+kb*g+pc(n,e,b,sb,fb))
    return L,E

def eq(L):
    a,b=L[:,:,0],L[:,:,1];return np.argwhere((a==a.min(0)[None,:])&(b==b.min(1)[:,None]))

def joint(a,e,b,f,aa,bb):return all(f[i,j,0]<e[u,v,0] and f[i,j,1]<e[u,v,1] and b[i,j].sum()>a[u,v].sum() for (u,v),(i,j) in product(aa,bb))

def records(L,E):
    # i,j,lower,upper,MSE_A,MSE_B,total before fee,number of late observations
    a,b=L[:,:,0],L[:,:,1]; a0=a[:18].min(0); a1=a[18:].min(0); b0=b[:,:18].min(1); b1=b[:,18:].min(1)
    ok=np.where(DAY[:,None]==0,a==a0[None,:],a==a1[None,:])&np.where(DAY[None,:]==0,b==b0[:,None],b==b1[:,None]); out=[]
    for i,j in np.argwhere(ok):
        i,j=int(i),int(j); x,y=int(a[i,j]),int(b[i,j]); lo,hi=0,INF
        if DAY[i]:hi=min(hi,2*(int(a0[j])-x))
        else:lo=max(lo,2*(x-int(a1[j])))
        if DAY[j]:hi=min(hi,2*(int(b0[i])-y))
        else:lo=max(lo,2*(y-int(b1[i])))
        if lo<=hi:out.append((i,j,lo,hi,int(E[i,j,0]),int(E[i,j,1]),x+y,int(DAY[i]+DAY[j])))
    assert out;return out

def bad(a,b,fee=True):
    z=[]
    for x,y in product(a,b):
        lo,hi=max(x[2],y[2]),min(x[3],y[3]);
        if lo>hi:continue
        if y[4]<x[4] and y[5]<x[5]:
            d=2*(y[6]-x[6]); s=y[7]-x[7] if fee else 0
            if s>0:assert (-d)%s==0;hi=min(hi,(-d)//s)
            elif s<0:assert (-d)%s==0;lo=max(lo,(-d)//s)
            elif d>0:continue
        if lo<=hi:z.append((lo,hi))
    out=[]
    for l,h in sorted(z):
        if out and l<=out[-1][1]:out[-1][1]=max(out[-1][1],h)
        else:out.append([l,h])
    return out

def contains(z,y2):return any(2*l<=y2 and (h==INF or y2<=2*h) for l,h in z)
def tail(z):return 0 if not z else (None if z[-1][1]==INF else z[-1][1])
def finite(x):return None if x==INF else x
def good(z):
    r=[]; start=0; inc=True
    for l,h in z:
        if l>start:r.append([start,l,inc])
        if h==INF:return r
        start=h;inc=False
    return r+[[start,None,inc]]

def summarize(a,b):
    z=bad(a,b);v=bad(a,b,False);last=max((r[3] for r in a+b if r[7]),default=-1);assert last<INF
    return dict(good=good(z),good_no_fee=good(v),eventual=tail(z),eventual_no_fee=tail(v),last_late=last,at_zero=not contains(z,0)),z,v

def audit(L,E,M,F,a,b,z,v):
    ends={0}
    for r in a+b:ends.add(r[2]);ends.update([r[3]] if r[3]!=INF else [])
    for l,h in z+v:ends.add(l);ends.update([h] if h!=INF else [])
    es=sorted(ends); points=sorted({2*x for x in es}|{x+y for x,y in zip(es,es[1:])}|{2*(es[-1]+U)})
    for y2 in points:
        A=L*4;B=M*4
        for X in (A,B):X[:,:,0]+=DAY[:,None]*y2;X[:,:,1]+=DAY[None,:]*y2
        aa,bb=eq(A),eq(B);assert len(aa) and len(bb)
        assert joint(A,E,B,F,aa,bb)==(not contains(z,y2)); assert joint(L,E,M,F,aa,bb)==(not contains(v,y2))
        for rs,ee in ((a,aa),(b,bb)):assert {(r[0],r[1]) for r in rs if 2*r[2]<=y2 and (r[3]==INF or y2<=2*r[3])}==set(map(tuple,ee))
    return len(points)

def outcomes(L,E,ij):return {tuple(map(int,(*E[i,j],*L[i,j]))) for i,j in ij}
def project(i):m,d,a,b=P[i];return P.index((m,1,a,b))

def main(path):
    mm={(d,w,t):moment(d,w,t) for d,w,t in product(Q,Q,(False,True))};control=[moment(18 if t else 15,15,t) for t in (False,True)]
    original=[];robust=0;rec=[c for c in COST if c[4] and c[5]];controls=0
    for c in COST:
        a,b=[matrix(m,c) for m in control];l,e=a[0][:18,:18],a[1][:18,:18];m,f=b[0][:18,:18],b[1][:18,:18];x,y=eq(l),eq(m);j=joint(l,e,m,f,x,y);robust+=j
        if c[4] and c[5]:
            if j:original.append(c)
            for (L,E),(R,S) in zip((a,b),((l,e),(m,f))):
                ij=eq(L);rr=eq(R);assert outcomes(L,E,ij)==outcomes(R,S,rr);assert {(project(i),project(j)) for i,j in ij}==set(map(tuple,rr));controls+=1
    assert robust==150 and len(original)==6 and controls==1458
    rows=[];primary=[];stats={};audits=0;checks=0
    for d,w in product(Q,Q):
        ss=dict(n=0,zero=0,any=0,eventual=0,temporary_only=0,disjoint=0,any_no_fee=0,eventual_no_fee=0,restored_before_last_late=0,original=[])
        for c in rec+[CENTER]:
            L,E=matrix(mm[d,w,False],c);M,F=matrix(mm[d,w,True],c);a,b=records(L,E),records(M,F);s,z,v=summarize(a,b)
            row=dict(q2=[d,w],costs=c,**s)
            if c!=CENTER:
                ss['n']+=1;ss['zero']+=s['at_zero'];ss['any']+=bool(s['good']);ss['eventual']+=s['eventual'] is not None;ss['temporary_only']+=bool(s['good']) and s['eventual'] is None;ss['disjoint']+=len(s['good'])>1;ss['any_no_fee']+=bool(s['good_no_fee']);ss['eventual_no_fee']+=s['eventual_no_fee'] is not None;ss['restored_before_last_late']+=s['eventual'] is not None and s['eventual']<s['last_late'];rows.append(row)
            if c in original or c==CENTER:
                assert s['eventual'] is not None and not s['at_zero'];primary.append(dict(**row,profiles_base=[[*r[:3],finite(r[3]),*r[4:]] for r in a],profiles_treat=[[*r[:3],finite(r[3]),*r[4:]] for r in b]))
                if c in original:ss['original'].append([list(c),s['eventual'],s['last_late'],s['eventual_no_fee']])
            if c in (CENTER,original[0]):
                for t,l,e in ((False,L,E),(True,M,F)):
                    ll,ee=direct(d,w,t,c);assert np.array_equal(ll,l) and np.array_equal(ee,e);audits+=1
                checks+=audit(L,E,M,F,a,b,z,v)
        assert ss['n']==729 and ss['zero']==0 and ss['eventual']==6 and ss['eventual_no_fee']==6;stats[f'{d}-{w}']=ss
    out=dict(status='COMPLETE_EXACT_FEE_REGIONS',design_commit=DESIGN,fee_unit=U,loss_unit=D,mse_unit=800,interval_format='[lower,upper,includes_lower]; upper excluded; null=infinity',original_reciprocal=original,restricted_robust=robust,route_only_control_games=controls,independent_matrix_audits=audits,fee_boundary_and_interior_checks=checks,summary=stats,primary=primary,rows=rows)
    Path(path).write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
    print('PASS',len(rows),len(primary),controls,audits,checks)
    for k,v in stats.items():print(k,{k:x for k,x in v.items() if k!='original'},'original_thresholds',[(x[1]/U,x[2]/U,x[3]/U) for x in v['original']])
    for row in primary:
        if tuple(row['costs'])==CENTER:print('center',row['q2'],row['good'],row['good_no_fee'],row['last_late']/U)
if __name__=='__main__':main(sys.argv[1])
