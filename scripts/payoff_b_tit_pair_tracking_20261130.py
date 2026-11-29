"""Common-resource, paired tit chronology diagnostic. Not causal information use."""
import argparse
import json
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np
from scripts.payoff_b_2023_filtered_descriptive_join import number
from scripts.payoff_b_2023_real_fitness_resource_join import load

SITES=("Hoge Veluwe","Oosterhout","Vlieland")
SPECIES=("Great Tit","Blue Tit")
SEED=20261130
METRICS=("risk_A","risk_B","pair_gap_sq","cross_moment","mean_A","mean_B",
         "var_A","var_B","cov_AB")

def prepare(data):
    if len(data["fitness"])!=30182 or len(data["resource"])!=97:
        raise ValueError(f"Original source grain drift: fitness={len(data['fitness'])}, resource={len(data['resource'])}, nonempty_fitness={sum(any(v is not None for v in row.values()) for row in data['fitness'])}, nonempty_resource={sum(any(v is not None for v in row.values()) for row in data['resource']) }")
    resources={}
    for row in data["resource"]:
        site=str(row.get("AreaName") or "").strip()
        yr=number(row.get("Year")); peak=number(row.get("MidDate"))
        if not site or yr is None or peak is None or not np.isfinite([yr,peak]).all():
            continue
        if yr!=int(yr): raise ValueError("Noninteger resource year")
        key=(site,int(yr))
        if key in resources: raise ValueError("Duplicate resource year")
        resources[key]=peak
    groups=defaultdict(list); mothers=defaultdict(set); exclusions=Counter()
    for row in data["fitness"]:
        if str(row.get("Include")).strip() not in ("1","1.0"):
            exclusions["not_included"]+=1; continue
        site=str(row.get("Area") or "").strip()
        sp=str(row.get("Species") or "").strip()
        if site not in SITES or sp not in SPECIES:
            exclusions["outside_declared_sites_species"]+=1; continue
        yr=number(row.get("YearOfBreeding")); lay=number(row.get("LayDateApril"))
        if yr is None or lay is None or not np.isfinite([yr,lay]).all():
            exclusions["missing_or_nonfinite_date"]+=1; continue
        if yr!=int(yr): raise ValueError("Noninteger breeding year")
        yr=int(yr)
        if (site,yr) not in resources:
            exclusions["no_resource_year"]+=1; continue
        key=(site,sp,yr)
        mother=str(row.get("Mother") or "").strip()
        if mother:
            if mother in mothers[key]: raise ValueError("Duplicate first brood mother")
            mothers[key].add(mother)
        groups[key].append(lay)
    out={}
    for site in SITES:
        obs=[]
        for s,y in sorted(resources):
            if s!=site: continue
            a=groups[(s,SPECIES[0],y)]; b=groups[(s,SPECIES[1],y)]
            if min(len(a),len(b))<10:
                exclusions["site_year_without_both_minimum_broods"]+=1; continue
            H=resources[(s,y)]
            obs.append((y,float(np.mean(a))-H,float(np.mean(b))-H,len(a),len(b)))
        out[site]=obs
    return out,dict(exclusions)

def metrics(x):
    # x shape (...,year,2); last dimension paired species.
    a=x[...,0]; b=x[...,1]
    ma=a.mean(axis=-1); mb=b.mean(axis=-1)
    ra=(a*a).mean(axis=-1); rb=(b*b).mean(axis=-1)
    m=((a-b)**2).mean(axis=-1); c=(a*b).mean(axis=-1)
    if not np.allclose(m,ra+rb-2*c,rtol=1e-10,atol=1e-8):
        raise ValueError("Identity failed")
    return np.stack((ra,rb,m,c,ma,mb,ra-ma**2,rb-mb**2,c-ma*mb),axis=-1)

def record(x):
    return dict(zip(METRICS,map(float,x)))

def coexist(d):
    return bool(d[2]>0 and min(d[0],d[1])<0)

