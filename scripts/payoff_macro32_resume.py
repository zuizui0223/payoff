#!/usr/bin/env python3
"""Resume the pinned open Zenodo acquisition without repeating successful downloads."""
import argparse
import collections
import csv
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path
from urllib.parse import quote
import payoff_macro32_global_tracking_gate as g

PREVIOUS_SHA = "8bf2fe108e5effca358143739bf6d2b010d076040055753587f97fd7c6423844"
PREVIOUS_NAMES = ("Brlik_et_al_Temporal_links_Supplement_20260427.html", "dat1_2026-04-27.csv")

def audit(raw, name):
    r = {"name": name, "bytes": len(raw), "md5": hashlib.md5(raw).hexdigest(),
         "sha256": hashlib.sha256(raw).hexdigest()}
    if name.endswith(".csv"):
        # Reversible byte mapping, NOT a claim about the original encoding.
        # Only ASCII analysis columns will enter the later analysis.
        s = raw.decode("latin-1")
        g.need(s.encode("latin-1") == raw, "byte roundtrip")
        reader = csv.reader(io.StringIO(s, newline=""), strict=True)
        cols = next(reader)
        g.need(len(set(cols)) == len(cols) and all(x.isascii() for x in cols), "invalid headers")
        n = 0
        counts = collections.Counter()
        for row in reader:
            g.need(len(row) == len(cols), "malformed row width")
            n += 1
            counts.update(k for k,v in zip(cols,row) if not v.isascii())
        r.update(headers=cols, rows=n, non_ascii_field_counts=dict(counts),
                 encoding_transport="Latin-1 reversible bytes; no non-ASCII analysis inputs admitted")
    return r

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--previous", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    out = a.out
    out.mkdir(parents=True, exist_ok=False)
    src = out/"source"; src.mkdir()
    requests = []
    rec = {"status":"HOLD", "doi":g.DOI, "previous_artifact":16271482102,
           "previous_sha256":PREVIOUS_SHA,"requests":requests,"files":[],
           "model_fits":0,"score_rows":0}
    rc=0
    try:
        g.need(hashlib.sha256(a.previous.read_bytes()).hexdigest() == PREVIOUS_SHA,"previous archive hash")
        with zipfile.ZipFile(a.previous) as z:
            g.need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())), "previous archive CRC")
            meta=json.loads(z.read("metadata.json")); m=meta["metadata"]
            g.need(str(meta["id"])==str(g.RID) and meta["doi"]==g.DOI
                   and m["title"]==g.TITLE and m["publication_date"]=="2026-04-27"
                   and m["access_right"]=="open", "public release identity")
            g.write(out/"metadata.json",meta)
            by={f["key"]:f for f in meta["files"]}
            g.need(set(by)==set(g.PIN),"unexpected release manifest")
            for name, md5 in g.PIN.items():
                f=by[name]
                g.need(f["checksum"]=="md5:"+md5 and 0<int(f["size"])<=g.MAX, "manifest mismatch")
                if name in PREVIOUS_NAMES:
                    raw=z.read("source/"+name)
                    provenance="verified previous artifact"
                else:
                    raw=g.get("https://zenodo.org/records/"+str(g.RID)+"/files/"+quote(name,safe="")+"?download=1",requests,"*/*")
                    provenance="ordinary public file download"
                g.need(len(raw)==int(f["size"]) and hashlib.md5(raw).hexdigest()==md5,"member size/digest mismatch "+name)
                (src/name).write_bytes(raw)
                row=audit(raw,name)
                row["provenance"]=provenance
                rec["files"].append(row)
            rec.update(status="SOURCE_READY_SCHEMA_ONLY",license=m.get("license"))
    except Exception as e:
        rec.update(status="HOLD_SOURCE_OR_SCHEMA",reason=type(e).__name__+": "+str(e)[:250])
        rc=2
    g.write(out/"receipt.json",rec)
    print(json.dumps(rec,indent=2))
    return rc

if __name__=="__main__": sys.exit(main())
