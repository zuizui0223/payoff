#!/usr/bin/env python3
"""Official public metadata only. No individual rows, code execution or alternate routes."""
import hashlib,json,sys
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import quote,urlparse
from urllib.error import HTTPError
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
receipt=dict(status='METADATA_ONLY',requests=[],effect_fits=0,source_rows_read=0)
def save(name,value): (out/name).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def get(name,url):
    entry={'name':name,'url':url};receipt['requests'].append(entry)
    try:
        assert urlparse(url).scheme=='https' and urlparse(url).hostname in ('zenodo.org','api.datacite.org')
        with urlopen(Request(url,headers={'Accept':'application/json','User-Agent':'PAYOFF-public-metadata-audit/1.0'}),timeout=20) as r:
            entry['http']=r.status
            assert urlparse(r.url).scheme=='https'
            raw=r.read(2*1024*1024+1);assert len(raw)<=2*1024*1024
        entry.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        j=json.loads(raw);save(name+'.json',j)
        return j,entry
    except HTTPError as e:entry.update(http=e.code,error=str(e)[:200])
    except Exception as e:entry.update(error=type(e).__name__+': '+str(e)[:200])
    return None,entry
j,e=get('zenodo_8108611','https://zenodo.org/api/records/8108611')
if j:
    m=j.get('metadata',{})
    e['record']={'id':j.get('id'),'doi':j.get('doi'),'title':m.get('title'),'access_right':m.get('access_right'),'license':m.get('license'),'creators':m.get('creators'),'files':[{k:x.get(k) for k in ('key','size','checksum','links')} for x in j.get('files',[])]}
    e['identity_ok']=str(j.get('id'))=='8108611' and 'price of being late' in str(m.get('title','')).lower() and any('bontekoe' in str(x.get('name','')).lower() for x in m.get('creators',[]))
for suffix in ('271','276','277'):
    doi='10.5441/001/1.'+suffix
    j,e=get('datacite_'+suffix,'https://api.datacite.org/dois/'+quote(doi,safe='/'))
    if j:
        a=j.get('data',{}).get('attributes',{});titles=[t.get('title','') for t in a.get('titles',[])]
        e['record']={k:a.get(k) for k in ('doi','titles','creators','rightsList','url','version','publicationYear','dates','sizes','formats')}
        e['identity_ok']=a.get('doi','').lower()==doi and any('price of being late' in t.lower() for t in titles)
receipt['status']='METADATA_READY_NO_ROWS' if len(receipt['requests'])==4 and all(e.get('identity_ok') for e in receipt['requests']) else 'HOLD_METADATA_INCOMPLETE'
save('receipt.json',receipt);print(json.dumps(receipt,indent=2,ensure_ascii=False))
