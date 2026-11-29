"""Public Dryad file authentication and schema-only intake. Never fit effects."""
import csv, hashlib, io, json, re, zipfile
from urllib.parse import quote, urljoin, urlparse
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from openpyxl import load_workbook

ROOT="https://datadryad.org"
SOURCES={
 "webster":("10.5061/dryad.rs3q8",["Webster (2016) Leader-follower data for DRYAD.xlsx"]),
 "ioannou":("10.5061/dryad.qj07b",["Online data Trials with uninformed.csv","Online data Distance from individual uninformed fish.csv"]),
 "mazue":("10.5061/dryad.bg79cnpfk",["Mazue_et_al_2023_Changes_in_movement_characteristics.xlsx","README.md"])
}
LIMIT=2_000_000
def fetch(url,limit=LIMIT):
    url=urljoin(ROOT,url)
    if urlparse(url).scheme!="https" or urlparse(url).hostname not in ("datadryad.org","zenodo.org"):
        raise ValueError("Unexpected public source host")
    req=Request(url,headers={"User-Agent":"PAYOFF-B-public-source-audit/1.0","Accept":"*/*"})
    with urlopen(req,timeout=30) as r:
        data=r.read(limit+1)
        if len(data)>limit: raise ValueError("File exceeds limit")
        return data
def get_json(url): return json.loads(fetch(url))
def href(d,k):
    return d.get("_links",{}).get(k,{}).get("href")
def schema(raw,name):
    if name.lower().endswith(".xlsx"):
        w=load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
        result=[]
        for sheet in w.worksheets:
            records=sheet.iter_rows(values_only=True)
            header=next(records,())
            counts=[0]*len(header); n=0
            for row in records:
                if all(v is None for v in row): continue
                n+=1
                for i,v in enumerate(row[:len(header)]):
                    counts[i]+=int(v is None)
            result.append(dict(sheet=sheet.title,first_row=[str(v) if v is not None else "" for v in header],
                               nonempty_rows_after_first=n,blank_counts_by_column=counts))
        return result
    if name.lower().endswith(".csv"):
        records=csv.reader(io.StringIO(raw.decode("utf-8-sig",errors="replace")))
        header=next(records,[]); counts=[0]*len(header); n=0; widths={}
        for row in records:
            if not any(row): continue
            n+=1; widths[str(len(row))]=widths.get(str(len(row)),0)+1
            for i in range(len(header)):
                counts[i]+=int(i>=len(row) or not row[i].strip())
        return [dict(first_row=header,nonempty_rows_after_first=n,blank_counts_by_column=counts,row_widths=widths)]
    return [{"schema":"documentation_only_no_data_values_exported"}]
def clean_error(e):
    if isinstance(e,HTTPError):return {"type":"HTTPError","status":e.code}
    return {"type":type(e).__name__,"message":str(e)[:300]}
