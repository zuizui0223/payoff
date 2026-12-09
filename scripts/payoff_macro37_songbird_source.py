#!/usr/bin/env python3
"""Fixed public Nemes et al. v1 source acquisition and schema only."""
import hashlib, json, sys, zipfile
from pathlib import Path
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import pyreadr

RID=10094686
PIN={
"1_nemes_et-al_mig_rate_mods_2023.R":"f6ce60d4140220c5c75788ec01d31db2",
"2_nemes_et-al_mig_timing_mods_2023.R":"a74a3ece8b0f34c2314d003da03939f0",
"nemes_et_al_bird_pheno_long_2023.RDS":"c65c21f43a5b3160ec0993835f8d8e61",
"nemes_et_al_bird_pheno_wide_2023.RDS":"aa4e2b6dfddc210889725a8f2cf44837",
"README_Nemes_DataS1.rtf":"8869ca0ebde23d46be323f69565e5743"}
MAX=1024*1024
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
source=out/"source";source.mkdir()
rec={"status":"HOLD","record":RID,"doi":"10.5281/zenodo.10094686","files":[],"requests":[],"model_fits":0,"score_rows":0}
def need(x,m):
    if not x: raise ValueError(m)
def write(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n")
def get(url,accept):
    need(urlparse(url).scheme=="https" and urlparse(url).hostname=="zenodo.org","unexpected URL")
    ev={"url":url};rec["requests"].append(ev)
    try:
        with urlopen(Request(url,headers={"User-Agent":"PAYOFF-B-public-data-audit/1.0","Accept":accept}),timeout=45) as response:
            ev["status"]=response.status
            need(urlparse(response.url).scheme=="https","non-HTTPS response")
            data=response.read(MAX+1)
            need(len(data)<=MAX,"source size exceeded")
            ev.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
            return data
    except HTTPError as e:
        ev["status"]=e.code
        raise
rc=0
try:
    raw=get("https://zenodo.org/api/records/"+str(RID),"application/json")
    j=json.loads(raw);write(out/"metadata.json",j)
    m=j["metadata"];need(str(j["id"])==str(RID) and j["doi"]==rec["doi"],"record mismatch")
    need("springing forward" in m["title"].lower() and m["publication_date"]=="2023-11-09","title/date mismatch")
    need(m["access_right"]=="open","not open")
    by={f["key"]:f for f in j["files"]};need(set(by)==set(PIN),"file manifest mismatch")
    for name,digest in PIN.items():
        f=by[name];need(f["checksum"]=="md5:"+digest and 0<int(f["size"])<=MAX,"pinned manifest mismatch")
        raw=get("https://zenodo.org/records/"+str(RID)+"/files/"+quote(name,safe="")+"?download=1","*/*")
        need(len(raw)==int(f["size"]) and hashlib.md5(raw).hexdigest()==digest,"member checksum mismatch")
        p=source/name;p.write_bytes(raw)
        row={"name":name,"bytes":len(raw),"md5":digest,"sha256":hashlib.sha256(raw).hexdigest()}
        if name.endswith(".RDS"):
            obj=pyreadr.read_r(str(p));need(len(obj)==1,"RDS object count")
            df=next(iter(obj.values()))
            row.update(rows=len(df),columns=[str(c) for c in df.columns],dtypes={str(k):str(v) for k,v in df.dtypes.items()})
            df.to_csv(out/(p.stem+".csv"),index=False)
        rec["files"].append(row)
    rec.update(status="SOURCE_READY_SCHEMA_ONLY",license=m.get("license"))
except Exception as e:
    rec.update(status="HOLD_SOURCE_OR_SCHEMA",reason=type(e).__name__+": "+str(e)[:300]);rc=2
write(out/"receipt.json",rec);print(json.dumps(rec,indent=2));sys.exit(rc)
