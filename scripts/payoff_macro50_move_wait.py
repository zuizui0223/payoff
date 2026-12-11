#!/usr/bin/env python3
"""Finite private-signal travel/stopover policy game; exact integer scores."""
import argparse, json, itertools as it
from pathlib import Path
import numpy as np

DESIGN='c672a37565b47cd28cb37f9dbe2e354beeb92a17'
# costs in quarter units; q in twentieths; expected loss denominator 3200
S=(1,4,12); F=(1,4,16); K=(0,2,8,32)
POL=list(it.product(range(2),range(2,5),range(2,5)))
MOD=np.array([p[0] for p in POL]); MODE=2*MOD[:,None]+MOD[None,:]
REG={'baseline':((15,15),(15,15)), 'A_move':((18,15),(15,15)),
     'A_wait':((15,18),(15,15)), 'both_move':((18,15),(18,15)),
     'both_wait':((15,18),(15,18)), 'opposite':((18,15),(15,18))}
AUDIT=set([(1,1,1,1,0,0),(4,4,4,4,8,8),(12,1,1,16,2,32),(1,12,16,1,32,2),
           (4,12,4,16,0,32),(12,4,16,4,32,0),(12,12,16,16,32,32),(1,1,1,1,2,2)])

def moments(q):
    a=np.array(POL); qa=np.array(q[0])[MOD]; qb=np.array(q[1])[MOD]
    ma=np.zeros((18,18),dtype=np.int64); mb=ma.copy(); gap=ma.copy()
    aa=np.zeros((18,3),dtype=np.int64); bb=aa.copy(); mass=ma.copy()
    for h,sa,sb in it.product((2,4),range(2),range(2)):
        wa=np.where(sa==(h==4),qa,20-qa); wb=np.where(sb==(h==4),qb,20-qb)
        w=wa[:,None]*wb[None,:]; x=a[:,sa+1]; y=a[:,sb+1]; mass+=w
        ma+=4*w*(x[:,None]-h)**2; mb+=4*w*(y[None,:]-h)**2
        gap+=w*(x[:,None]-y[None,:])**2
        for date in range(2,5):
            aa[:,date-2]+=20*wa*(x==date); bb[:,date-2]+=20*wb*(y==date)
    # each marginal probability is twice counted over the other signal
    assert np.all(mass==800) and np.all(aa.sum(1)==1600) and np.all(bb.sum(1)==1600)
    return ma,mb,gap,aa//2,bb//2

def paths(s,f):
    return np.where(MOD[:,None]==0,np.array([0,s,2*s]),np.array([1+f,1,2]))

def matrices(m,c):
    sa,sb,fa,fb,ka,kb=c; ma,mb,gap,pa,pb=m
    ca=(pa*paths(sa,fa)).sum(1)[:,None]; cb=(pb*paths(sb,fb)).sum(1)[None,:]
    return ma+ka*gap+ca,mb+kb*gap+cb

def independent(q,c,L1,L2,eq):
    sa,sb,fa,fb,ka,kb=c
    def pc(s,f,m,d):return ((0,s,2*s),(1+f,1,2))[m][d-2]
    for i,(m,x0,x1) in enumerate(POL):
        for j,(n,y0,y1) in enumerate(POL):
            v1=v2=0
            for H,x,y in it.product((2,4),range(2),range(2)):
                a=(x0,x1)[x]; b=(y0,y1)[y]; u=q[0][m]; v=q[1][n]
                w=(u if x==(H==4) else 20-u)*(v if y==(H==4) else 20-v)
                v1+=w*(4*(a-H)**2+ka*(a-b)**2+pc(sa,fa,m,a))
                v2+=w*(4*(b-H)**2+kb*(a-b)**2+pc(sb,fb,n,b))
            assert (v1,v2)==(L1[i,j],L2[i,j])
    if ka and kb:
        # rescaled weighted potential; cross difference of interaction terms matches
        cross=lambda x:x-x[:,:1]-x[:1,:]+x[0,0]
        assert np.array_equal(kb*cross(L1),ka*cross(L2))
    for i,j in eq:
        for player,p in enumerate((i,j)):
            for sig in (1,2):
                for date in range(2,5):
                    z=list(POL[p]);z[sig]=date;new=POL.index(tuple(z))
                    assert (L1[i,j]<=L1[new,j] if player==0 else L2[i,j]<=L2[i,new])

def outcome(m,c,q):
    L1,L2=matrices(m,c); total=L1+L2
    iseq=(L1==L1.min(0)[None,:])&(L2==L2.min(1)[:,None]);eq=np.argwhere(iseq)
    assert len(eq)>0
    best=int(total.min()); mode_best=[int(total[MODE==i].min()) for i in range(4)]
    opt_modes=[i for i,v in enumerate(mode_best) if v==best]
    rows=[]
    for i,j in eq:
        i,j=int(i),int(j);mode=int(MODE[i,j]);l1,l2=int(L1[i,j]),int(L2[i,j]);loss=l1+l2
        mr=mode_best[mode]-best;sr=loss-mode_best[mode];assert mr>=0 and sr>=0 and mr+sr==loss-best
        rows.append([i,j,mode,int(m[0][i,j]),int(m[1][i,j]),l1,l2,loss,mr,sr,bool(np.any((L1<l1)&(L2<l2)))])
    if c in AUDIT:independent(q,c,L1,L2,eq)
    return dict(opt=best,opt_modes=opt_modes,mode_best=mode_best,eq=rows)

