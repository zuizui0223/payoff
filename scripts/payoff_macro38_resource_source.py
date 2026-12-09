#!/usr/bin/env python3
"""Retrieve public Figshare version and bounded files; schema/byte audit only."""
import hashlib,json,sys,re,csv,io,zipfile
from pathlib import Path,PurePosixPath
from urllib.request import Request,urlopen
from urllib.parse import urlparse
from urllib.error import HTTPError
ID=28660718
API="https://api.figshare.com/v2/articles/"+str(ID)
DOI="10.6084/m9.figshare.28660718"
MAX=20*1024*1024
TOTAL=50*1024*1024
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
src=out/"source";src.mkdir()
rec={"status":"HOLD","doi":DOI,"files":[],"requests":[],"skipped":[],"model_fits":0,"score_rows":0}
def need(ok,msg):
    if not ok: raise ValueError(msg)
def save(p,obj): p.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
def get(url,limit,accept):
    host=urlparse(url).hostname or ""
    need(urlparse(url).scheme=="https" and (host=="api.figshare.com" or host=="figshare.com" or host.endswith(".figshare.com")),"unexpected initial public URL")
    e={"url":url};rec["requests"].append(e)
    try:
        with urlopen(Request(url,headers={"User-Agent":"PAYOFF-B-public-data-audit/1.0","Accept":accept}),timeout=60) as f:
            e["status"]=f.status
            need(urlparse(f.url).scheme=="https","non-HTTPS response")
            raw=f.read(limit+1)
            need(len(raw)<=limit,"size budget exceeded")
            e.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
            return raw
    except HTTPError as ex:
        e["status"]=ex.code;raise
def identity(m):
    need(m["id"]==ID and str(m["doi"]).lower().split(".v")[0]==DOI,"article identity mismatch")
    need("food availability" in m["title"].lower() and "earlier departure" in m["title"].lower(),"title mismatch")
    need(any("lameris" in a.get("full_name","").lower() for a in m["authors"]),"author mismatch")
    need(not m.get("is_embargoed",False) and not m.get("is_confidential",False),"source not public")
rc=0
try:
    latest=json.loads(get(API,2*1024*1024,"application/json"))
    identity(latest)
    version=2
    need(int(latest["version"])==version,"published version changed")
    m=json.loads(get(API+"/versions/"+str(version),2*1024*1024,"application/json"))
    identity(m);need(int(m["version"])==version,"version mismatch")
    save(out/"metadata.json",m)
    manifest=[{k:f.get(k) for k in ("id","name","size","computed_md5","supplied_md5","download_url")} for f in m["files"]]
    need(len(manifest)>0 and len(set(f["name"] for f in manifest))==len(manifest),"ambiguous manifest")
    save(out/"manifest.json",{"article_id":ID,"version":version,"doi":m["doi"],"files":manifest,"license":m.get("license")})
    rec.update(version=version,version_doi=m["doi"],title=m["title"],license=m.get("license"))
    pinned={
        "4.combined_data.csv":(53244101,24894,"ebaba30449b973fabae4d69d0a4f5195"),
        "5.determine_onsets.R":(53244104,25594,"21a6cc718d7f2cc513d072b3a20ea229"),
        "6.statistical_analyses.R":(53244107,58726,"5ddfdb9fc05e2ad20f1b9b069340dd73"),
        "README.txt":(53244110,4654,"a68e82264362e0c9faf92a450284d974"),
        "1.biometric_data.csv":(53244113,254639,"858a4a1c259852dc45dbceda7fbd40a3"),
    }
    need(m.get("is_public") and not m.get("download_disabled"),"not publicly downloadable")
    need(set(pinned)<=set(f["name"] for f in manifest),"required members missing")
    total=0
    for f in manifest:
        name=f["name"];size=int(f["size"])
        need(name==PurePosixPath(name).name and name not in (".",".."),"unsafe file name")
        if name not in pinned:
            rec["skipped"].append({"name":name,"bytes":size,"reason":"raw telemetry not needed for fixed summary-table analysis"})
            continue
        need((int(f["id"]),size,f["computed_md5"])==pinned[name],"pinned v2 member mismatch")
        if size>MAX or total+size>TOTAL:
            rec["skipped"].append({"name":name,"bytes":size,"reason":"bounded source budget"});continue
        need(0<size<=MAX and f["download_url"],"invalid source member")
        raw=get(f["download_url"],size,"*/*")
        md5=hashlib.md5(raw).hexdigest()
        need(len(raw)==size,"file length mismatch")
        checks=[f[k] for k in ("computed_md5","supplied_md5") if f.get(k)]
        need(checks and all(x.lower()==md5 for x in checks),"MD5 mismatch/missing")
        (src/name).write_bytes(raw);total+=size
        row={"name":name,"id":f["id"],"bytes":size,"md5":md5,"sha256":hashlib.sha256(raw).hexdigest()}
        if zipfile.is_zipfile(io.BytesIO(raw)):
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                row["archive_members"]=[{"name":x.filename,"bytes":x.file_size} for x in z.infolist()[:200]]
                row["archive_member_count"]=len(z.infolist())
        rec["files"].append(row)
    need(len(rec["files"])==len(pinned),"incomplete required files")
    rec["status"]="SOURCE_READY_SCHEMA_ONLY"
except Exception as e:
    rec.update(status="HOLD_SOURCE",reason=type(e).__name__+": "+str(e)[:300]);rc=2
save(out/"receipt.json",rec);print(json.dumps(rec,indent=2));sys.exit(rc)
