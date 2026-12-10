#!/usr/bin/env python3
"""Public DataONE metadata-only gate for exact paper-linked DOI. No data scores."""
import hashlib,json,sys,urllib.request,urllib.parse,urllib.error,xml.etree.ElementTree as ET
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
DOI='10.5063/F12J69B2'
rec={'status':'HOLD','source_doi':DOI,'effects_fitted':0,'requests':[],'metadata_files':[]}
def save():
    (out/'receipt.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n')
def get(url,cap=4000000):
    p=urllib.parse.urlparse(url)
    if p.scheme!='https' or p.hostname not in {'cn.dataone.org','knb.ecoinformatics.org'}:
        raise ValueError('Unexpected metadata endpoint')
    item={'url':url};rec['requests'].append(item)
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PAYOFF-public-metadata-audit/1.0','Accept':'*/*'}),timeout=30) as r:
            item['status']=r.status
            raw=r.read(cap+1)
            if len(raw)>cap:raise ValueError('metadata byte limit')
            item.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
            return raw
    except urllib.error.HTTPError as e:
        item['status']=e.code
        raise
try:
    q='identifier:("doi:'+DOI+'" OR "'+DOI+'")'
    u='https://cn.dataone.org/cn/v2/query/solr/?'+urllib.parse.urlencode({'q':q,'wt':'json','rows':30})
    raw=get(u);(out/'doi_search.json').write_bytes(raw)
    obj=json.loads(raw);docs=obj['response']['docs'];rec['hits']=obj['response']['numFound']
    # Exact identifier only, no guessing title/alternate release.
    candidates=[d for d in docs if d.get('id') in {DOI,'doi:'+DOI} or d.get('identifier') in (DOI,'doi:'+DOI)]
    if len(candidates)!=1:
        rec.update(status='HOLD_IDENTITY',reason='Expected exactly one DOI-identified DataONE record',candidate_ids=[d.get('id') for d in docs])
    else:
        d=candidates[0];rec['record']=d
        pid=d.get('id') or d.get('identifier');fmt=str(d.get('formatId',''))
        # Only metadata/resource map formats may be fetched.
        if not any(x in fmt.lower() for x in ['eml','ore','rdf','metadata']):
            raise ValueError('DOI record not a documented metadata format')
        raw=get('https://cn.dataone.org/cn/v2/resolve/'+urllib.parse.quote(pid,safe=''))
        (out/'doi_metadata.xml').write_bytes(raw)
        tree=ET.fromstring(raw)
        rec['metadata_files'].append({'identifier':pid,'format':fmt,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
        # Expose manifest fields for explicit subsequent file selection, not raw rows.
        rec['entity_names']=[e.text for e in tree.iter() if e.tag.split('}')[-1] in ('entityName','objectName','title') and e.text][:150]
        rec['links']=[e.text for e in tree.iter() if e.tag.split('}')[-1]=='url' and e.text][:150]
        rec['status']='METADATA_READY_ONLY'
except Exception as e:
    rec.update(status='HOLD_METADATA',reason=type(e).__name__+': '+str(e)[:400])
save();print(json.dumps(rec,indent=2))