def analyze(obs,seed):
    n=len(obs)
    if n<18:
        return {"status":"HOLD_INSUFFICIENT_MATCHED_YEARS","paired_years":n}
    years=np.array([r[0] for r in obs])
    if len(set(years))!=n or not np.all(np.diff(years)>0):
        raise ValueError("Year order/uniqueness")
    raw=np.array([r[1:3] for r in obs],dtype=float)
    k=n//3
    offsets=raw[:k].mean(axis=0)
    e=raw[k:2*k]-offsets; l=raw[2*k:]-offsets
    ep=metrics(e); lp=metrics(l); d=lp-ep
    rng=np.random.default_rng(seed)
    eb=e[rng.integers(0,len(e),size=(10000,len(e)))]
    lb=l[rng.integers(0,len(l),size=(10000,len(l)))]
    db=metrics(lb)-metrics(eb)
    ci=np.quantile(db,[.025,.975],axis=0)
    directions=[]
    for i in range(len(e)):
        directions.append(coexist(lp-metrics(np.delete(e,i,axis=0))))
    for i in range(len(l)):
        directions.append(coexist(metrics(np.delete(l,i,axis=0))-ep))
    return {"status":"OBSERVATIONAL_DIAGNOSTIC_ONLY","paired_years":n,
            "calibration":{"n":k,"first_year":int(years[0]),"last_year":int(years[k-1]),
                           "offset_A":float(offsets[0]),"offset_B":float(offsets[1])},
            "early":{"n":len(e),"first_year":int(years[k]),"last_year":int(years[2*k-1]),
                     "metrics":record(ep),"abs_residual_gt40":int((np.abs(e)>40).sum())},
            "late":{"n":len(l),"first_year":int(years[2*k]),"last_year":int(years[-1]),
                    "metrics":record(lp),"abs_residual_gt40":int((np.abs(l)>40).sum())},
            "delta_late_minus_early":record(d),
            "pointwise_year_bootstrap_95":{m:list(map(float,ci[:,j])) for j,m in enumerate(METRICS)},
            "coexistence_point_estimate":coexist(d),
            "species_improving":[SPECIES[j] for j in (0,1) if d[j]<0],
            "coexistence_joint_bootstrap_fraction_descriptive":float(np.mean((db[:,2]>0)&((db[:,0]<0)|(db[:,1]<0)))),
            "delete_one_coexistence_count":sum(directions),"delete_one_total":len(directions),
            "broods_A":sum(int(r[3]) for r in obs),"broods_B":sum(int(r[4]) for r in obs)}

def synthetic():
    # fixed calibration offsets; both initially share +4 d error; A improves alone.
    obs=[(2000+i, -10+(0 if i<6 else 4 if i<12 else 0),
                       -20+(0 if i<6 else 4),10,10) for i in range(18)]
    x=analyze(obs,SEED); d=x["delta_late_minus_early"]
    assert d["risk_A"]==-16 and d["risk_B"]==0 and d["pair_gap_sq"]==16
    assert x["coexistence_point_estimate"] and x["delete_one_coexistence_count"]==12
    assert analyze(obs[:17],SEED)["status"]=="HOLD_INSUFFICIENT_MATCHED_YEARS"
    assert not coexist(np.array([-1,-1,-1]))
    print("SYNTHETIC PAIRED DIAGNOSTIC PASS")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--synthetic-only",action="store_true")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    synthetic()
    if a.synthetic_only: return
    if a.output is None: p.error("--output required")
    panel,excluded=prepare(load())
    out={"status":"EXPLORATORY_SAME_SOURCE_OBSERVED_TIMING_NOT_INFORMATION",
         "species_A":SPECIES[0],"species_B":SPECIES[1],
         "source":"Dryad 10.5061/dryad.1zcrjdfz0 via SHA256-identical Zenodo 8377972",
         "no_mechanism_or_fitness_test":True,"no_raw_rows_exported":True,
         "excluded_counts":excluded,"sites":{s:analyze(panel[s],SEED+i) for i,s in enumerate(SITES)}}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,indent=2,allow_nan=False))

if __name__=="__main__":
    main()
