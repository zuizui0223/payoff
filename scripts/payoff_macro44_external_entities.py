#!/usr/bin/env python3
"""Exact EML-declared KNB entities: discover pinned object checksums, then schema-only acquisition."""
import hashlib,json,sys,urllib.request,urllib.parse,urllib.error,csv,io,xml.etree.ElementTree as ET
from pathlib import Path
PINS={
'phenologyData.csv':'urn:uuid:e6eb301e-3301-454f-98b1-f43e82f2a698',
'lifeHistoryData.csv':'urn:uuid:108f229c-ebeb-4a3e-8ad9-10fa47bfaece',
'taxonomicData.csv':'urn:uuid:6e32c5b6-94d4-480c-824c-0515d5771e2f',
'simulationKnownVsRandom.R':'urn:uuid:c996129d-d1ab-4c30-8b5a-2968fbe7ea96'}
DOI='doi:10.5063/F12J69B2'
PIN_MD5={'phenologyData.csv':'5dc81a0fa263d5dd601ec27a109383ed','lifeHistoryData.csv':'b72c042fd027751551e5c668527457bb','taxonomicData.csv':'d88a80df3ffbe600e5fc3db6101f76db','simulationKnownVsRandom.R':'3e9b8abe23f885847a977297d68a7f49'}
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
rec={'status':'HOLD','effects_fitted':0,'files':[],'requests':[]}
def get(url,cap=16000000):
    item={'url':url};rec['requests'].append(item)
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PAYOFF-public-data-audit/1.0','Accept':'*/*'}),timeout=45) as f:
            item['status']=f.status; b=f.read(cap+1)
            if len(b)>cap:raise ValueError('byte cap')
            item.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest());return b
    except urllib.error.HTTPError as e:
        item['status']=e.code;raise
try:
    q='identifier:('+' OR '.join('"'+v+'"' for v in PINS.values())+')'
    u='https://cn.dataone.org/cn/v2/query/solr/?'+urllib.parse.urlencode({'q':q,'wt':'json','rows':10})
    raw=get(u);(out/'member_manifest.json').write_bytes(raw)
    docs=json.loads(raw)['response']['docs'];by={d['id']:d for d in docs}
    # Original multi-identifier index omitted the exact phenology PID.
    # Check only the missing pinned object's authoritative system metadata.
    assert set(by).issubset(set(PINS.values()))
    for name,pid in PINS.items():
        if pid in by:continue
        meta=get('https://knb.ecoinformatics.org/knb/d1/mn/v2/meta/'+urllib.parse.quote(pid,safe=''))
        (out/'missing_index_system_metadata.xml').write_bytes(meta)
        t=ET.fromstring(meta)
        def vals(k):return [x.text for x in t.iter() if x.tag.split('}')[-1]==k]
        assert vals('identifier')==[pid],vals('identifier')
        assert 'public' in vals('subject') and 'read' in vals('permission'),'not public'
        assert vals('archived')==['false'],'archived'
        assert vals('fileName')==[name] and vals('formatId')==['text/csv']
        assert vals('authoritativeMemberNode')==['urn:node:KNB']
        chk=next(x for x in t.iter() if x.tag.split('}')[-1]=='checksum')
        # Membership and filename were established by the exact checksum-verified EML.
        by[pid]={'id':pid,'fileName':name,'isPublic':True,'archived':False,'isDocumentedBy':[DOI],
                 'checksumAlgorithm':chk.attrib['algorithm'],'checksum':chk.text,'size':int(vals('size')[0]),
                 'identity_basis':'EML member id plus authoritative system metadata, absent in search index'}
    assert set(by)==set(PINS.values())
    for name,pid in PINS.items():
        d=by[pid]
        assert d['isPublic'] is True and not d.get('archived',False)
        assert d['fileName']==name,(name,d['fileName'])
        assert DOI in d.get('isDocumentedBy',[]),(pid,'not linked to pinned DOI')
        assert d['checksumAlgorithm']=='MD5' and d['checksum']==PIN_MD5[name],(name,'source checksum drift')
    src=out/'source';src.mkdir()
    for name,pid in PINS.items():
        d=by[pid]
        raw=get(('https://knb.ecoinformatics.org/knb/d1/mn/v2/object/' if name=='phenologyData.csv' else 'https://cn.dataone.org/cn/v2/resolve/')+urllib.parse.quote(pid,safe=''))
        digest=hashlib.new(d['checksumAlgorithm'].lower().replace('-',''),raw).hexdigest()
        assert digest.lower()==d['checksum'].lower(),(name,'checksum mismatch')
        (src/name).write_bytes(raw)
        row={'identity_basis':d.get('identity_basis','search index and EML member'),'name':name,'pid':pid,'bytes':len(raw),'provider_checksum':d['checksum'],'algorithm':d['checksumAlgorithm'],'indexed_size':d.get('size'),'sha256':hashlib.sha256(raw).hexdigest()}
        if name.endswith('.csv'):
            txt=raw.decode('utf-8-sig');reader=csv.reader(io.StringIO(txt,newline=''))
            h=next(reader);n=0;bad=0
            for rr in reader:
                n+=1;bad+=len(rr)!=len(h)
            row.update(headers=h,rows=n,width_mismatch=bad)
            assert bad==0
        rec['files'].append(row)
    rec['status']='SOURCE_READY_SCHEMA_ONLY'
except Exception as e:
    rec.update(status='HOLD_SOURCE',reason=type(e).__name__+': '+str(e)[:400])
(out/'receipt.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n');print(json.dumps(rec,indent=2))
