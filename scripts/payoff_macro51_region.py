#!/usr/bin/env python3
"""Exact affine certificate for a strict reciprocal-coupling reversal region."""
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
import json, sys
import numpy as np

DESIGN='79eba5a8a7006268e5f7808639a3efa7b5b73e52'
POL=list(product(range(2),range(2,5),range(2,5)))
REG={'baseline':(15,15),'both_move':(18,15)}
ANCHOR=tuple(map(F,('1/4','3','1/4','4','1/2','8')))
OFFSETS=tuple(map(F,('1/100','1/40','1/20','1/10','1/5')))
RADII=tuple(map(F,('1/1000','1/500','1/200','1/100','1/50','1/20','1/10')))
DEN=3200
NAMES=('s_A','s_B','f_A','f_B','k_A','k_B')

def weights(q,m,n,H,x,y):
    u,v=q[m],q[n]
    return (u if x==(H==4) else 20-u)*(v if y==(H==4) else 20-v)

def matrices(q):
    # coefficient order intercept, six original-unit costs. Integer numerator / 3200.
    M=np.zeros((2,18,18,7),dtype=np.int64); E=np.zeros((2,18,18),dtype=np.int64)
    for i,p in enumerate(POL):
        for j,r in enumerate(POL):
            mass=0
            for H,x,y in product((2,4),range(2),range(2)):
                m,a=p[0],p[x+1];n,b=r[0],r[y+1];w=weights(q,m,n,H,x,y);mass+=w
                for z,mode,date,other in ((0,m,a,b),(1,n,b,a)):
                    e=4*w*(date-H)**2; E[z,i,j]+=e;v=M[z,i,j];v[0]+=e
                    v[5+z]+=4*w*(date-other)**2
                    if mode==0:v[1+z]+=4*w*(date-2)
                    else:
                        v[0]+=w*(1+(date==4));v[3+z]+=4*w*(date==2)
            assert mass==800
    return M,E

def value(a,x):return (F(int(a[0]))+sum(F(int(v))*c for v,c in zip(a[1:],x)))/DEN

def scaled(M,x):
    d=lcm(*(v.denominator for v in x)); xx=np.array([d]+[int(v*d) for v in x],dtype=np.int64)
    return M@xx,d*DEN

def equilibria(L):
    a,b=L;return [tuple(map(int,z)) for z in np.argwhere((a==a.min(0)[None,:])&(b==b.min(1)[:,None]))]

def deviations(M,i,j):
    for a in range(18):
        if a!=i:yield (0,a,M[0,a,j]-M[0,i,j])
    for b in range(18):
        if b!=j:yield (1,b,M[1,i,b]-M[1,i,j])

def metrics(M,E,x,i,j):
    L,den=scaled(M,x);tot=L.sum(0); best=int(tot.min());mode=(POL[i][0],POL[j][0]);ii=[z for z,p in enumerate(POL) if p[0]==mode[0]];jj=[z for z,p in enumerate(POL) if p[0]==mode[1]]
    mode_best=int(tot[np.ix_(ii,jj)].min());t=int(tot[i,j]);f=lambda n:str(F(int(n),den))
    return dict(policies=[POL[i],POL[j]],mse=[str(F(int(z),DEN)) for z in E[:,i,j]],loss=[f(z) for z in L[:,i,j]],total=f(t),opt=f(best),mode_opt=f(mode_best),mode_regret=f(mode_best-best),schedule_regret=f(t-mode_best))

def direct(q,x):
    # Independent direct expected score implementation on rational cost lattice.
    d=lcm(4,*(v.denominator for v in x)); sa,sb,fa,fb,ka,kb=[int(v*d) for v in x];w0=d//4
    out=np.zeros((2,18,18),dtype=np.int64);err=np.zeros_like(out)
    for i,(m,a0,a1) in enumerate(POL):
        for j,(n,b0,b1) in enumerate(POL):
            for h,sg,tg in product((2,4),range(2),range(2)):
                a=(a0,a1)[sg];b=(b0,b1)[tg];u=q[m];v=q[n];p=(u if sg==int(h==4) else 20-u)*(v if tg==int(h==4) else 20-v)
                pca=((0,sa,2*sa),(w0+fa,w0,2*w0))[m][a-2];pcb=((0,sb,2*sb),(w0+fb,w0,2*w0))[n][b-2]
                err[0,i,j]+=p*(a-h)**2;err[1,i,j]+=p*(b-h)**2
                out[0,i,j]+=p*(d*(a-h)**2+ka*(a-b)**2+pca)
                out[1,i,j]+=p*(d*(b-h)**2+kb*(a-b)**2+pcb)
    return out,d*800,err*4

