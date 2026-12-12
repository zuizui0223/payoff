#!/usr/bin/env python3
"""Exact finite game with optional observation on day 1 or day 2."""
from itertools import product
from pathlib import Path
import json,sys
import numpy as np
DESIGN='dbbed23e44cb96cacc5d9bbda2ab78a59b125f1f'
S=(1,4,12); F=(1,4,16); K=(0,2,8,32); Q=(18,19,20)
# mode D=0,W=1; observation day; arrival dates for early/late signal
POL=list((m,1,a,b) for m,a,b in product(range(2),range(2,5),range(2,5)))+list((m,2,a,b) for m,a,b in product(range(2),range(3,5),range(3,5)))
P=np.array(POL); AUDIT={(1,1,1,1,0,0),(4,4,4,4,8,8),(12,1,1,16,2,32),(1,12,16,1,32,2),(4,12,4,16,0,32),(12,4,16,4,32,0),(12,12,16,16,32,32),(1,1,1,1,2,2)}
CENTER=(26,300,25,400,50,800) # costs in hundredths of original units

def moments(qd,qw,treated,n=26):
    p=P[:n];m=p[:,0];day=p[:,1];q=np.where(day==1,np.where(m==0,18 if treated else 15,15),np.where(m==0,qd,qw))
    M=np.zeros((n,n,2,7),dtype=np.int64); E=np.zeros((n,n,2),dtype=np.int64);mass=np.zeros((n,n),dtype=np.int64)
    for h,x,y in product((2,4),range(2),range(2)):
        u=np.where(x==(h==4),q,20-q);v=np.where(y==(h==4),q,20-q);w=u[:,None]*v[None,:];a=p[:,x+2];b=p[:,y+2];mass+=w
        for j,t,other in ((0,a[:,None],b[None,:]),(1,b[None,:],a[:,None])):
            mode=m[:,None] if j==0 else m[None,:];d=day[:,None] if j==0 else day[None,:]
            e=4*w*(t-h)**2; E[:,:,j]+=e; M[:,:,j,0]+=e+w*np.where(mode==0,0,np.where(d==2,2,1+(t==4)))
            M[:,:,j,1+j]+=w*np.where(mode==0,t-2,0); M[:,:,j,3+j]+=w*((mode==1)&(t==d+1)); M[:,:,j,5+j]+=w*(t-other)**2
    assert (mass==800).all();return M,E

def matrices(m,c,scale=1):
    M,E=m;L=M@np.array([scale,*c],dtype=np.int64);return L,E

def direct(qd,qw,treated,c,scale=1,n=26):
    sA,sB,fA,fB,kA,kB=c;L=np.zeros((n,n,2),dtype=np.int64);E=np.zeros_like(L)
    def q(m,d):return ((18 if treated else 15) if m==0 else 15) if d==1 else (qd if m==0 else qw)
    def cost(m,d,a,s,f):
        if m==0:return (a-2)*s
        if d==1:return (scale+f,scale,2*scale)[a-2]
        return 2*scale+(f if a==3 else 0)
    for i,(m,d,a0,a1) in enumerate(POL[:n]):
        for j,(v,t,b0,b1) in enumerate(POL[:n]):
            l1=l2=e1=e2=0
            for h,x,y in product((2,4),range(2),range(2)):
                a=(a0,a1)[x];b=(b0,b1)[y];u=q(m,d);z=q(v,t);w=(u if x==(h==4) else 20-u)*(z if y==(h==4) else 20-z)
                e1+=4*w*(a-h)**2;e2+=4*w*(b-h)**2
                l1+=w*(kA*(a-b)**2+cost(m,d,a,sA,fA));l2+=w*(kB*(a-b)**2+cost(v,t,b,sB,fB))
            E[i,j]=(e1,e2);L[i,j]=(scale*e1+l1,scale*e2+l2)
    return L,E

def outcome(m,c,scale=1,audit=None):
    L,E=matrices(m,c,scale);A=L[:,:,0];B=L[:,:,1];total=A+B
    if audit is not None:
        d,e=direct(*audit,c,scale,n=len(A));assert np.array_equal(d,L) and np.array_equal(e,E)
        if c[4] and c[5]:
            cross=lambda x:x-x[:,:1]-x[:1,:]+x[0,0]
            assert np.array_equal(c[5]*cross(A),c[4]*cross(B))
    ii=np.argwhere((A==A.min(0)[None,:])&(B==B.min(1)[:,None]));assert len(ii)
    p=P[:len(A)];best=int(total.min());rows=[]
    for i,j in ii:
        i,j=int(i),int(j);m,d=p[i,:2];n,t=p[j,:2];modes=(p[:,0,None]==m)&(p[None,:,0]==n);dates=(p[:,1,None]==d)&(p[None,:,1]==t)
        optm=int(total[modes].min());optmd=int(total[modes&dates].min());loss=int(total[i,j]);assert best<=optm<=optmd<=loss
        rows.append([i,j,*map(int,E[i,j]),int(A[i,j]),int(B[i,j]),loss,optm-best,optmd-optm,loss-optmd])
    return dict(opt=best,eq=rows)

