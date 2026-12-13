#!/usr/bin/env python3
"""Download and reduce exactly one pinned public GPS shard, without effect scoring."""
import csv,hashlib,io,json,re,sys,tempfile,zipfile
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from urllib.parse import urlparse
import numpy as np
import pandas as pd
HOST='datarepository.movebank.org'
URL='https://'+HOST+'/server/api/core/bitstreams/'
PINS={
 'control':('control','b48c5195-104f-4324-bfd5-62de9e4e90ee',289189615,'23b8a2663975798173757aa41061e7d9'),
 'delayed1':('delayed','bfe441f5-ad74-46b0-9204-ca98163be884',297340370,'fc729bac3f25dd67da12f3f38f54a2dc'),
 'delayed2':('delayed','0714f72b-4dd0-44ea-8fdc-20bbdc1c968f',340226821,'d5a8fe5483bae6e16d90337a5eb8c701'),
 'delayed3':('delayed','4937f715-7907-4a3f-abdd-a3a051c88a9c',360446697,'0fceec316a2983142704b4102ba30934')}
REF={'control':('b9f94012-946f-4a4e-b615-287c99afa8b6',11118,'aa24cd726ec7ebed356807d5d9bf8353',19),
 'delayed':('d9882262-3f54-47ab-b252-9d9f64f10235',20220,'a7d305b69ec81cb47f2384092c49ba93',40)}
FIELD=('timestamp','location-lat','location-long','visible','sensor-type')
CATS=('north','band','south','below30')
def need(x,msg):
    if not x:raise ValueError(msg)
def download(pin,target,receipt):
    uid,size,md5=pin;receipt.update(uuid=uid,expected_bytes=size,expected_md5=md5)
    m=hashlib.md5();s=hashlib.sha256();n=0
    try:
        with urlopen(Request(URL+uid+'/content',headers={'Accept':'*/*','User-Agent':'PAYOFF-public-data-audit/1.0'}),timeout=90) as f,target.open('wb') as out:
            receipt['http']=f.status
            need(urlparse(f.url).scheme=='https' and urlparse(f.url).hostname==HOST,'unexpected final host')
            while True:
                b=f.read(4*1024*1024)
                if not b:break
                n+=len(b);need(n<=size,'size exceeded');m.update(b);s.update(b);out.write(b)
    except HTTPError as e:receipt['http']=e.code;raise
    receipt.update(bytes=n,md5=m.hexdigest(),sha256=s.hexdigest())
    need(n==size and m.hexdigest()==md5,'size or digest mismatch')
