#!/usr/bin/env python3
"""Exact partial late-information extension, using Macro47 cost model."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv,gzip,io,json,sys
from payoff_macro47_asymmetric_recourse import C,K,Q,MET,model,score
ELL=tuple(map(F,('.5','.65','.8','.95','1')))
REG=('N','D','E')
DESIGN='ee40ca3fa25b1e477ca228042c787d9922154a45'
EXAMPLES=[('2','5','.1','5'),('1','20','5','5'),('.2','5','1','1'),('5','.2','1','1')]

def events(q,l,g):
    rows=[];mass={};first={}
    for h,z,s in product((-1,1),(-1,1),(0,) if g=='N' else (-1,1)):
        w=F(1,2)*(l if z==h else 1-l)*(1 if not s else q if s==h else 1-q)
        if not w:continue
        rows.append((h,s,z,w));key=s,z
        mass[key]=mass.get(key,0)+w;first[key]=first.get(key,0)+w*h
    assert sum(mass.values())==1
    return [(h,s,z,w,first[s,z]/mass[s,z]) for h,s,z,w in rows]

def moment(q,l,g):
    rr=events(q,l,g);v=sum(w*m*m for h,s,z,w,m in rr)
    assert 0<=v<=1 and v==sum(w*h*m for h,s,z,w,m in rr)
    return v

def factors(m):
    a,b,d,e,A,B,C_,U,V,W,r,s=m;x,y=a+b,d+e;j=A+2*B+C_;k=W+2*V+U
    return dict(zip(MET,(1-x*x,1-y*y,-(x-y)**2,1-j,1-k,2-j-k)))

def solve(M,v):
    A=[list(row)+[rhs] for row,rhs in zip(M,v)];n=len(A)
    for i in range(n):
        j=next(j for j in range(i,n) if A[j][i]);A[i],A[j]=A[j],A[i]
        z=A[i][i];A[i]=[x/z for x in A[i]]
        for j in range(n):
            if j!=i:
                z=A[j][i];A[j]=[a-z*b for a,b in zip(A[j],A[i])]
    return [row[-1] for row in A]

def audit(ca,cb,ka,kb,q,l,g,expected):
    rr=events(q,l,g);types=sorted({(0,s if g=='E' else 0) for h,s,z,w,m in rr}|{(1,0)});n=len(types)
    da,db=1+ca+ka,1+cb+kb;D=da*db-ka*kb
    def outcome(h,m,p,r):
        a=(db*(m+ca*p)+ka*(m+cb*r))/D;b=(kb*(m+ca*p)+da*(m+cb*r))/D
        assert a-m+ka*(a-b)+ca*(a-p)==b-m+kb*(b-a)+cb*(b-r)==0
        ma,mb,j=(a-h)**2,(b-h)**2,(a-b)**2
        la=ma+ka*j+ca*(a-p)**2;lb=mb+kb*j+cb*(b-r)**2
        return ma,mb,j,la,lb,la+lb
    def grad(x):
        pp=dict(zip(types,x));out=dict.fromkeys(types,F(0))
        for h,s,z,w,m in rr:
            i,j=(0,s if g=='E' else 0),(1,0);p,r=pp[i],pp[j]
            out[i]+=w*(outcome(h,m,p+1,r)[3]-outcome(h,m,p-1,r)[3])/4
            out[j]+=w*(outcome(h,m,p,r+1)[4]-outcome(h,m,p,r-1)[4])/4
        return [out[t] for t in types]
    b=grad([F(0)]*n);cols=[]
    for i in range(n):
        v=[F(j==i) for j in range(n)];cols.append([a-z for a,z in zip(grad(v),b)])
    M=list(zip(*cols));assert all(M[i][i]>0 for i in range(n))
    x=solve(M,[-z for z in b]);assert grad(x)==[0]*n
    t=1-model(ca,cb,ka,kb)[-2]
    assert x==[t*(2*q-1)*s if i==0 and g=='E' else 0 for i,s in types]
    pp=dict(zip(types,x));acc=dict.fromkeys(MET,F(0))
    for h,s,z,w,m in rr:
        for k,v in zip(MET,outcome(h,m,pp[0,s if g=='E' else 0],pp[1,0])):acc[k]+=w*v
    assert acc==expected

def main(prefix,previous):
    old={(r['q'],r['c_A'],r['c_B'],r['k_A'],r['k_B']):r for r in json.loads(Path(previous).read_text())['rows']}
    moments={(q,l):(moment(q,l,'N'),moment(q,l,'D')) for q,l in product(Q,ELL)}
    counts={};joint={};coeff={k:[0,0,0] for k in MET};examples=[];posterior=[];audited=0;ncell=0;nmatch=0
    for (q,l),(v0,v1) in moments.items():
        assert v1>=v0 and (l!=1 or v0==v1==1)
        posterior.append(dict(q=float(q),ell=float(l),late_var_N=float(1-v0),late_var_D_E=float(1-v1)))
    def tally(d,key,val):d.setdefault(key,[0,0,0])[(val>0)-(val<0)+1]+=1
    def fs(v):return {k:float(x) for k,x in v.items()}
    ex=[tuple(map(F,c)) for c in EXAMPLES]
    with open(prefix+'.csv.gz','wb') as raw, gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as gz, io.TextIOWrapper(gz,encoding='utf8',newline='') as handle:
        w=csv.writer(handle,lineterminator='\n');w.writerow(['q','ell','c_A','c_B','k_A','k_B','late_var_N','late_var_D_E']+[r+'_'+k for r in REG for k in MET])
        for ca,cb,ka,kb in product(C,C,K,K):
            m=model(ca,cb,ka,kb);f=factors(m)
            for k,z in f.items():tally(coeff,k,z)
            groups=['all','same_c' if ca==cb else 'unequal_c','same_k' if ka==kb else 'unequal_k']
            if ca==cb and ka==kb:groups.append('symmetric')
            if kb>0:groups.append('k_B_positive')
            for q in Q:
                G=(2*q-1)**2;n=score(m,G,'none');u=score(m,G,'unilateral');delta={k:u[k]-n[k] for k in MET}
                for l in ELL:
                    v0,v1=moments[q,l]
                    N={k:n[k]+(1-v0)*f[k] for k in MET};D={k:n[k]+(1-v1)*f[k] for k in MET};E={k:u[k]+(1-v1)*f[k] for k in MET}
                    diff={k:E[k]-N[k] for k in MET};late={k:D[k]-N[k] for k in MET}
                    assert all(E[k]-D[k]==delta[k] and late[k]==-(v1-v0)*f[k] and diff[k]==delta[k]+late[k] for k in MET)
                    assert all(v['loss_A']+v['loss_B']==v['total_loss'] and min(v.values())>=0 for v in (N,D,E))
                    assert delta['loss_A']<0 and delta['mse_A']<0 and delta['mse_B']<=0
                    for group in groups:
                        for contrast,v in [('E-D',delta),('E-N',diff),('D-N',late)]:
                            key=f'{group}/{l}/{contrast}'
                            for k,z in v.items():tally(counts,key+'/'+k,z)
                            j=joint.setdefault(key,dict(n=0,both_mse_better_sum_worse=0,sum_worse=0,private_gain_sum_worse=0));j['n']+=1
                            j['both_mse_better_sum_worse']+=int(v['mse_A']<0 and v['mse_B']<0 and v['total_loss']>0)
                            j['sum_worse']+=int(v['total_loss']>0);j['private_gain_sum_worse']+=int(v['loss_A']<0 and v['total_loss']>0)
                    if l==1:
                        rr=old[tuple(map(float,(q,ca,cb,ka,kb)))]['regimes'];assert all(float(N[k])==rr['none'][k] and float(E[k])==rr['unilateral'][k] for k in MET);nmatch+=1
                    if q==F('.85') and (ca,cb,ka,kb) in ex:
                        examples.append(dict(q=float(q),ell=float(l),c_A=float(ca),c_B=float(cb),k_A=float(ka),k_B=float(kb),N=fs(N),D=fs(D),E=fs(E),early_fee_private_max=float(-delta['loss_A']),early_fee_sum_max=float(-delta['total_loss'])))
                    w.writerow([float(x) for x in (q,l,ca,cb,ka,kb,1-v0,1-v1)]+[float(v[k]) for v in (N,D,E) for k in MET]);ncell+=1
    cases=EXAMPLES+[('1','1','1','1'),('20','20','0','20'),('1','1','0','0'),('5','.05','20','.1')]
    for case,q,l in product(cases,(F('.55'),F('.85'),F('.95')),ELL):
        ca,cb,ka,kb=map(F,case);m=model(ca,cb,ka,kb);f=factors(m);v0,v1=moments[q,l]
        for g in REG:
            s=score(m,(2*q-1)**2,'unilateral' if g=='E' else 'none');v=v0 if g=='N' else v1
            audit(ca,cb,ka,kb,q,l,g,{k:s[k]+(1-v)*f[k] for k in MET});audited+=1
    result=dict(status='COMPLETE_EXACT_SYNTHETIC_DELAYED_DISCLOSURE',design_commit=DESIGN,scenarios=ncell,regime_scores=ncell*3,macro47_matched_cells=nmatch,independent_gradient_audits=audited,sign_order=['negative','zero','positive'],counts=counts,joint=joint,posterior=posterior,factor_signs_by_cost_tuple=coeff,examples=examples)
    Path(prefix+'.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print('PASS',ncell,ncell*3,nmatch,audited,'factor signs',coeff)
    for l in ELL:
        for tag in ('E-D','E-N','D-N'):
            key=f'all/{l}/{tag}';print(key,joint[key],{k:counts[key+'/'+k] for k in MET})
if __name__=='__main__':main(*sys.argv[1:])
