"""Synthetic check or complete-block CSV analysis. Standard library, Python 3.10+."""
import csv
import json
import sys
from math import isfinite, isclose, sqrt
from itertools import product
from statistics import fmean, stdev

CELLS = tuple(product("rt", "NUS"))
FIELDS = ("block", "bound", "arm", "unit", "date_a", "date_b", "m", "n", "b")


def estimate(rows):
    blocks, seen = {}, set()
    for row in rows:
        block, bound, arm, unit = (row[k].strip() for k in FIELDS[:4])
        cell = bound, arm
        if not block or not unit or unit in seen or cell not in CELLS:
            raise ValueError("Missing block, invalid arm or missing/reused unit")
        seen.add(unit)
        a, z, m, n, b = (float(row[k]) for k in FIELDS[4:])
        if not all(map(isfinite, (a, z, m, n, b))):
            raise ValueError("Missing or nonfinite input")
        meta, gaps = blocks.setdefault(block, ({}, {c: [] for c in CELLS}))
        if meta.setdefault("forecast", (m, n)) != (m, n) or meta.setdefault(bound, b) != b:
            raise ValueError("Forecast or bound varies within matched conditions")
        gaps[cell].append(a-z)
    if not blocks:
        raise ValueError("Empty input")
    out = []
    for meta, gaps in blocks.values():
        if min(map(len, gaps.values())) < 2 or meta["r"] > meta["t"]:
            raise ValueError("Incomplete replication or reversed bounds")
        m, n = meta["forecast"]
        result = {}
        for (bound, arm), x in gaps.items():
            b = meta[bound]
            d = max(b, n)-max(b, m) if arm == "U" else 0
            count = len(x)
            raw = fmean(v*v for v in x)
            cross = (sum(x)**2-count*raw)/(count*(count-1))
            prefix = bound+arm+"_"
            result.update({prefix+"raw": raw, prefix+"cross": cross,
                           prefix+"pred": d*d, prefix+"mean_gap": fmean(x),
                           prefix+"residual": cross-2*d*fmean(x)+d*d})
        for kind in ("raw", "cross", "pred"):
            result["J_"+kind] = sum(s*result[c+"_"+kind]
                                     for c, s in zip(("rU","rS","tU","tS"),(1,-1,-1,1)))
        out.append(result)
    return {"blocks": len(out), "mean": {k:fmean(r[k] for r in out) for k in out[0]},
            "iid_block_se": {k:stdev(r[k] for r in out)/sqrt(len(out)) if len(out)>1 else None
                             for k in out[0]}}


def example(q, amplitude, mode, reps=2):
    # Enumerate the cue and all replicate signs. Each block has six matched cells.
    for i, signs in enumerate(product((-1, 1), repeat=reps+1)):
        n = 120 + signs[0]*10*(2*q-1)
        for bound, arm in CELLS:
            b = 110 if bound=="r" else 125
            u, v = max(b,120), max(b,n)
            for j in range(reps):
                a, z = {"N":(u,u), "U":(v,u), "S":(v,v)}[arm]
                if bound+arm=="rS":
                    a += amplitude*signs[1 if mode=="common" else j+1]
                if mode=="swap" and arm=="U":
                    a, z = z, a
                yield dict(zip(FIELDS,(str(i),bound,arm,f"{i}-{bound}{arm}-{j}",a,z,120,n,b)))


def check():
    output = []
    for q, amp, mode, reps in [(.9,0,"independent",2), (.9,8,"independent",2),
                               (.6,3,"independent",3), (.6,3,"common",3), (.9,0,"swap",2)]:
        rows = list(example(q,amp,mode,reps))
        means = estimate(rows)["mean"]
        j = 59.5 if q==.9 else 4
        expected = (j, j-amp**2, j-(amp**2 if mode=="common" else 0),
                    256 if mode=="swap" else 0, amp**2 if mode=="common" else 0)
        keys = ("J_pred","J_raw","J_cross","rU_residual","rS_residual")
        for key, value in zip(keys, expected):
            if not isclose(means[key],value,abs_tol=1e-10):
                raise AssertionError((key, means[key], value))
        output.append(dict(q=q, amplitude=amp, mode=mode, reps=reps,
                           **{k:round(means[k],10) for k in keys}))
    for bad in ([],rows[1:],rows+[rows[0]],rows[:-1]+[dict(rows[-1],b=100)],
                rows[:-1]+[dict(rows[-1],n=1)],rows[:-1]+[dict(rows[-1],date_b="nan")]):
        try:
            estimate(bad)
        except ValueError:
            continue
        raise AssertionError("invalid fixture accepted")
    return {"synthetic_only":True, "moment_checks":25, "invalid_inputs_rejected":6, "cases":output}


if __name__ == "__main__":
    if len(sys.argv)==1:
        report = check()
    elif len(sys.argv)==2:
        with open(sys.argv[1], newline="", encoding="utf-8-sig") as f:
            report = estimate(csv.DictReader(f))
    else:
        raise SystemExit("Usage: python macro69.py [complete_blocks.csv]")
    print(json.dumps(report, indent=2, allow_nan=False))
