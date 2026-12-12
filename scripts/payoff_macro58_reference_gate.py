#!/usr/bin/env python3
"""Pinned, small reference tables and README gate. No GPS or outcome fits."""
import csv, hashlib, io, json, sys
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlparse

PINS={
'control':[
('reference.csv','b9f94012-946f-4a4e-b615-287c99afa8b6',11118,'aa24cd726ec7ebed356807d5d9bf8353'),
('README.txt','3565ceec-e78e-47ef-83b7-f464f94e7959',25310,'28d4af7ed48e0e695100143ac2aaec52')],
'delayed':[
('reference.csv','d9882262-3f54-47ab-b252-9d9f64f10235',20220,'a7d305b69ec81cb47f2384092c49ba93'),
('README.txt','ab743c1f-c928-40cb-b85d-840590a34d78',25651,'6609b9f7b93958603d6d76379321d730')],
'natural':[
('reference.csv','60c4d150-b63f-40aa-8a34-6cb86c0bf084',50598,'e6d10784f635367300cd7a380e79c83a'),
('README.txt','73202f19-a973-4514-b9d0-8a02bbe17904',26647,'0acb010d423c562063c79095191cdaaa')]
}
HOST='datarepository.movebank.org';BASE='https://'+HOST+'/server/api/core/bitstreams/'
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
rec=dict(status='HOLD_REFERENCE',manifest_sha256='97ca340cd09b74826d3ecd8c53323fe7ac8fb6eef6c6d1846b851920ffaf5d31',files=[],gps_rows=0,individual_outcome_fits=0)
def need(x,msg):
    if not x:raise ValueError(msg)
try:
    for group,files in PINS.items():
        for name,uuid,size,md5 in files:
            url=BASE+uuid+'/content';e=dict(group=group,name=name,uuid=uuid,expected_bytes=size,expected_md5=md5);rec['files'].append(e)
            try:
                with urlopen(Request(url,headers={'Accept':'*/*','User-Agent':'PAYOFF-public-data/1.0'}),timeout=45) as r:
                    e['http']=r.status;need(urlparse(r.url).scheme=='https' and urlparse(r.url).hostname==HOST,'unexpected redirect')
                    b=r.read(size+1)
            except HTTPError as ex:e['http']=ex.code;raise
            need(len(b)==size and hashlib.md5(b).hexdigest()==md5,'manifest checksum mismatch')
            e.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),md5_verified=True)
            p=out/(group+'_'+name);p.write_bytes(b)
            if name.endswith('.csv'):
                text=b.decode('utf-8-sig');reader=csv.reader(io.StringIO(text,newline=''),strict=True);header=next(reader);raw=list(reader)
                rows=[x for x in raw if x and any(v.strip() for v in x)]
                e.update(header=header,n_rows=len(rows),blank_records=len(raw)-len(rows),ragged=sum(len(x)!=len(header) for x in rows))
                need(e['ragged']==0 and len(set(header))==len(header),'nonblank ragged or duplicate column')
                for k in ('animal-id','tag-id','deployment-id','animal-taxon','animal-life-stage','deploy-on-date'):
                    need(k in header,'missing column: '+k)
                if group in ('control','delayed'):
                    expected={'control':19,'delayed':40}[group]
                    need(len(rows)==expected,'reference roster count mismatch')
                    for k in ('animal-id','tag-id','deployment-id'):
                        vals=[x[header.index(k)] for x in rows]
                        need(all(v.strip() for v in vals) and len(set(vals))==expected,'roster identity mismatch: '+k)
                    need(all(x[header.index('animal-taxon')]=='Ciconia ciconia' and x[header.index('animal-life-stage')]=='Juvenile' for x in rows),'roster species/stage mismatch')
    rec['status']='REFERENCE_AND_README_READY_NO_GPS'
except Exception as e:rec['reason']=type(e).__name__+': '+str(e)[:400]
(out/'receipt.json').write_text(json.dumps(rec,indent=2,sort_keys=True,allow_nan=False)+'\n');print(json.dumps(rec,indent=2))
