#!/usr/bin/env python3
"""Acquire a fixed public Zenodo release, hashes/schema only; no fitted outcomes."""
import argparse, csv, hashlib, io, json, sys
from pathlib import Path
from urllib.parse import urlparse, quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError

RID = 19821864
DOI = "10.5281/zenodo.19821864"
TITLE = "Data for Temporal links in avian migration schedules across the annual cycle"
PIN = {
 "Brlik_et_al_Temporal_links_Supplement_20260427.html": "70055230566b743dbf25698aac3e4c10",
 "dat1_2026-04-27.csv": "eb5aa082cf5c0a17f827a031f0513529",
 "dat2_2026-04-27.csv": "d7070a4fa45846be97a68c717cb1f284",
 "dat3_2026-04-27.csv": "8d85beb1adcd7a10f95a26fda3548bc0",
 "dat4_2026-04-27.csv": "a1761eb57ad179b339b1ee00f9eaa3f7",
}
MAX = 5 * 1024 * 1024
class Hold(Exception): pass
def need(ok, msg):
    if not ok: raise Hold(msg)
def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False)+"\n")
def get(url, events, accept):
    need(urlparse(url).scheme=="https" and urlparse(url).hostname=="zenodo.org","unexpected public URL")
    e={"url":url};events.append(e)
    try:
        with urlopen(Request(url, headers={"User-Agent":"PAYOFF-B-public-data-audit/1.0","Accept":accept}),timeout=60) as f:
            e["status"]=f.status
            need(urlparse(f.url).scheme=="https","non-HTTPS redirect")
            raw=f.read(MAX+1)
            need(len(raw)<=MAX,"fixed byte limit exceeded")
            e.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
            return raw
    except HTTPError as x:
        e["status"]=x.code
        raise Hold("HTTP "+str(x.code)+" (no retry)")
    except Hold: raise
    except Exception as x: raise Hold(type(x).__name__+" (no retry)")
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);args=p.parse_args()
    out=args.out;out.mkdir(parents=True,exist_ok=False);src=out/"source";src.mkdir()
    events=[];rec={"status":"HOLD","doi":DOI,"model_fits":0,"score_rows":0,"requests":events,"files":[]}
    rc=0
    try:
        raw=get("https://zenodo.org/api/records/"+str(RID),events,"application/json")
        meta=json.loads(raw);write(out/"metadata.json",meta);m=meta["metadata"]
        need(str(meta["id"])==str(RID) and str(meta["doi"])==DOI,"record identity mismatch")
        need(m["title"]==TITLE and m["publication_date"]=="2026-04-27","title/date mismatch")
        need(str(m.get("access_right","")).lower()=="open","record not marked open")
        by={f["key"]:f for f in meta["files"]}
        need(set(PIN)<=set(by),"missing advertised files")
        for name,md5 in PIN.items():
            f=by[name]
            need(f["checksum"]=="md5:"+md5,"source checksum differs: "+name)
            need(0<int(f["size"])<=MAX,"unexpected source size")
            # Both media types received HTTP 406 at the API content endpoint.
            # Use the ordinary public record-page download route documented by
            # Pooch's ZenodoDownloader and the published record's Files table.
            # Same pinned public record and checksum; no credentials, no retry
            # on any refusal. Not a retry of the rejected API content route.
            url="https://zenodo.org/records/"+str(RID)+"/files/"+quote(name,safe="")+"?download=1"
            raw=get(url,events,"*/*")
            need(len(raw)==int(f["size"]) and hashlib.md5(raw).hexdigest()==md5,"file size/digest mismatch")
            (src/name).write_bytes(raw)
            row={"name":name,"bytes":len(raw),"md5":md5,"sha256":hashlib.sha256(raw).hexdigest()}
            if name.endswith(".csv"):
                csvr=csv.reader(io.StringIO(raw.decode("utf-8-sig")))
                cols=next(csvr);need(len(set(cols))==len(cols),"duplicate headers")
                n=0
                for x in csvr:
                    need(len(x)==len(cols),"malformed record width")
                    n+=1
                row.update(headers=cols,rows=n)
            rec["files"].append(row)
        rec.update(status="SOURCE_READY_SCHEMA_ONLY",license=m.get("license"))
    except Exception as e:
        rec.update(status="HOLD_SOURCE_OR_SCHEMA",reason=type(e).__name__+": "+str(e)[:250])
        rc=2
    write(out/"receipt.json",rec)
    print(json.dumps(rec,indent=2))
    return rc
if __name__=="__main__": sys.exit(main())