def flags(rows):
    anyall=lambda vals:[int(any(vals)),int(all(vals))]
    return {'mode_regret':anyall([x[8]>0 for x in rows]),'schedule_regret':anyall([x[9]>0 for x in rows]),
            'total_regret':anyall([x[8]+x[9]>0 for x in rows]),'pareto_dominated':anyall([x[10] for x in rows]),
            'both_move':anyall([x[2]==0 for x in rows]),'both_wait':anyall([x[2]==3 for x in rows]),
            'A_move':anyall([x[2]//2==0 for x in rows]),'B_move':anyall([x[2]%2==0 for x in rows])}

def contrasts(old,new):
    a,b=old['eq'],new['eq'];pairs=list(it.product(a,b));anyall=lambda vals:[int(any(vals)),int(all(vals))]
    res={}
    for key,fn in [('joint_reversal',lambda x,y:y[3]<x[3] and y[4]<x[4] and y[7]>x[7]),
                   ('A_mse_better_sum_worse',lambda x,y:y[3]<x[3] and y[7]>x[7]),
                   ('A_mode_switch',lambda x,y:x[2]//2!=y[2]//2),('B_mode_switch',lambda x,y:x[2]%2!=y[2]%2),
                   ('A_wait_to_move',lambda x,y:x[2]//2>y[2]//2),('B_wait_to_move',lambda x,y:x[2]%2>y[2]%2),
                   ('A_move_to_wait',lambda x,y:x[2]//2<y[2]//2),('B_move_to_wait',lambda x,y:x[2]%2<y[2]%2),
                   ('sum_worse',lambda x,y:y[7]>x[7]),('sum_better',lambda x,y:y[7]<x[7])]:
        res[key]=anyall([fn(x,y) for x,y in pairs])
    sign=lambda x:(x>0)-(x<0)
    res['min_eq_sign']=sign(min(x[7] for x in b)-min(x[7] for x in a))
    res['max_eq_sign']=sign(max(x[7] for x in b)-max(x[7] for x in a))
    res['opt_sign']=sign(new['opt']-old['opt'])
    return res

def main(path):
    mm={name:moments(q) for name,q in REG.items()};rows=[];counts={};compare={};witness={};audits=0
    def add(d,k,val):
        if isinstance(val,list):
            z=d.setdefault(k,[0,0]);z[0]+=val[0];z[1]+=val[1]
        else:
            z=d.setdefault(k,[0,0,0]);z[val+1]+=1
    for c in it.product(S,S,F,F,K,K):
        sa,sb,fa,fb,ka,kb=c
        groups=['all','equal_k' if ka==kb else 'unequal_k']
        if ka and kb:groups.append('both_positive')
        if ka==kb==0:groups.append('both_zero')
        games={name:outcome(mm[name],c,q) for name,q in REG.items()}
        if c in AUDIT:audits+=len(games)
        row={'cost_quarters':list(c),'games':games};rows.append(row)
        for name,g in games.items():
            for group in groups:
                d=counts.setdefault(group+'/'+name,{'n':0,'equilibria':0,'multi_eq':0});d['n']+=1;d['equilibria']+=len(g['eq']);d['multi_eq']+=len(g['eq'])>1
                for k,v in flags(g['eq']).items():add(d,k,v)
            if name=='baseline':continue
            z=contrasts(games['baseline'],g)
            for group in groups:
                d=compare.setdefault(group+'/'+name,{'n':0});d['n']+=1
                for k,v in z.items():add(d,k,v)
            if z['joint_reversal'][1] and ka and kb and name not in witness:witness[name]=row
    assert len(rows)==1296 and audits==48
    out=dict(status='COMPLETE_EXACT_FINITE_PURE_POLICY_GAME',design_commit=DESIGN,denominator=3200,regimes=REG,policies=POL,
             equilibrium_columns=['A_policy','B_policy','mode_pair','mse_A','mse_B','loss_A','loss_B','total','mode_regret','schedule_regret','strict_pareto_dominated'],
             cost_tuple_columns=['s_A','s_B','f_A','f_B','k_A','k_B'],any_all_order=['any','all'],sign_order=['negative','zero','positive'],
             games=len(rows)*len(REG),policy_pairs_per_game=324,independent_matrix_audits=audits,counts=counts,contrasts=compare,witnesses=witness,rows=rows)
    Path(path).write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
    for k in REG:print(k,counts['all/'+k],compare.get('all/'+k,{}))
    print('WITNESSES',json.dumps(witness,sort_keys=True))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output');main(p.parse_args().output)
