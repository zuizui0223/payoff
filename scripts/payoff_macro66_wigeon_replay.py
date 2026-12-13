#!/usr/bin/env python3
"""Replay historical wigeon normalization or HMM; no raw rows in exported receipt."""
import argparse,hashlib,json,os,subprocess,sys,tempfile,zipfile,math
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlparse
import pandas as pd
import numpy as np
import scipy,pyproj
HOST='datarepository.movebank.org'
BASE='https://'+HOST+'/server/api/core/bitstreams/'
UUID='3ec61a27-dec2-4ceb-8b9c-520baf46526c'
NAME='Eurasian wigeon (Mareca penelope) Netherlands Lithuania 2018-2019.csv'
SIZE=454316036
ARCH='d61afae4a4dcf62f0947c5ec49684aeb4cebad18fabde9b8eb74035fe4326388'
PREFIX='stage3_wigeon_'
CODE={'source_probe.py':'62f82a93ceaea923747ad06420099bd39440ce91','hmm_reconstruction.py':'1ca2782b37998e12086d1f82174d8f167d7328cb','wigeon_hmm.py':'794e1dd17b162005adf25722bd3ddde341bc5a49'}
PINS={'raw_subset.csv':'ca581b46766b8ec019a9ba2949142baf185378b5bd7ee24e968250712ee14a63',
 'source_receipt.json':'2543aa479ef4c7bf240a4f7ad46f2eb57c3f491e21d4116107c174631115a211',
 'individual_source_summary.csv':'fd8ff47ea220edb35d48054fa532f27e81851c557a2bd311ee1be22b3f4db05f',
 'hmm_reconstruction_receipt.json':'b0b9927618f548e35e4da4967ac371c2a8223c286d51028276685235c6b8fffb',
 'staging_sites.csv':'78e359e9fe9336a9aaeceebcfaf5c3065b6209f3b1da93dcda0ef94c593ead15',
 'hmm_states.csv':'4b781e3971f38c7d67691a98e2f3e63103cc83bea03d1fb9c83e80759ee66fe0',
 'track_summary.csv':'3c842555ff0defdf1a9ceac61382d5833ccf0daeaae11db22c3f4fab6b26f7a8',
 'track_filter_audit.csv':'fa36e6c078e4ae39a9216e2b434876893e3073f72adf4e99d4e3315cd87b3e37'}
FLOAT=set('lon lat ground_speed d2start_km d2end_km step_km step_sqrt angle_rad solar_time dist_btw_km time_btw_days speed_btw_km_day endpoint_distance_km cumulative_migration_distance_km migration_duration_days all_state_path_speed_km_day published_summary_distance_km published_summary_duration_days migration_speed_km_day fraction_state4_migratory max_ground_speed_ms start_lon start_lat end_lon end_lat'.split())
ROWS={'staging_sites.csv':256,'hmm_states.csv':35432,'track_summary.csv':33,'track_filter_audit.csv':52}
def need(x,s):
    if not x:raise ValueError(s)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(p):
    b=p.read_bytes();return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
def samehost(u):
    return urlparse(u).scheme=='https' and urlparse(u).hostname==HOST
def request(u,accept):
    need(samehost(u),'nonofficial URL')
    f=urlopen(Request(u,headers={'Accept':accept,'User-Agent':'PAYOFF-public-replay/1.0'}),timeout=120)
    need(samehost(f.url),'unexpected final host')
    return f
def source_download(target,rec):
    with request(BASE+UUID,'application/hal+json, application/json') as f:
        rec['metadata_http']=f.status;b=f.read(1024*1024+1);need(len(b)<=1024*1024,'metadata cap');meta=json.loads(b)
    need(meta.get('uuid')==UUID and meta.get('name')==NAME and meta.get('sizeBytes')==SIZE,'bitstream identity mismatch')
    h=meta['checkSum'];typ=h['checkSumAlgorithm'].lower().replace('-','');digest=h['value'].lower()
    need(typ in ('md5','sha256','sha1') and len(digest)==hashlib.new(typ).digest_size*2,'checksum metadata')
    rec.update(uuid=UUID,expected_bytes=SIZE,advertised_checksum=h,metadata_sha256=hashlib.sha256(b).hexdigest())
    m=hashlib.new(typ);s=hashlib.sha256();n=0
    with request(BASE+UUID+'/content','*/*') as f,target.open('wb') as out:
        rec['download_http']=f.status
        while True:
            b=f.read(4*1024*1024)
            if not b:break
            n+=len(b);need(n<=SIZE,'download exceeds pin');m.update(b);s.update(b);out.write(b)
    rec.update(bytes=n,raw_sha256=s.hexdigest(),advertised_checksum_verified=(m.hexdigest()==digest))
    need(n==SIZE and m.hexdigest()==digest,'raw size/digest mismatch')
def json_equal(a,b):
    if type(a)!=type(b):return False
    if isinstance(a,dict):return a.keys()==b.keys() and all(json_equal(a[k],b[k]) for k in a)
    if isinstance(a,list):return len(a)==len(b) and all(json_equal(x,y) for x,y in zip(a,b))
    if isinstance(a,float):return math.isclose(a,b,abs_tol=1e-8,rel_tol=1e-10)
    return a==b
