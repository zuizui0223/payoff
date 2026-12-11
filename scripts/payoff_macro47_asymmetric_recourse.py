#!/usr/bin/env python3
"""Exact asymmetric two-stage timing game; synthetic inputs only."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,sys
C=tuple(map(F,('.05','.2','.5','1','2','5','20')))
K=tuple(map(F,('0','.1','.5','1','2','5','20')))
Q=tuple(map(F,('.55','.65','.75','.85','.95')))
REG=('none','unilateral','shared','independent')
MET=('mse_A','mse_B','gap','loss_A','loss_B','total_loss')
def model(ca,cb,ka,kb):
    da,db=1+ca+ka,1+cb+kb;D=da*db-ka*kb
    a,b,d,e=ca*db/D,ka*cb/D,kb*ca/D,cb*da/D
    assert da*a-ka*d==ca and da*b-ka*e==0 and db*d-kb*a==0 and db*e-kb*b==cb
    A=a*a+ka*(a-d)**2+ca*(a-1)**2
    B=a*b+ka*(a-d)*(b-e)+ca*(a-1)*b
    C_=b*b+ka*(b-e)**2+ca*b*b
    U=e*e+kb*(e-b)**2+cb*(e-1)**2
    V=d*e+kb*(d-a)*(e-b)+cb*d*(e-1)
    W=d*d+kb*(d-a)**2+cb*d*d
    r,s=-B/A,-V/U
    assert 0<=r<1 and 0<=s<1 and A>0 and U>0
    assert A==ca*(1-a)-ka*d*(a-d) and B==-ca*b-ka*d*(b-e)
    assert U==cb*(1-e)-kb*b*(e-b) and V==-cb*d-kb*b*(d-a)
    return a,b,d,e,A,B,C_,U,V,W,r,s

def plans(m,G,reg):
    r,s=m[-2:];t,u=1-r,1-s
    if reg=='none':return 0,0,0
    if reg=='unilateral':return t,0,0
    if reg=='shared':return 1,1,1
    return (t+r*G*u)/(1-r*s*G*G),(u+s*G*t)/(1-r*s*G*G),G

def score(m,G,reg):
    a,b,d,e,A,B,C_,U,V,W,r,s=m
    x,y,rho=plans(m,G,reg)
    if reg in ('shared','independent'):assert x==1-r+r*rho*y and y==1-s+s*rho*x
    E=1+G*(x*x-2*x);J=1+G*(y*y-2*y);X=1+G*(rho*x*y-x-y)
    def quad(a,b):return a*a*E+2*a*b*X+b*b*J
    la=A*E+2*B*X+C_*J;lb=W*E+2*V*X+U*J
    return dict(zip(MET,(quad(a,b),quad(d,e),quad(a-d,b-e),la,lb,la+lb)))

def audit(ca,cb,ka,kb,q,m,reg,result):
    a,b,d,e,A,B,C_,U,V,W,r,s=m;G=(2*q-1)**2;x,y,_=plans(m,G,reg)
    acc=dict.fromkeys(MET,F(0));grad={};mass=0
    for h in (-1,1):
        for sa in ((0,) if reg=='none' else (-1,1)):
            wa=F(1) if not sa else q if sa==h else 1-q
            for sb in ((-1,1) if reg=='independent' else (sa,) if reg=='shared' else (0,)):
                wb=(q if sb==h else 1-q) if reg=='independent' else F(1)
                w=wa*wb/2;mass+=w;p=x*(2*q-1)*sa;z=y*(2*q-1)*sb
                ea,eb=p-h,z-h;ya,yb=h+a*ea+b*eb,h+d*ea+e*eb
                assert ya-h+ka*(ya-yb)+ca*(ya-p)==yb-h+kb*(yb-ya)+cb*(yb-z)==0
                ma,mb,g=(ya-h)**2,(yb-h)**2,(ya-yb)**2
                la=ma+ka*g+ca*(ya-p)**2;lb=mb+kb*g+cb*(yb-z)**2
                assert la==A*ea*ea+2*B*ea*eb+C_*eb*eb and lb==W*ea*ea+2*V*ea*eb+U*eb*eb
                for i,v in zip(MET,(ma,mb,g,la,lb,la+lb)):acc[i]+=w*v
                for key,v in (((0,sa),ca*(p-ya)-ka*d*(ya-yb)),((1,sb),cb*(z-yb)-kb*b*(yb-ya))):grad[key]=grad.get(key,0)+w*v
    assert mass==1 and acc==result and all(v==0 for v in grad.values())

def main(path):
    counts={};examples=[];witness=None;maxpositive=None;rows=[];audited=0
    def tally(group,contrast,metric,val):
        key=group+'/'+contrast+'/'+metric;v=counts.setdefault(key,[0,0,0]);v[(val>0)-(val<0)+1]+=1
    for ca,cb,ka,kb in product(C,C,K,K):
        m=model(ca,cb,ka,kb);a,b,d,e,A,B,C_,U,V,W,r,s=m;t=1-r
        groups=['all','c_A_lt_B' if ca<cb else 'c_A_gt_B' if ca>cb else 'same_c','same_k' if ka==kb else 'unequal_k']
        if ka>0 and kb>0:groups+=['both_k_positive']
        if ca==cb and ka==kb:groups+=['symmetric']
        for q in Q:
            G=(2*q-1)**2;v={reg:score(m,G,reg) for reg in REG};n,j,sh,ind=[v[reg] for reg in REG]
            delta={key:j[key]-n[key] for key in MET}
            assert delta['loss_A']==-A*t*t*G
            assert delta['loss_B']==G*(W*t*t-2*(W+V)*t)
            assert delta['gap']==G*(a-d)*t*((a-d)*t-2*(a+b-d-e))
            assert delta['total_loss']==G*t*((W-A)*t-2*(W+V))
            assert delta['mse_A']<0 and delta['mse_B']<=0
            for tag,left,right in [('unilateral-none',j,n),('shared-unilateral',sh,j),('independent-shared',ind,sh),('independent-unilateral',ind,j)]:
                for key in MET:
                    for group in groups:tally(group,tag,key,left[key]-right[key])
            if q==F('.85') or ca==cb and ka==kb:
                for reg in REG:audit(ca,cb,ka,kb,q,m,reg,v[reg]);audited+=1
            if ca==cb and ka==kb:
                u=ca/(1+ca);vv=ca/(1+ca+2*ka);ee=ca*ca*ka*(ca+ka+1)/((1+ca)*(1+ca+2*ka)**2)
                assert A==u+ee and B==-ee and C_==ee and a+b==u and a-d==vv
            row=dict(q=float(q),c_A=float(ca),c_B=float(cb),k_A=float(ka),k_B=float(kb),regimes={reg:{key:float(val) for key,val in z.items()} for reg,z in v.items()})
            rows.append(row)
            if q==F('.85') and ((ka==kb==1 and (ca,cb) in [(F('.2'),F(5)),(F(5),F('.2'))]) or (ca==cb==1 and (ka,kb) in [(F('.1'),F(5)),(F(5),F('.1'))])):examples.append(row)
            if delta['total_loss']>0:
                if witness is None:witness=row
                if maxpositive is None or delta['total_loss']>maxpositive[0]:maxpositive=(delta['total_loss'],row)
    out=dict(status='COMPLETE_EXACT_SYNTHETIC_ASYMMETRIC_GAME',design_commit='4f3df69f463c96643902b1e23b26c62609fff1b2',cells=len(rows),equilibria=len(rows)*4,event_audited_equilibria=audited,sign_order=['negative','zero','positive'],counts=counts,examples=examples,first_positive_total_loss=witness,max_positive_total_loss=None if maxpositive is None else maxpositive[1],rows=rows)
    Path(path).write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('rows','counts')},indent=2))
    for group in ('all','same_c','same_k','both_k_positive','symmetric','c_A_lt_B','c_A_gt_B'):
        print(group,{k:counts[group+'/unilateral-none/'+k] for k in MET})
    for contrast in ('shared-unilateral','independent-shared','independent-unilateral'):
        print(contrast,{k:counts['all/'+contrast+'/'+k] for k in MET})
if __name__=='__main__':main(sys.argv[1])