def main(path):
    data={r:matrices(q) for r,q in REG.items()};anchor={}
    for r,(M,E) in data.items():
        eq=equilibria(scaled(M,ANCHOR)[0]);anchor[r]=[metrics(M,E,ANCHOR,*z) for z in eq]
    assert len(anchor['baseline'])==2 and len(anchor['both_move'])==1
    assert all(F(z['total'])==F('2.5') for z in anchor['baseline']) and F(anchor['both_move'][0]['total'])==F('4.555')
    candidates=[];chosen=None
    for offset in OFFSETS:
        x=(ANCHOR[0]+offset,)+ANCHOR[1:];eqs={r:equilibria(scaled(M,x)[0]) for r,(M,E) in data.items()}
        ok=all(len(z)==1 for z in eqs.values())
        if ok:
            a,b=[eqs[r][0] for r in REG];M0,E0=data['baseline'];M1,E1=data['both_move'];rev=all(E1[:,b[0],b[1]]<E0[:,a[0],a[1]]) and value(M1[:,b[0],b[1]].sum(0)-M0[:,a[0],a[1]].sum(0),x)>0
            strict=all(value(v,x)>0 for r,(M,E) in data.items() for _,_,v in deviations(M,*eqs[r][0]))
            ok=bool(rev and strict)
        candidates.append(dict(offset=str(offset),eq={r:[list(z) for z in v] for r,v in eqs.items()},passes=ok))
        if chosen is None and ok:chosen=(x,eqs)
    out=dict(design_commit=DESIGN,anchor=anchor,candidates=candidates)
    if chosen is None:
        out['status']='NO_UNIQUE_STRICT_CENTER';Path(path).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');return
    x,eqs=chosen;cert=[]
    def add(name,v,**meta):
        g=value(v,x);assert g>0
        norm=F(sum(abs(int(a)) for a in v[1:]),DEN)
        cert.append(dict(name=name,coefficients=list(map(int,v)),center_slack=str(g),l1_slope=str(norm),**meta))
    for r,(M,E) in data.items():
        target=eqs[r][0]
        for i,j in product(range(18),repeat=2):
            dev=list(deviations(M,i,j))
            if (i,j)==target:
                for player,alt,v in dev:add('strict_best_response',v,regime=r,profile=[i,j],player=player,deviation=alt)
            else:
                player,alt,v=min(dev,key=lambda z:value(z[2],x));add('exclude_other_profile',-v,regime=r,profile=[i,j],player=player,deviation=alt)
    M0,E0=data['baseline'];M1,E1=data['both_move'];a,b=[eqs[r][0] for r in REG]
    add('total_loss_increase',M1[:,b[0],b[1]].sum(0)-M0[:,a[0],a[1]].sum(0))
    for i in range(6):
        v=np.zeros(7,dtype=np.int64);v[i+1]=DEN;v[0]=-DEN//4 if i<2 else 0;add('positive_domain_'+NAMES[i],v)
    for z in cert:
        g,n=F(z['center_slack']),F(z['l1_slope']);z['radius_limit']=str(g/n) if n else None
    limit=min(F(z['radius_limit']) for z in cert if z['radius_limit'] is not None)
    valid=[r for r in RADII if r<limit];radius=max(valid) if valid else F(0)
    out.update(status='COMPLETE_OPEN_REGION' if radius else 'NO_BOX_ON_RADIUS_GRID',center=list(map(str,x)),radius=str(radius),supremum_certified_radius=str(limit),constraints=len(cert),certificates=cert,center_metrics={r:metrics(M,E,x,*eqs[r][0]) for r,(M,E) in data.items()},binding_constraints=[z for z in cert if z['radius_limit'] is not None and F(z['radius_limit'])==limit])
    if radius:
        for z in cert:z['box_min_slack']=str(F(z['center_slack'])-radius*F(z['l1_slope']));assert F(z['box_min_slack'])>0
        out['minimum_box_slack']=str(min(F(z['box_min_slack']) for z in cert));vertices=[]
        for signs in product((-1,1),repeat=6):
            y=tuple(v+radius*s for v,s in zip(x,signs));row={'costs':list(map(str,y))}
            for r,(M,E) in data.items():
                L,den=scaled(M,y);D,dd,EE=direct(REG[r],y)
                # Use least common denominator without unnecessary overflow.
                common=lcm(den,dd);assert np.array_equal(L*(common//den),D*(common//dd)) and np.array_equal(E,EE)
                assert equilibria(D)==eqs[r];row[r]=metrics(M,E,y,*eqs[r][0])
            assert F(row['both_move']['total'])>F(row['baseline']['total']);vertices.append(row)
        out['vertices']=vertices;out['independent_vertex_matrices']=128;out['independent_vertex_profiles']=128*324
    Path(path).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('certificates','vertices')},indent=2))
if __name__=='__main__':main(sys.argv[1])