def reduce(key,out):
    group,uid,size,md5=PINS[key]
    rec=dict(status='HOLD_GPS_SHARD',group=group,shard=key,reference={},gps={},rows=0,accepted=0,individual_fits=0,header=[],excluded={},roster_coverage={})
    try:
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp);download(REF[group][:3],tmp/'ref.csv',rec['reference'])
            ref=[r for r in csv.DictReader(io.StringIO((tmp/'ref.csv').read_text(encoding='utf-8-sig'))) if any(str(x).strip() for x in r.values())]
            need(len(ref)==REF[group][3],'reference count')
            lookup={(r['animal-id'],r['tag-id']):(i,int(r['deploy-on-date'][:4])) for i,r in enumerate(ref)}
            need(len(lookup)==len(ref),'duplicate roster key')
            download((uid,size,md5),tmp/'gps.zip',rec['gps'])
            totals={};cover=set();bad={}
            def count(k,n):bad[k]=bad.get(k,0)+int(n)
            with zipfile.ZipFile(tmp/'gps.zip') as z:
                # Diagnose the prior structural gate. Only the advertised CSV basename is admissible.
                members=[x for x in z.infolist() if not x.is_dir()]
                rec['zip_inventory']=[{'name':x.filename,'bytes':x.file_size,'crc32':format(x.CRC,'08x')} for x in members]
                names={'control':'LifeTrack White Stork SW Germany Care Centre Releases_part-gps.csv','delayed1':'White Stork Affenberg releases MPIAB_part-gps1of3.csv','delayed2':'White Stork Affenberg releases MPIAB_part-gps2of3.csv','delayed3':'White Stork Affenberg releases MPIAB_part-gps3of3.csv'}
                candidates=[x for x in members if x.filename.split('/')[-1]==names[key] and '__MACOSX' not in x.filename.split('/')]
                need(len(candidates)==1,'expected exact CSV not uniquely present')
                member=candidates[0];need(member.file_size<=20_000_000_000,'CSV size cap')
                for sidecar in members:
                    if sidecar is member:continue
                    # Recognize AppleDouble metadata only by both name and magic bytes.
                    need(sidecar.filename.split('/')[-1]=='._'+names[key] and sidecar.file_size<=1_000_000,'unrecognized ZIP sidecar')
                    data=z.read(sidecar);need(data[:4]==bytes.fromhex('00051607'),'not an AppleDouble sidecar')
                rec['member']={'name':member.filename,'uncompressed_bytes':member.file_size,'crc32':format(member.CRC,'08x')}
                with z.open(member) as f:
                    head=next(csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')))
                rec['header']=head
                need(len(head)==len(set(head)),'duplicate header')
                pairs=[p for p in [('individual-local-identifier','tag-local-identifier'),('animal-id','tag-id')] if set(p)<=set(head)]
                need(len(pairs)==1 and set(FIELD)<=set(head),'GPS schema mismatch')
                animal,tag=pairs[0];cols=[animal,tag,*FIELD]
                with z.open(member) as f:
                    for a in pd.read_csv(f,usecols=cols,dtype=str,keep_default_na=False,chunksize=250000,encoding='utf-8-sig',on_bad_lines='error'):
                        rec['rows']+=len(a)
                        # Map each distinct pair only once per chunk, then merge many-to-one.
                        idmap=a[[animal,tag]].drop_duplicates()
                        keys=list(zip(idmap[animal],idmap[tag]))
                        need(all(k in lookup for k in keys),'GPS identity absent from pinned roster')
                        idmap['bird']=[lookup[k][0] for k in keys];idmap['year']=[lookup[k][1] for k in keys]
                        a=a.merge(idmap,on=[animal,tag],validate='many_to_one',sort=False)
                        cover.update(int(x) for x in a['bird'].unique())
                        need(a['sensor-type'].str.lower().eq('gps').all(),'non-GPS sensor')
                        t=pd.to_datetime(a['timestamp'],format='ISO8601',errors='coerce',utc=True)
                        vis=a['visible'].str.lower()
                        need(vis.isin(['true','false','']).all(),'unexpected visible value')
                        lat=pd.to_numeric(a['location-lat'],errors='coerce')
                        lon=pd.to_numeric(a['location-long'],errors='coerce')
                        ok=t.notna() & vis.eq('true') & lat.between(-90,90)&lon.between(-180,180)
                        count('invalid_time',t.isna().sum());count('not_visible',(~vis.eq('true')).sum());count('invalid_position',(~(lat.between(-90,90)&lon.between(-180,180))).sum())
                        day=t.dt.strftime('%Y-%m-%d');lo=a['year'].astype(str)+'-07-01';hi=(a['year']+1).astype(str)+'-07-01'
                        inside=(day>=lo)&(day<hi);count('valid_outside_window',(ok&~inside).sum());ok&=inside
                        rec['accepted']+=int(ok.sum())
                        if not ok.any():continue
                        # Retain millisecond ISO timestamps; integer nanoseconds avoid lexical/locale ambiguity.
                        a=pd.DataFrame({'bird':a.loc[ok,'bird'].to_numpy(),'day':day[ok].to_numpy(),'t':t[ok].astype('int64').to_numpy(),'lat':lat[ok].to_numpy()})
                        gg=a.groupby(['bird','day'],sort=False)
                        v=gg.agg(n=('t','size'),first=('t','min'),last=('t','max'),latmin=('lat','min'),latmax=('lat','max'))
                        cond=(a.lat>=47.5,(a.lat>=44)&(a.lat<47.5),a.lat<44,a.lat<30)
                        for label,c in zip(CATS,cond):
                            s=a.loc[c].groupby(['bird','day'],sort=False)['t'].min()
                            v[label]=s.astype('Int64').reindex(v.index)
                        for idx,row in zip(v.index,v.itertuples(index=False,name=None)):
                            k=(int(idx[0]),idx[1]);item=[int(row[0]),int(row[1]),int(row[2]),float(row[3]),float(row[4])]+[int(x) if not pd.isna(x) else None for x in row[5:]]
                            if k in totals:
                                old=totals[k];old[0]+=item[0];old[1]=min(old[1],item[1]);old[2]=max(old[2],item[2]);old[3]=min(old[3],item[3]);old[4]=max(old[4],item[4])
                                for j in range(5,9):
                                    if item[j] is not None:old[j]=item[j] if old[j] is None else min(old[j],item[j])
                            else:totals[k]=item
                rec['crc_full_member_read']=True
            rec['excluded']=bad
            rec['roster_coverage']={'gps_identity_count':len(cover),'accepted_identity_count':len({k[0] for k in totals}),'daily_rows':len(totals)}
            need(sum(v[0] for v in totals.values())==rec['accepted'],'reduced accepted count mismatch')
            target=out/'daily.csv'
            with target.open('w',newline='') as f:
                w=csv.writer(f);w.writerow(['bird_ordinal','date','n','first_ns','last_ns','lat_min','lat_max',*[k+'_first_ns' for k in CATS]])
                for k,v in sorted(totals.items()):w.writerow([*k,*v])
            rec['daily_sha256']=hashlib.sha256(target.read_bytes()).hexdigest()
            rec['status']='GPS_SHARD_VERIFIED_REDUCED_NO_SCORES'
    except Exception as e:
        rec['reason']=type(e).__name__+': '+str(e)[:500]
    (out/'receipt.json').write_text(json.dumps(rec,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(json.dumps(rec,indent=2,allow_nan=False),flush=True)
    return rec['status']=='GPS_SHARD_VERIFIED_REDUCED_NO_SCORES'
if __name__=='__main__':
    out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);sys.exit(0 if reduce(sys.argv[1],out) else 1)
