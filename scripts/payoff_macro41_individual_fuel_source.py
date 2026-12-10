#!/usr/bin/env python3
"""Macro41: pin public Herbert source and report schema; no new fits."""
import hashlib,json,sys,csv,io
from pathlib import Path
from urllib.parse import quote,urlparse
from urllib.request import Request,urlopen
from urllib.error import HTTPError
RID=6086268
PIN={"Herbert_etal_departure.csv":"58a87ff931b976d50e59f32ed71a1a74","Herbert_etal_duration.csv":"ed8f2d9de501bb5ad0c64cc343d8ae44","nb.csv":"6f3f9e4bb950e83bd56bebd9aec86e0e","README_Herbert_etal.docx":"0e3b0f214fcf040be1190e620d59c623"}
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
src=out/"source";src.mkdir()
rec={"status":"HOLD","record":RID,"files":[],"requests":[],"model_fits":0}
def need(b,m):
    if not b: raise ValueError(m)
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n",encoding="utf-8")
def get(url,accept,cap=1024*1024):
    need(urlparse(url).scheme=="https" and urlparse(url).hostname=="zenodo.org","unexpected initial host")
    ev={"url":url};rec["requests"].append(ev)
    try:
        with urlopen(Request(url,headers={"Accept":accept,"User-Agent":"PAYOFF-public-data-audit/1.0"}),timeout=45) as f:
            ev["status"]=f.status
            need(urlparse(f.url).scheme=="https","non-HTTPS redirect")
            raw=f.read(cap+1);need(len(raw)<=cap,"size limit")
            ev.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());return raw
    except HTTPError as e:
        ev["status"]=e.code;raise
rc=0
try:
    meta=json.loads(get("https://zenodo.org/api/records/"+str(RID),"application/json"));save(out/"metadata.json",meta)
    m=meta["metadata"]
    need(int(meta["id"])==RID and "migration tactics and connectivity" in m["title"].lower(),"record identity")
    need(str(m.get("access_right","")).lower()=="open","not open")
    need(any("herbert" in x.get("name","").lower() for x in m.get("creators",[])),"author mismatch")
    by={f["key"]:f for f in meta["files"]};need(set(by)==set(PIN),"manifest mismatch")
    for name,md5 in PIN.items():
        f=by[name];need(f["checksum"]=="md5:"+md5 and 0<int(f["size"])<=1024*1024,"pinned file mismatch")
    rec["metadata"]={"doi":meta.get("doi"),"title":m["title"],"publication_date":m.get("publication_date"),"license":m.get("license")}
    for name,md5 in PIN.items():
        raw=get("https://zenodo.org/records/"+str(RID)+"/files/"+quote(name,safe="")+"?download=1","*/*")
        need(len(raw)==int(by[name]["size"]) and hashlib.md5(raw).hexdigest()==md5,"member mismatch")
        (src/name).write_bytes(raw)
        row={"name":name,"bytes":len(raw),"md5":md5,"sha256":hashlib.sha256(raw).hexdigest()}
        if name.endswith(".csv"):
            text=raw.decode("latin-1");need(text.encode("latin-1")==raw,"byte roundtrip")
            reader=csv.reader(io.StringIO(text,newline=""),strict=True);header=next(reader)
            need(len(set(header))==len(header),"duplicate columns")
            n=0
            for x in reader:
                need(len(x)==len(header),"inconsistent width")
                n+=1
            row.update(headers=header,rows=n)
        rec["files"].append(row)
    rec["status"]="SOURCE_READY_SCHEMA_ONLY"
except Exception as e:
    rc=2;rec.update(status="HOLD_SOURCE",reason=type(e).__name__+": "+str(e)[:300])
save(out/"receipt.json",rec);print(json.dumps(rec,indent=2));sys.exit(rc)
