#!/usr/bin/env python3
"""Synthetic planning for Macro42; no organism data, no field effect estimate."""
import csv, json, math, sys
from pathlib import Path
import numpy as np
from scipy.stats import t

SCENARIOS={"strong":(.6,.9,125.,110.),"modest":(.7,.8,123.,115.),"null":(.6,.9,110.,110.)}
NOISE=(0.,2.,5.)
BLOCKS=(8,16,32,64,128)
MISSING=(.05,.10)
REPS=4000
BIRDS=4
CAP=400.
COEF=np.array([-1.,1.,1.,-1.]) # tight poor, tight rich, relaxed poor, relaxed rich? see below
# I=tight rich-relaxed rich-tight poor+relaxed poor
SEED=20261210

def exact(s):
    qp,qr,bt,br=s
    risks=[]
    for b,q in [(bt,qp),(bt,qr),(br,qp),(br,qr)]:
        risks.append(sum(.5*(q if cue==state else 1-q)*(max(b,120+cue*10*(2*q-1))-(120+state*10))**2 for state in [-1,1] for cue in [-1,1]))
    return risks,float(np.dot(risks,COEF))

def stat(x,crit):
    m=x.mean(axis=1); se=x.std(axis=1,ddof=1)/math.sqrt(x.shape[1]); return m,se,m>crit*se

def main(out):
    out.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(SEED)
    rows=[]; bounds=[]; identities=0; n_draw=0
    for name,s in SCENARIOS.items():
        qp,qr,bt,br=s
        q=np.array([qp,qr,qp,qr])[None,None,:]
        b=np.array([bt,bt,br,br])[None,None,:,None]
        er,ei=exact(s)
        assert ei>=-1e-10
        for sd in NOISE:
            for n in BLOCKS:
                crit=t.ppf(.95,n-1)
                fullm=[]; fullse=[]; fullreject=[]; miss={p:[] for p in MISSING}
                for k in range(0,REPS,200):
                    nr=min(200,REPS-k)
                    h=rng.choice([-1.,1.],size=(nr,n,1))
                    cue=np.where(rng.random((nr,n,4))<q,h,-h)
                    a=np.maximum(b,120+cue[...,None]*10*(2*q[...,None]-1))
                    a=np.clip(a+rng.normal(0,sd,(nr,n,4,BIRDS)),b,130)
                    loss=(a-(120+10*h[...,None]))**2
                    assert loss.min()>=0 and loss.max()<=CAP+1e-10
                    vals=loss.mean(-1)@COEF
                    m,se,reject=stat(vals,crit)
                    fullm.extend(m); fullse.extend(se); fullreject.extend(reject)
                    for p in MISSING:
                        obs=rng.random(loss.shape)>=p
                        lo=(loss*obs).mean(-1); hi=lo+CAP*(~obs).mean(-1)
                        lower=(np.where(COEF>0,lo,hi)*COEF).sum(-1)
                        upper=(np.where(COEF>0,hi,lo)*COEF).sum(-1)
                        assert np.all(lower<=vals+1e-10) and np.all(vals<=upper+1e-10)
                        identities+=lower.size
                        lm,lse,lr=stat(lower,crit)
                        um=upper.mean(axis=1)
                        miss[p].append(np.column_stack([lm,um,lm>0,lr,obs.mean(axis=(1,2,3))]))
                    n_draw+=nr*n*4*BIRDS
                fr=np.mean(fullreject)
                rows.append(dict(scenario=name,sd_days=sd,blocks=n,aviary_units=4*n,birds=4*n*BIRDS,reps=REPS,noiseless_exact_interaction=ei,mean_interaction=float(np.mean(fullm)),mean_se=float(np.mean(fullse)),mcse_mean=float(np.std(fullm,ddof=1)/math.sqrt(REPS)),reject=float(fr),reject_mcse=float(math.sqrt(fr*(1-fr)/REPS))))
                for p in MISSING:
                    v=np.concatenate(miss[p]); brate=v[:,3].mean(); bounds.append(dict(scenario=name,sd_days=sd,blocks=n,missing=p,mean_lower=float(v[:,0].mean()),mean_upper=float(v[:,1].mean()),fraction_lower_positive=float(v[:,2].mean()),lower_test_reject=float(brate),lower_test_mcse=float(math.sqrt(brate*(1-brate)/REPS)),mean_observed=float(v[:,4].mean())))
    def write_csv(name,records):
        with (out/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    write_csv('power_grid.csv',rows);write_csv('missingness_grid.csv',bounds)
    exact_table={k:{'risks':exact(v)[0],'interaction':exact(v)[1], 'actions':[{"b":b,"q":q,"early_cue":max(b,120-10*(2*q-1)),"late_cue":max(b,120+10*(2*q-1))} for b in [v[2],v[3]] for q in [v[0],v[1]]]} for k,v in SCENARIOS.items()}
    summary={'status':'SYNTHETIC_PLANNING_ONLY','seed':SEED,'reps_per_cell':REPS,'full_cells':len(rows),'missingness_cells':len(bounds),'simulated_bird_outcomes':n_draw,'block_bound_checks':identities,'exact':exact_table,'selected_full':[x for x in rows if x['sd_days']==2.0], 'selected_missing':[x for x in bounds if x['sd_days']==2.0 and x['blocks'] in [32,64,128]],'notes':'No fitted biological parameters. Independent blocks, common target within block and cue within aviary. One-sided t approximation, not exact weak-null randomization test. Bounds use a fixed loss cap 400 for dates [110,130].'}
    raw=json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+'\n';(out/'results.json').write_text(raw);print(raw,end='')
if __name__=='__main__':main(Path(sys.argv[1]))
