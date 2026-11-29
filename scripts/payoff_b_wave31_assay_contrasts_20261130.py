"""Prospective Wave31 paired-worker assay: scaffold, never a biological admission gate.
Synthetic self-check only unless actual manifest and outcome files are explicitly supplied.
Times in seconds. Fixed illustrative design; independent pilot and registration required.
"""
import argparse
import csv
import itertools
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

ARMS = set(itertools.product((0, 1), repeat=3))
STATES = set(itertools.product((-1, 1), repeat=3))
MAX_LOSS = 40.0 ** 2
KEYS = ("colony", "dyad", "trial")
CONTRASTS = tuple(itertools.product((0, 1), (0, 1)))
LABELS = ("pair_gap_sq", "own_A_sq")

def key(row):
    k = tuple(str(row[n]).strip() for n in KEYS)
    if not all(k):
        raise ValueError("Blank planned unit identifier")
    return k

def integer(row, field, allowed):
    v = float(row[field])
    if not math.isfinite(v) or v not in allowed:
        raise ValueError("Invalid field " + field)
    return int(v)

def optional_time(row, field):
    if row is None or str(row.get(field, "")).strip() == "":
        return None
    v = float(row[field])
    if not math.isfinite(v) or not 0 <= v <= 40:
        raise ValueError("Timing outside declared support")
    return v

def bounds(y_a, y_b, h):
    # Missing values never remove planned trials. Use valid known A outcome even
    # if B is missing; conservative maximum over the fixed support otherwise.
    m = ((y_a-y_b)**2,)*2 if y_a is not None and y_b is not None else (0.,MAX_LOSS)
    r = ((y_a-h)**2,)*2 if y_a is not None else (0.,MAX_LOSS)
    return (m,r)

def average_pairs(xs):
    return tuple((statistics.mean(x[j][0] for x in xs),
                  statistics.mean(x[j][1] for x in xs)) for j in range(2))

def analyze(plan, observed, intervals=False):
    assignments = {}
    planned = {}
    cells = defaultdict(dict)
    by_colony = defaultdict(list)
    for row in plan:
        k = key(row)
        if k in planned:
            raise ValueError("Duplicate planned trial")
        block = str(row["block"]).strip()
        if not block:
            raise ValueError("Blank block")
        arm = tuple(integer(row,n,(0,1)) for n in ("a_info","b_info","b_ample"))
        state = tuple(integer(row,n,(-1,1)) for n in ("x","z","w"))
        h = 20+4*state[0]+3*state[1]+2*state[2]
        colony=k[0]
        assign=(block,arm)
        if colony in assignments and assignments[colony]!=assign:
            raise ValueError("Colony reused across arms/blocks")
        assignments[colony]=assign
        if arm in cells[block] and cells[block][arm]!=colony:
            raise ValueError("More than one colony in block-arm")
        cells[block][arm]=colony
        planned[k]=(colony,state,h)
        by_colony[colony].append((k,state,h))
    if not cells or any(set(x)!=ARMS for x in cells.values()):
        raise ValueError("Incomplete randomized block")
    out={}
    for row in observed:
        k=key(row)
        if k not in planned or k in out:
            raise ValueError("Duplicate/unplanned observation")
        out[k]=(optional_time(row,"y_a"),optional_time(row,"y_b"))
    values={}
    missing={}
    for colony, records in by_colony.items():
        state_counts={s:0 for s in STATES}
        losses=[]
        missing[colony]=[0,0]
        for k,state,h in records:
            state_counts[state]+=1
            y_a,y_b=out.get(k,(None,None))
            missing[colony][0]+=int(y_a is None)
            missing[colony][1]+=int(y_b is None)
            losses.append(bounds(y_a,y_b,h))
        if min(state_counts.values())==0 or len(set(state_counts.values()))!=1:
            raise ValueError("Unbalanced planned target states in colony")
        values[colony]=average_pairs(losses)
    summaries=[]
    for bi,br in CONTRASTS:
        for j,label in enumerate(LABELS):
            diffs=[]
            for block in sorted(cells):
                c0=cells[block][(0,bi,br)]
                c1=cells[block][(1,bi,br)]
                lo0,hi0=values[c0][j]; lo1,hi1=values[c1][j]
                diffs.append((lo1-hi0,hi1-lo0))
            lo=statistics.mean(x[0] for x in diffs)
            hi=statistics.mean(x[1] for x in diffs)
            # No complete-case inference; endpoint point-identified only when
            # all relevant randomized colony contrasts have measured outcomes.
            complete=all(a==b for a,b in diffs)
            ci=None
            if intervals and complete and len(diffs)>1:
                from scipy.stats import t
                mean=lo
                se=statistics.stdev(x[0] for x in diffs)/math.sqrt(len(diffs))
                crit=float(t.ppf(1-0.05/(2*8),len(diffs)-1))
                ci=[mean-crit*se,mean+crit*se]
            summaries.append(dict(b_info=bi,b_ample=br,endpoint=label,
                                  identified_bounds=[lo,hi],point_estimate=lo if complete else None,
                                  simultaneous_family_t_interval=ci,
                                  independent_blocks=len(diffs)))
    return dict(status="PROSPECTIVE_ESTIMATOR_ONLY_NO_BIOLOGICAL_ADMISSION",
                independent_blocks=len(cells),colonies=len(assignments),
                planned_trials=len(planned),observed_rows=len(out),
                missing_A=sum(x[0] for x in missing.values()),
                missing_B=sum(x[1] for x in missing.values()),
                missing_by_arm=[
                    dict(a_info=a[0],b_info=a[1],b_ample=a[2],
                         missing_A=sum(missing[c][0] for c,(_,arm) in assignments.items() if arm==a),
                         missing_B=sum(missing[c][1] for c,(_,arm) in assignments.items() if arm==a))
                    for a in sorted(ARMS)
                ],
                contrasts=summaries,
                caveat="Pilot calibration, registered design, missingness audit and independent blocks required. No model sign pass asserted.")

