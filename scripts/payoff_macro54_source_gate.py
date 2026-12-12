#!/usr/bin/env python3
"""Public Dryad source identity/schema gate. No effect scores."""
import csv, hashlib, io, json, sys
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError

DOI="10.5061/dryad.44j0zpck5"
BASE="https://datadryad.org"
NAME="Little ringed plover reduced data.csv"
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
receipt={"doi":DOI,"status":"HOLD_SOURCE","requests":[],"effect_fits":0}
def save(n,x): (out/n).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def require(ok,msg):
    if not ok:raise ValueError(msg)
def get(url,accept="application/json",cap=2*1024*1024):
    require(urlparse(url).scheme=="https" and urlparse(url).hostname=="datadryad.org","not official Dryad URL")
    e={"url":url};receipt["requests"].append(e)
    try:
        with urlopen(Request(url,headers={"Accept":accept,"User-Agent":"PAYOFF-public-data-audit/1.0"}),timeout=35) as f:
            e["http"]=f.status;require(urlparse(f.url).scheme=="https","non-HTTPS redirect")
            b=f.read(cap+1);require(len(b)<=cap,"size cap");e.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest());return b
    except HTTPError as ex:
        e["http"]=ex.code;raise
def meta(url):return json.loads(get(url))
def link(j,k):return urljoin(BASE,j["_links"][k]["href"])
rc=2
try:
    ds=meta(BASE+"/api/v2/datasets/"+quote("doi:"+DOI,safe=""));save("dataset.json",ds)
    require("seasonal patterns and processes of migration" in ds["title"].lower(),"title mismatch")
    require(DOI in str(ds.get("identifier","")).lower(),"DOI mismatch")
    author=json.dumps(ds.get("authors",[]),ensure_ascii=False).lower()
    require("hedenstr" in author and "hedh" in author,"author mismatch")
    ver=meta(link(ds,"stash:version"));save("version.json",ver)
    receipt["version"]={k:ver.get(k) for k in ("id","versionNumber","versionStatus","publicationDate")}
    if str(ver.get("versionStatus","")).lower()!="published":
        # Public versions listing is an identity correction, not retrying denied bytes.
        # Do not obtain any file from the submitted version.
        vv=meta(link(ds,"stash:versions"));save("versions.json",vv)
        candidates=[v for v in vv.get("_embedded",{}).get("stash:versions",[]) if str(v.get("versionStatus","")).lower()=="published" and str(v.get("publicationDate",""))=="2024-04-24"]
        require(candidates,"no publicly listed published version matching date")
        pick=max(candidates,key=lambda v:int(v["versionNumber"]))
        ver=meta(link(pick,"self"));save("published_version.json",ver)
        require(ver.get("title")==ds.get("title") and ver.get("publicationDate")=="2024-04-24","published identity mismatch")
        receipt["version"]={**{k:ver.get(k) for k in ("id","versionNumber","versionStatus","publicationDate")},"url":link(ver,"self")}
    require(str(ver.get("versionStatus","")).lower()=="published","version not published")
    page=link(ver,"stash:files");files=[]
    for _ in range(20):
        j=meta(page);files+=j.get("_embedded",{}).get("stash:files",[])
        nxt=j.get("_links",{}).get("next")
        if not nxt:break
        page=urljoin(BASE,nxt["href"])
    else:raise ValueError("pagination cap")
    save("files.json",files)
    found=[f for f in files if str(f.get("path","")).split("/")[-1]==NAME]
    require(len(found)==1,"expected unique exact named file")
    f=found[0];receipt["file_metadata"]=f
    dig=str(f.get("digest",""));typ=str(f.get("digestType","")).lower().replace("-","")
    require(typ in ("md5","sha1","sha256","sha512") and len(dig)==hashlib.new(typ).digest_size*2,"unsupported advertised digest")
    require(0<int(f["size"])<=2*1024*1024,"file size gate")
    b=get(link(f,"stash:download"),"*/*")
    require(len(b)==int(f["size"]) and hashlib.new(typ,b).hexdigest().lower()==dig.lower(),"advertised digest/size mismatch")
    # Byte-preserving parsing for schema only; no row-level score or guessed dates.
    text=b.decode("utf-8-sig") if b.startswith(b"\xef\xbb\xbf") else b.decode("latin-1")
    dialect=csv.Sniffer().sniff(text[:8192],delimiters=",;\t")
    reader=csv.reader(io.StringIO(text,newline=""),dialect=dialect,strict=True)
    header=next(reader);width=len(header);rows=0;ragged=0
    for row in reader:
        if not row:continue
        rows+=1;ragged+=len(row)!=width
    (out/NAME).write_bytes(b)
    receipt.update(status="SOURCE_READY_SCHEMA_ONLY",sha256=hashlib.sha256(b).hexdigest(),header=header,delimiter=dialect.delimiter,rows=rows,ragged_rows=ragged)
    rc=0
except Exception as ex:
    receipt["reason"]=type(ex).__name__+": "+str(ex)[:300]
save("receipt.json",receipt);print(json.dumps(receipt,indent=2));sys.exit(rc)