def scan(doi,names):
    out={"doi":doi,"files":[],"status":"HOLD_METADATA"}
    try:
        d=get_json("/api/v2/datasets/"+quote("doi:"+doi,safe=""))
        vurl=href(d,"stash:version")
        if not vurl: raise ValueError("No official version link")
        v=get_json(vurl)
        fl=href(v,"stash:files")
        if not fl:raise ValueError("No official file list")
        f=get_json(fl)
        rows=f.get("_embedded",{}).get("stash:files",[])
        out.update(version_id=v.get("id"),version_link=vurl,manifest_files=len(rows))
    except Exception as e:
        out["error"]=clean_error(e);return out
    for name in names:
        row={"name":name}
        out["files"].append(row)
        found=[a for a in rows if (a.get("path") or a.get("filename"))==name]
        if len(found)!=1:
            row["status"]="HOLD_FILE_MATCH";continue
        a=found[0]
        fid=a.get("id")
        download=href(a,"stash:download")
        self_link=href(a,"self")
        if not download and self_link and re.fullmatch(r"/api/v2/files/\d+",self_link):
            download=self_link+"/download"
        if not download and fid: download="/api/v2/files/"+str(fid)+"/download"
        row["manifest_link_keys"]=sorted(a.get("_links",{}))
        row["official_download_link"]=download
        digest=a.get("digest")
        dtype=str(a.get("digestType") or a.get("digest_type") or "").lower().replace("-","")
        if not isinstance(digest,str): digest=None
        if not dtype and digest:
            dtype={32:"md5",40:"sha1",64:"sha256"}.get(len(digest),"")
        size=a.get("size")
        row.update(id=fid,expected_size=size,expected_digest=digest,digest_type=dtype,status="HOLD_ORIGINAL")
        try:
            if not digest or dtype not in ("md5","sha1","sha256") or not re.fullmatch("[0-9a-fA-F]+",digest):
                raise ValueError("No supported authoritative digest")
            if not isinstance(size,int) or not 0<size<=LIMIT:raise ValueError("Invalid original file size")
            raw=None
            if download and doi!="10.5061/dryad.bg79cnpfk":
                try:
                    raw=fetch(download)
                    row["transport"]="official_Dryad_file_link"
                except Exception as e:
                    row["dryad_download_error"]=clean_error(e)
            if raw is None and doi=="10.5061/dryad.bg79cnpfk":
                # Dryad dataset landing page explicitly links this public mirror.
                mirror=get_json("https://zenodo.org/api/records/7758496")
                manifest=mirror.get("files",[])
                row["mirror_record_files"]=[{"name":f.get("key"),"size":f.get("size")} for f in manifest]
                match=[f for f in manifest if f.get("key")==name or str(f.get("key","")).rsplit("/",1)[-1]==name]
                if len(match)==1:
                    raw=fetch(match[0]["links"]["self"])
                    row["transport"]="linked_Zenodo_7758496"
                elif len(match)==0:
                    # Some Dryad mirrors store the original members in a single public ZIP.
                    # No extract-to-disk, bounded archive and member reads, exact basename
                    # uniqueness, and authoritative Dryad digest still enforced below.
                    archives=[f for f in manifest if str(f.get("key","")).lower().endswith(".zip")
                              and isinstance(f.get("size"),int) and 0<f["size"]<=LIMIT]
                    if len(archives)==1:
                        zbytes=fetch(archives[0]["links"]["self"])
                        with zipfile.ZipFile(io.BytesIO(zbytes)) as z:
                            members=z.infolist()
                            row["mirror_zip_members"]=[{"name":i.filename,"size":i.file_size} for i in members[:100]]
                            matched=[i for i in members if i.filename.rsplit("/",1)[-1]==name
                                     and i.file_size==size and not i.is_dir()]
                            if len(matched)==1:
                                with z.open(matched[0]) as member:
                                    raw=member.read(LIMIT+1)
                                row["transport"]="linked_Zenodo_7758496_zip_member"
            if raw is None: raise ValueError("Official public original download unavailable")
            row["received_size"]=len(raw)
            row["received_sha256"]=hashlib.sha256(raw).hexdigest()
            if len(raw)!=size or hashlib.new(dtype,raw).hexdigest().lower()!=digest.lower():
                raise ValueError("Original digest/size mismatch")
            row["schema"]=schema(raw,name)
            row["status"]="VERIFIED_ORIGINAL_SCHEMA_ONLY"
        except Exception as e: row["error"]=clean_error(e)
    out["status"]="SCHEMA_ONLY_READY" if all(x["status"]=="VERIFIED_ORIGINAL_SCHEMA_ONLY" and "schema" in x for x in out["files"]) else "HOLD_ORIGINAL_OR_SCHEMA"
    return out
def main():
    out={"status":"SOURCE_ONLY_NO_OUTCOMES_FITTED","sources":{k:scan(*v) for k,v in SOURCES.items() if k=="mazue"},
         "direct_wave31_admitted":False,"raw_files_exported":False}
    p=Path("outputs/payoff_b_collective_source_gate.json");p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,indent=2,allow_nan=False))
if __name__=="__main__":main()
