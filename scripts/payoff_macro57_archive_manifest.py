#!/usr/bin/env python3
"""Follow public repository manifests and verify the article-linked code ZIP, never execute it."""
import hashlib,io,json,sys,zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from urllib.parse import urlparse,urljoin
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
rec=dict(status='SOURCE_SCHEMA_ONLY',requests=[],source_rows_read=0,individual_fits=0)
def get(name,url,accept,cap):
    e={'name':name,'url':url};rec['requests'].append(e)
    try:
        assert urlparse(url).scheme=='https' and urlparse(url).hostname in ('zenodo.org','datarepository.movebank.org')
        with urlopen(Request(url,headers={'Accept':accept,'User-Agent':'PAYOFF-public-data-audit/1.0'}),timeout=30) as f:
            e['http']=f.status;e['final_url']=f.url
            assert urlparse(f.url).scheme=='https';v=f.read(cap+1);assert len(v)<=cap
        e.update(bytes=len(v),sha256=hashlib.sha256(v).hexdigest());return v,e
    except HTTPError as x:e.update(http=x.code,error=str(x)[:200])
    except Exception as x:e.update(error=type(x).__name__+': '+str(x)[:200])
    return None,e
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[];self.meta=[];self.title=[];self.in_title=False;self.a=None
    def handle_starttag(self,t,attrs):
        d=dict(attrs)
        if t=='title':self.in_title=True
        if t=='a' and d.get('href'):self.a={'href':d['href'],'text':''}
        if t=='meta':self.meta.append(d)
    def handle_endtag(self,t):
        if t=='title':self.in_title=False
        if t=='a' and self.a:self.links.append(self.a);self.a=None
    def handle_data(self,s):
        if self.in_title:self.title.append(s)
        if self.a:self.a['text']+=s
# Article explicitly cites this exact record; abbreviated creator name was an overly strict initial check.
v,e=get('code_zip','https://zenodo.org/api/records/8108611/files/IrisDB/Delayed_migration_white_stork-Code.zip/content','application/octet-stream',62455)
if v is not None:
    try:
        assert len(v)==62455 and hashlib.md5(v).hexdigest()=='0eb11ef4af224c38f33c65cfcd4d7e5e'
        with zipfile.ZipFile(io.BytesIO(v)) as z:
            assert sum(x.file_size for x in z.infolist())<=4*1024*1024 and z.testzip() is None
            e['members']=[dict(name=x.filename,bytes=x.file_size,crc=x.CRC) for x in z.infolist()]
        (out/'author_code.zip').write_bytes(v)
        e['verified_advertised_md5']=True
    except Exception as x:e['error']=type(x).__name__+': '+str(x)[:200]
for group,handle in [('control','1627'),('delayed','1632'),('natural','1633')]:
    v,e=get(group,'https://datarepository.movebank.org/handle/10255/move.'+handle,'text/html',2*1024*1024)
    if v is not None:
        (out/(group+'.html')).write_bytes(v)
        p=Page();p.feed(v.decode('utf-8','replace'));e['title']=''.join(p.title).strip()
        e['metadata']=[x for x in p.meta if any(t in str(x.get('name','')).lower() for t in ('dc.','citation_','dcterms.'))]
        e['candidate_file_links']=[{'url':urljoin(e['final_url'],x['href']),'label':' '.join(x['text'].split())} for x in p.links if any(t in x['href'].lower() for t in ('bitstream','/download','/files/','.csv','.zip'))]
(out/'receipt.json').write_text(json.dumps(rec,indent=2,sort_keys=True,allow_nan=False)+'\n');print(json.dumps(rec,indent=2))