def self_test():
    plan=[]; observed=[]
    for block in range(2):
        for ai,bi,br in sorted(ARMS):
            colony=f"{block}-{ai}{bi}{br}"
            for i,(x,z,w) in enumerate(sorted(STATES)):
                row=dict(block=str(block),colony=colony,dyad="d",trial=str(i),
                         a_info=ai,b_info=bi,b_ample=br,x=x,z=z,w=w)
                plan.append(row)
                h=20+4*x+3*z+2*w
                ma=20+4*x+ai*3*z; mb=20+4*x+bi*3*z
                observed.append(dict(colony=colony,dyad="d",trial=str(i),
                    y_a=h+.8*(ma-h),y_b=h+(.2 if br else .8)*(mb-h)))
    ans=analyze(plan,observed)
    got={(v["b_info"],v["b_ample"],v["endpoint"]):v["point_estimate"] for v in ans["contrasts"]}
    for bi,br in CONTRASTS:
        expected=-5.76 if bi else (-2.88 if br else 5.76)
        assert abs(got[bi,br,"pair_gap_sq"]-expected)<1e-10
        assert abs(got[bi,br,"own_A_sq"]+5.76)<1e-10
    drop=analyze(plan,observed[1:])
    assert drop["missing_A"]==drop["missing_B"]==1
    assert drop["contrasts"][0]["point_estimate"] is None
    lo,hi=drop["contrasts"][0]["identified_bounds"]
    assert lo<=5.76<=hi
    for pp,oo in [(plan[1:],observed),(plan,observed+[observed[0]]),
                  (plan[8:],observed[8:])]:
        try: analyze(pp,oo)
        except ValueError: pass
        else: raise AssertionError("Expected fail closed")
    print("WAVE31 ASSAY SYNTHETIC CONTRACT CHECK PASS; NO BIOLOGICAL DATA")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--synthetic-only",action="store_true")
    p.add_argument("--plan",type=Path)
    p.add_argument("--observed",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--intervals",action="store_true",help="Requires scipy and independent registered blocks")
    a=p.parse_args()
    if a.synthetic_only:
        self_test(); return
    if not (a.plan and a.observed and a.output):
        p.error("Supply preregistered plan, observation table and output, or --synthetic-only")
    with a.plan.open(newline="") as f: plan=list(csv.DictReader(f))
    with a.observed.open(newline="") as f: obs=list(csv.DictReader(f))
    z=analyze(plan,obs,intervals=a.intervals)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(z,indent=2,allow_nan=False)+"\n")
if __name__=="__main__":
    main()