def compare_csv(old,new,n):
    a=pd.read_csv(old,dtype=str,keep_default_na=False);b=pd.read_csv(new,dtype=str,keep_default_na=False)
    need(a.shape==b.shape and len(a)==ROWS[n] and list(a.columns)==list(b.columns),'CSV shape/schema '+n)
    d={}
    for k in a:
        x,y=a[k],b[k]
        if x.equals(y):continue
        need(k in FLOAT,'non-numerical or integer difference: '+n+' '+k)
        need(x.eq('').equals(y.eq('')),'NA mismatch: '+n+' '+k)
        ok=~x.eq('')
        u=pd.to_numeric(x[ok],errors='raise').to_numpy(dtype=float);v=pd.to_numeric(y[ok],errors='raise').to_numpy(dtype=float)
        need(np.isfinite(u).all() and np.isfinite(v).all(),'nonfinite comparison')
        diff=np.abs(u-v);need(np.all(diff<=1e-8+1e-10*np.abs(u)),'numeric tolerance exceeded: '+n+' '+k)
        d[k]={'different_text':int((x!=y).sum()),'max_absolute_difference':float(diff.max(initial=0))}
    return d
def main():
    p=argparse.ArgumentParser();p.add_argument('--lane',choices=['normalize','hmm'],required=True);p.add_argument('--historical',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    hist=a.historical.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);rec=dict(status='HOLD',lane=a.lane,python=sys.version,versions={k:v for k,v in [('pandas',pd.__version__),('numpy',np.__version__),('scipy',scipy.__version__),('pyproj',pyproj.__version__),('PROJ',pyproj.proj_version_str)]},files={})
    try:
        need(sys.version_info[:3]==(3,12,14) and rec['versions']['pandas']=='3.0.6' and rec['versions']['numpy']=='2.5.3' and rec['versions']['scipy']=='1.18.1' and rec['versions']['pyproj']=='3.8.0','environment mismatch')
        for name,h in CODE.items():
            p=hist/'analysis/movement_phenology'/(name if name=='wigeon_hmm.py' else PREFIX+name)
            need(blob(p)==h,'historical code mismatch '+name)
        need(sha(a.archive)==ARCH,'archive digest')
        with zipfile.ZipFile(a.archive) as z,tempfile.TemporaryDirectory() as tmp:
            need(z.testzip() is None,'archive CRC');tmp=Path(tmp);old=tmp/'original';old.mkdir();outputs=tmp/'outputs/movement_phenology';outputs.mkdir(parents=True)
            for n,h in PINS.items():
                with z.open(PREFIX+n) as src,(old/n).open('wb') as dest:
                    while block:=src.read(4*1024*1024):dest.write(block)
                need(sha(old/n)==h,'archive member mismatch '+n)
            env={**os.environ,'PYTHONPATH':str(hist),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','TZ':'UTC'}
            if a.lane=='normalize':
                raw=tmp/'provider.csv';rec['provider']={};source_download(raw,rec['provider'])
                target=tmp/'external/wigeon_original/wigeon_original_gps.csv';target.parent.mkdir(parents=True)
                # Same read/write roundtrip as historical original_download; no fallback.
                df=pd.read_csv(raw,encoding='utf-8-sig',sep=',',low_memory=False);need(df.shape==(1600690,31),'source rows/columns');df.to_csv(target,index=False);del df
                todo=('raw_subset.csv','source_receipt.json','individual_source_summary.csv');runfile='source_probe.py'
            else:
                (outputs/(PREFIX+'raw_subset.csv')).symlink_to(old/'raw_subset.csv')
                todo=('hmm_states.csv','staging_sites.csv','track_summary.csv','track_filter_audit.csv','hmm_reconstruction_receipt.json');runfile='hmm_reconstruction.py'
            with (out/'execution.log').open('wb') as log:
                p=subprocess.run([sys.executable,str(hist/'analysis/movement_phenology'/(PREFIX+runfile))],cwd=tmp,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=900)
            need(p.returncode==0,'historical script failed')
            mismatches=[]
            for n in todo:
                f=outputs/(PREFIX+n);h=sha(f);e={'sha256':h,'expected_sha256':PINS[n],'byte_identical':h==PINS[n]};rec['files'][n]=e
                if h!=PINS[n]:
                    try:
                        need(a.lane=='hmm','normalization output not byte-identical')
                        if n.endswith('.csv'):e['numeric_roundoff']=compare_csv(old/n,f,n)
                        else:need(json_equal(json.loads((old/n).read_text()),json.loads(f.read_text())),'receipt differs')
                        e['tolerance_equivalent']=True
                    except Exception as exc:e['reason']=str(exc);mismatches.append(n)
            need(not mismatches,'failed outputs: '+', '.join(mismatches))
            rec['status']='PASS_BYTE_IDENTICAL' if all(e['byte_identical'] for e in rec['files'].values()) else 'PASS_NUMERIC_TOLERANCE_ONLY'
            if a.lane=='hmm':
                receipt=json.loads((outputs/(PREFIX+'hmm_reconstruction_receipt.json')).read_text())
                rec['observed']=receipt['observed'];rec['filter_status_counts']=receipt['filter_status_counts']
            else:
                receipt=json.loads((outputs/(PREFIX+'source_receipt.json')).read_text());need(receipt['source_lane']=='ORIGINAL_MOVEBANK_PRIMARY','wrong source lane')
                rec['normalized_rows']=receipt['n_rows'];rec['normalized_birds']=receipt['n_individuals']
    except Exception as e:
        rec['reason']=type(e).__name__+': '+str(e);raise
    finally:
        (out/'receipt.json').write_text(json.dumps(rec,indent=2,sort_keys=True,allow_nan=False)+'\n');print(json.dumps(rec,indent=2),flush=True)
if __name__=='__main__':main()
