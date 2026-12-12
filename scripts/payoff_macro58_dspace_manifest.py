#!/usr/bin/env python3
"""Official public DSpace REST metadata only; no bitstream contents."""
import hashlib,json,sys
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode,urljoin,urlparse
from urllib.error import HTTPError

HOST='datarepository.movebank.org'
ROOT='https://'+HOST+'/server/api'
PIN={'control':('10255/move.1627','10.5441/001/1.271','[control birds]'),
     'delayed':('10255/move.1632','10.5441/001/1.276','[delayed birds]'),
     'natural':('10255/move.1633','10.5441/001/1.277','[naturally-timed birds]')}
PREFIX='Data from: The price of being late: short- and long-term consequences of a delayed migration timing '
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
rec={'status':'HOLD_PUBLIC_MANIFEST','requests':[],'groups':{},'raw_rows':0,'individual_fits':0}
def need(x,msg):
    if not x:raise ValueError(msg)
def save(name,x):(out/(name+'.json')).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def get(name,url):
    parsed=urlparse(url);need(parsed.scheme=='https' and parsed.hostname==HOST and parsed.path.startswith('/server/api/'),'not official REST metadata path')
    need(not parsed.path.endswith('/content'),'bitstream contents forbidden in this gate')
    e={'name':name,'url':url};rec['requests'].append(e)
    try:
        with urlopen(Request(url,headers={'Accept':'application/hal+json, application/json','User-Agent':'PAYOFF-public-metadata/1.0'}),timeout=25) as f:
            e['http']=f.status;e['final_url']=f.url
            p=urlparse(f.url);need(p.scheme=='https' and p.hostname==HOST,'unexpected redirect host')
            raw=f.read(4*1024*1024+1);need(len(raw)<=4*1024*1024,'metadata cap')
        e.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());j=json.loads(raw);save(name,j);return j
    except HTTPError as x:e['http']=x.code;raise
def link(obj,rel):
    return urljoin(ROOT+'/',obj['_links'][rel]['href'])
def values(obj,key):return [str(x.get('value','')) for x in obj.get('metadata',{}).get(key,[])]
def pages(name,url,embedded):
    result=[]
    for k in range(10):
        j=get(name+'_'+str(k),url);need(embedded in j.get('_embedded',{}),'missing HAL collection');result.extend(j['_embedded'][embedded])
        if 'next' not in j.get('_links',{}):return result
        url=link(j,'next')
    raise ValueError('pagination cap')
try:
    query=urlencode({'query':'"The price of being late"','size':100})
    j=get('search',ROOT+'/discover/search/objects?'+query)
    sr=j.get('_embedded',{}).get('searchResult',{})
    hits=sr.get('_embedded',{}).get('objects',[])
    need(hits and 'next' not in sr.get('_links',{}),'search incomplete or empty')
    objects=[h.get('_embedded',{}).get('indexableObject',{}) for h in hits]
    for g,(handle,doi,suffix) in PIN.items():
        found=[x for x in objects if x.get('handle')==handle]
        need(len(found)==1,'unique exact handle absent: '+g)
        item=get(g+'_item',link(found[0],'self'))
        need(item.get('handle')==handle and PREFIX+suffix in values(item,'dc.title'),'item title/handle mismatch: '+g)
        ids=values(item,'dc.identifier.doi')+values(item,'dc.identifier.uri')+values(item,'dc.identifier')
        need(any(doi.lower() in x.lower() for x in ids),'DOI mismatch: '+g)
        rights=values(item,'dc.rights')+values(item,'dc.rights.uri')
        need(any('cc0' in x.lower() or 'publicdomain/zero/1.0' in x.lower() or 'creative commons zero' in x.lower() for x in rights),'CC0 metadata not verified: '+g)
        bs=pages(g+'_bundles',link(item,'bundles'),'bundles')
        original=[x for x in bs if x.get('name')=='ORIGINAL'];need(len(original)==1,'ORIGINAL bundle gate')
        fs=pages(g+'_bitstreams',link(original[0],'bitstreams'),'bitstreams')
        need(len(fs)>0,'empty original bundle')
        files=[]
        for f in fs:
            files.append({k:f.get(k) for k in ('id','uuid','name','sizeBytes','checkSum','bundleName','_links')})
        rec['groups'][g]={'handle':handle,'doi':doi,'uuid':item.get('uuid'),'title':values(item,'dc.title'),'rights':rights,'files':files}
    rec['status']='PUBLIC_MANIFEST_READY_NO_ROWS'
except Exception as e:
    rec['reason']=type(e).__name__+': '+str(e)[:400]
save('receipt',rec);print(json.dumps(rec,indent=2,ensure_ascii=False))
