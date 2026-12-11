#!/usr/bin/env python3
"""Exact two-stage seasonal game with private late cues and hidden plans."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv,gzip,io,json,sys
from payoff_macro47_asymmetric_recourse import C,K,MET,model,score
Q=tuple(map(F,('.55','.85','.95'))); ELL=tuple(map(F,('.5','.8','1'))); REG=('N','D','E')
DESIGN='7c3d210fd2b6c01bef26b74f5b88dbff120eac5e'
EXAMPLES=[('2','5','.1','5'),('1','20','5','5'),('.2','5','1','1'),('5','.2','1','1')]
AUDIT_CASES=EXAMPLES+[('1','1','1','1'),('20','20','0','20'),('1','1','0','0'),('5','.05','20','.1')]

def events(q,la,lb,g):
    rows=[];mass=[{},{}];first=[{},{}]
    for h,s,z,w in product((-1,1),(0,) if g=='N' else (-1,1),(-1,1),(-1,1)):
        p=F(1,2)*(1 if not s else q if s==h else 1-q)*(la if z==h else 1-la)*(lb if w==h else 1-lb)
        if not p:continue
        rows.append((h,s,z,w,p))
        for i,key in enumerate(((s,z),w)):
            mass[i][key]=mass[i].get(key,0)+p;first[i][key]=first[i].get(key,0)+p*h
    assert sum(r[4] for r in rows)==1
    return [(h,s,z,w,p,first[0][s,z]/mass[0][s,z],first[1][w]/mass[1][w]) for h,s,z,w,p in rows]

def moments(q,la,lb,g):
    rr=events(q,la,lb,g);va=sum(p*a*a for h,s,z,w,p,a,b in rr);vb=sum(p*b*b for h,s,z,w,p,a,b in rr)
    G=(2*q-1)**2 if g!='N' else F(0)
    assert va==sum(p*h*a for h,s,z,w,p,a,b in rr) and vb==sum(p*h*b for h,s,z,w,p,a,b in rr)
    assert sum(p*a*(2*q-1)*s for h,s,z,w,p,a,b in rr)==G
    assert sum(p*a*b for h,s,z,w,p,a,b in rr)==va*vb
    return va,vb,G

def hidden(ca,cb,ka,kb,v,g):
    va,vb,G=v;Da=1+ca+ka;Db=1+cb+kb
    ra=(va+(ca*G/(1+ka) if g=='E' else 0))/Da;rb=vb/Db;den=1-ka*kb*ra*rb;assert den>0
    ta=ra*(1+ka*rb)/den;tb=rb*(1+kb*ra)/den
    t=(1+ka*tb)/(1+ka) if g=='E' else F(0)
    a=(1+ka*tb)/Da;b=ca*t/Da;d=(1+kb*ta)/Db
    assert ta==a*va+b*G and tb==d*vb and 0<=ta<=1 and 0<=tb<=1 and 0<=t<=1
    xa=a*a*va+(2*a*b+b*b)*G;xb=d*d*vb;cross=ta*tb
    ma=1-2*ta+xa;mb=1-2*tb+xb;gap=xa+xb-2*cross
    caa=ca*(xa-t*t*G);cbb=cb*xb;assert min(ma,mb,gap,caa,cbb)>=0
    A=ma+ka*gap+caa;B=mb+kb*gap+cbb
    return dict(zip(MET,(ma,mb,gap,A,B,A+B))), (t,a,b,d)

def solve(M,v):
    A=[list(row)+[rhs] for row,rhs in zip(M,v)];n=len(A)
    for i in range(n):
        j=next(j for j in range(i,n) if A[j][i]);A[i],A[j]=A[j],A[i]
        z=A[i][i];A[i]=[x/z for x in A[i]]
        for j in range(n):
            if j!=i:
                z=A[j][i];A[j]=[a-z*b for a,b in zip(A[j],A[i])]
    return [row[-1] for row in A]

def audit(ca,cb,ka,kb,q,la,lb,g,expected,coef):
    # Independent finite-type linear system: early and late FOCs.
    rr=events(q,la,lb,g)
    def keys(s,z,w):return (('pA',s if g=='E' else 0),('pB',0),('yA',s,z),('yB',w))
    types=sorted(set(k for h,s,z,w,p,a,b in rr for k in keys(s,z,w)));idx={k:i for i,k in enumerate(types)}
    M=[[F(0) for _ in types] for _ in types];rhs=[F(0) for _ in types]
    for h,s,z,w,p,ma,mb in rr:
        ia,ib,ja,jb=map(idx.get,keys(s,z,w))
        for i,j in ((ia,ja),(ib,jb)):M[i][i]+=p;M[i][j]-=p
        for i,j,k,c,u in ((ja,jb,ka,ca,ia),(jb,ja,kb,cb,ib)):
            M[i][i]+=p*(1+c+k);M[i][j]-=p*k;M[i][u]-=p*c;rhs[i]+=p*h
    x=solve(M,rhs);assert all(sum(a*b for a,b in zip(r,x))==z for r,z in zip(M,rhs))
    t,a,b,d=coef;acc=dict.fromkeys(MET,F(0))
    for h,s,z,w,p,ma,mb in rr:
        pa,pb,ya,yb=[x[idx[k]] for k in keys(s,z,w)]
        assert pa==t*(2*q-1)*s and pb==0 and ya==a*ma+b*(2*q-1)*s and yb==d*mb
        m1,m2,gap=(ya-h)**2,(yb-h)**2,(ya-yb)**2
        L1=m1+ka*gap+ca*(ya-pa)**2;L2=m2+kb*gap+cb*(yb-pb)**2
        for k,v in zip(MET,(m1,m2,gap,L1,L2,L1+L2)):acc[k]+=p*v
    assert acc==expected

def main(prefix):
    mm={(q,la,lb,g):moments(q,la,lb,g) for q,la,lb,g in product(Q,ELL,ELL,REG)}
    counts={};joint={};endpoints={};examples=[];witnesses={};ncell=0;checks=0
    def tally(d,key,val):d.setdefault(key,[0,0,0])[(val>0)-(val<0)+1]+=1
    def record(d,key,diff):
        v=d.setdefault(key,dict(n=0,sum_worse=0,both_mse_better_sum_worse=0,private_gain_sum_worse=0,own_loss_worse=0));v['n']+=1
        v['sum_worse']+=diff['total_loss']>0;v['both_mse_better_sum_worse']+=diff['mse_A']<0 and diff['mse_B']<0 and diff['total_loss']>0
        v['private_gain_sum_worse']+=diff['loss_A']<0 and diff['total_loss']>0;v['own_loss_worse']+=diff['loss_A']>0
    ex=[tuple(map(F,c)) for c in EXAMPLES];ac=[tuple(map(F,c)) for c in AUDIT_CASES]
    def payload(q,la,lb,ca,cb,ka,kb,rr):return dict(q=float(q),ell_A=float(la),ell_B=float(lb),c_A=float(ca),c_B=float(cb),k_A=float(ka),k_B=float(kb),regimes={g:{k:float(z) for k,z in v.items()} for g,v in rr.items()})
    with open(prefix+'.csv.gz','wb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as gz,io.TextIOWrapper(gz,encoding='utf8',newline='') as h:
        w=csv.writer(h,lineterminator='\n');w.writerow(['q','ell_A','ell_B','c_A','c_B','k_A','k_B']+[g+'_'+k for g in REG for k in MET])
        for ca,cb,ka,kb in product(C,C,K,K):
            groups=['all','same_c' if ca==cb else 'unequal_c','same_k' if ka==kb else 'unequal_k']
            if ca==cb and ka==kb:groups.append('symmetric')
            if ka>0 and kb>0:groups.append('both_k_positive')
            if ca<cb:groups.append('c_A_lt_B')
            if ca>cb:groups.append('c_A_gt_B')
            for q,la,lb in product(Q,ELL,ELL):
                rr={};coef={}
                for g in REG:rr[g],coef[g]=hidden(ca,cb,ka,kb,mm[q,la,lb,g],g)
                if ka==kb==0:assert all(rr['E'][k]==rr['D'][k] for k in ('mse_B','loss_B'))
                if lb==F(1,2):assert rr['N']['mse_B']==rr['D']['mse_B']==rr['E']['mse_B']==1
                if la==lb==1:
                    G=(2*q-1)**2;pub=model(ca,cb,ka,kb);old=score(pub,G,'unilateral');base=score(pub,G,'none');assert rr['N']==rr['D']==base
                    for k in MET:
                        a=old[k]-base[k];b=rr['E'][k]-rr['D'][k];tally(endpoints,'public_plan/'+k,a);tally(endpoints,'hidden_plan/'+k,b)
                        v=endpoints.setdefault('sign_switch/'+k,[0,0,0]);v[0]+=a<0<b;v[1]+=a>0>b;v[2]+=(a==0)!=(b==0)
                for tag,left,right in [('E-D','E','D'),('D-N','D','N'),('E-N','E','N')]:
                    diff={k:rr[left][k]-rr[right][k] for k in MET}
                    for group in groups:
                        for label in (f'{group}/{la}/{lb}/{tag}',f'{group}/all/{tag}'):
                            for k,z in diff.items():tally(counts,label+'/'+k,z)
                            record(joint,label,diff)
                    if tag=='E-D' and diff['mse_A']<0 and diff['mse_B']<0 and diff['total_loss']>0 and la<1 and lb<1 and ka>0 and kb>0 and max(ca,cb,ka,kb)<=5:
                        if 'both_private_interior' not in witnesses or diff['total_loss']>witnesses['both_private_interior'][0]:witnesses['both_private_interior']=(diff['total_loss'],payload(q,la,lb,ca,cb,ka,kb,rr))
                    if tag=='E-D' and diff['mse_A']>0 and 'own_mse_worse' not in witnesses:witnesses['own_mse_worse']=(diff['mse_A'],payload(q,la,lb,ca,cb,ka,kb,rr))
                if (ca,cb,ka,kb) in ex and q==F('.85'):examples.append(payload(q,la,lb,ca,cb,ka,kb,rr))
                if (ca,cb,ka,kb) in ac:
                    for g in REG:audit(ca,cb,ka,kb,q,la,lb,g,rr[g],coef[g]);checks+=1
                w.writerow([float(v) for v in (q,la,lb,ca,cb,ka,kb)]+[float(rr[g][k]) for g in REG for k in MET]);ncell+=1
    result=dict(status='COMPLETE_EXACT_SYNTHETIC_PRIVATE_RECOURSE',design_commit=DESIGN,scenarios=ncell,regime_scores=ncell*3,independent_foc_audits=checks,sign_order=['negative','zero','positive'],counts=counts,joint=joint,perfect_observation_plan_control=endpoints,examples=examples,witnesses={k:v[1] for k,v in witnesses.items()})
    Path(prefix+'.json').write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print('PASS',ncell,ncell*3,checks)
    for la,lb in product(ELL,ELL):
        key=f'all/{la}/{lb}/E-D';print(key,joint[key],{k:counts[key+'/'+k] for k in MET})
    for tag in ('E-D','D-N','E-N'):
        key='all/all/'+tag;print(key,joint[key],{k:counts[key+'/'+k] for k in MET})
    print('perfect observation',endpoints);print('witnesses',json.dumps(result['witnesses'],indent=2))
if __name__=='__main__':main(sys.argv[1])
