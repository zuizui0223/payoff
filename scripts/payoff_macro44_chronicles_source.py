#!/usr/bin/env python3
import hashlib,io,json,sys,urllib.request,urllib.error,zipfile,csv
from pathlib import Path
p=Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=False)
name='chronicle-of-nature-calendar.v1.0.5.zip'
rec={'status':'HOLD_SOURCE','effects_fitted':0,'doi':'10.5281/zenodo.3607556','requests':[]}
try:
    u='https://zenodo.org/records/3607556/files/'+name+'?download=1'
    v={'url':u};rec['requests'].append(v)
    with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'PAYOFF-source-audit/1.0','Accept':'*/*'}),timeout=60) as r:
        v['status']=r.status;raw=r.read(10000001)
    assert len(raw)<=10000000 and hashlib.md5(raw).hexdigest()=='7b9beb189f07a25a656bbff834ae57f4'
    v.update(bytes=len(raw),md5=hashlib.md5(raw).hexdigest(),sha256=hashlib.sha256(raw).hexdigest())
    (p/name).write_bytes(raw)
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
    members=[]
    for f in z.infolist():
        if f.is_dir():continue
        assert f.file_size<200000000
        b=z.read(f)
        row={'name':f.filename,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
        if f.filename.lower().endswith('.csv'):
            text=b.decode('utf-8-sig')
            dialect=csv.Sniffer().sniff(text[:8192],delimiters=',;\t')
            reader=csv.reader(io.StringIO(text,newline=''),dialect)
            h=next(reader);n=sum(1 for _ in reader)
            row.update(headers=h,rows=n,delimiter=dialect.delimiter)
        members.append(row)
    rec.update(status='SOURCE_READY_SCHEMA_ONLY',members=members)
except urllib.error.HTTPError as e:
    rec['requests'][-1]['status']=e.code;rec['reason']=str(e)
except Exception as e:
    rec['reason']=type(e).__name__+': '+str(e)[:300]
(p/'receipt.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n');print(json.dumps(rec,indent=2))