def compare(a,b):
    x,y=a['eq'],b['eq'];pairs=list(product(x,y));ret={}
    def flags(key,fn):
        v=[fn(i,j) for i,j in pairs];ret[key]=[int(any(v)),int(all(v))]
    flags('joint',lambda i,j:j[2]<i[2] and j[3]<i[3] and j[6]>i[6]);flags('sum_worse',lambda i,j:j[6]>i[6]);flags('both_mse_better',lambda i,j:j[2]<i[2] and j[3]<i[3]);flags('A_mode_switch',lambda i,j:POL[i[0]][0]!=POL[j[0]][0]);flags('B_mode_switch',lambda i,j:POL[i[1]][0]!=POL[j[1]][0]);flags('A_day_switch',lambda i,j:POL[i[0]][1]!=POL[j[0]][1]);flags('B_day_switch',lambda i,j:POL[i[1]][1]!=POL[j[1]][1]);flags('either_day_switch',lambda i,j:any(POL[i[k]][1]!=POL[j[k]][1] for k in (0,1)))
    sign=lambda z:(z>0)-(z<0)
    ret['opt_sign']=sign(b['opt']-a['opt']);ret['min_eq_sign']=sign(min(z[6] for z in y)-min(z[6] for z in x));ret['max_eq_sign']=sign(max(z[6] for z in y)-max(z[6] for z in x));return ret

def describe(o,scale):
    return dict(opt=o['opt']/(3200*scale),equilibria=[dict(A=POL[x[0]],B=POL[x[1]],mse_A=x[2]/3200,mse_B=x[3]/3200,loss_A=x[4]/(3200*scale),loss_B=x[5]/(3200*scale),total=x[6]/(3200*scale),mode_regret=x[7]/(3200*scale),date_regret=x[8]/(3200*scale),schedule_regret=x[9]/(3200*scale)) for x in o['eq']])

def main(path):
    costs=list(product(S,S,F,F,K,K)); mm={(d,w,t):moments(d,w,t) for d,w,t in product(Q,Q,(False,True))};restricted=[moments(18,18,t,18) for t in (False,True)]
    rows=[];centers={};summaries={};original=set();count=0;old_robust=0;audits=0
    for c in costs:
        aa,bb=[outcome(m,c) for m in restricted];z=compare(aa,bb);old_robust+=z['joint'][1]
        if c[4] and c[5] and z['joint'][1]:original.add(c)
    assert old_robust==150 and len(original)==6
    for d,w in product(Q,Q):
        tag=f'{d}-{w}';ss={};retained=[];new=[]
        for c in costs:
            a,b=[outcome(mm[d,w,t],c,audit=(d,w,t) if c in AUDIT else None) for t in (False,True)];audits+=2*(c in AUDIT);count+=2;z=compare(a,b)
            groups=['all','equal_k' if c[4]==c[5] else 'unequal_k'];
            if c[4] and c[5]:groups.append('both_positive')
            if c[4]==c[5]==0:groups.append('both_zero')
            for g in groups:
                v=ss.setdefault(g,dict(n=0,base_eq=0,treat_eq=0,base_any_late=0,treat_any_late=0,base_all_late=0,treat_all_late=0));v['n']+=1;v['base_eq']+=len(a['eq']);v['treat_eq']+=len(b['eq'])
                for name,o in [('base',a),('treat',b)]:
                    flags=[any(POL[x[k]][1]==2 for k in (0,1)) for x in o['eq']];v[name+'_any_late']+=any(flags);v[name+'_all_late']+=all(flags)
                for key,val in z.items():
                    if isinstance(val,list):v.setdefault(key,[0,0]);v[key]=[x+y for x,y in zip(v[key],val)]
                    else:v.setdefault(key,[0,0,0]);v[key][val+1]+=1
            if c[4] and c[5] and z['joint'][1]:
                (retained if c in original else new).append(c)
            rows.append(dict(q2_D=d,q2_W=w,c=c,base=a,treat=b,contrasts=z))
        summaries[tag]=dict(groups=ss,retained_original=retained,new_reciprocal=new)
        a,b=[outcome(mm[d,w,t],CENTER,25,audit=(d,w,t)) for t in (False,True)];audits+=2
        centers[tag]=dict(base=describe(a,25),treat=describe(b,25),contrast=compare(a,b))
    assert audits==162 and count==23328
    out=dict(status='COMPLETE_EXACT_OBSERVATION_DATE_GAME',design_commit=DESIGN,policy_count=26,policies=POL,denominator=3200,restricted_all_robust=old_robust,restricted_reciprocal_robust=sorted(original),extended_games=count,policy_pairs_per_game=676,independent_matrix_audits=audits,summary=summaries,macro51_center=centers,rows=rows)
    Path(path).write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
    for tag,v in summaries.items():
        g=v['groups'];print(tag,'joint',g['all']['joint'],'reciprocal',g['both_positive']['joint'],'retained',len(v['retained_original']),'new',len(v['new_reciprocal']),'equal',g['equal_k']['joint'],'late',g['all']['base_any_late'],g['all']['treat_any_late'],'opt',g['all']['opt_sign'],'center joint',centers[tag]['contrast']['joint'])
    print('PASS',count,audits)
if __name__=='__main__':main(sys.argv[1])
