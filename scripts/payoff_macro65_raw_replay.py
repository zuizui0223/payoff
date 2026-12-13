#!/usr/bin/env python3
"""Strict replay gate, using the unchanged original reducer and frozen scorer inputs."""
import argparse, hashlib, json, os, platform, subprocess, sys, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
M=json.loads((ROOT/'data/payoff_macro65_raw_replay_manifest.json').read_text())
OLD=json.loads((ROOT/'data/payoff_macro64_replay_manifest.json').read_text())
REF={'control':'3511591f8bcb58bb9e587603b867a64fb25a0f5ceb82ed8e778699dd5c745f68','delayed':'811da2fb5a2cc1d3b5067304ee041bfb83ace9a0f5735b649dd758c544adbc7e'}
FILES={'control':'macro59-control-reduced.zip','delayed1':'macro59-delayed1-reduced.zip','delayed2':'macro59-delayed2.zip','delayed3':'macro59-delayed3-reduced.zip'}
PINS={x['shard']:x for x in M['shards']}
def need(x,s):
    if not x:raise ValueError(s)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(p):
    b=p.read_bytes();return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
def script(name,pin):
    p=ROOT/'scripts'/name
    need(blob(p)==pin,'code blob mismatch: '+name)
    return p
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def run(p,args,log):
    with log.open('wb') as f:
        c=subprocess.run([sys.executable,str(p),*map(str,args)],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=False,timeout=1200)
    need(c.returncode==0,'subprocess failed: '+p.name)
def shard(k,out):
    import numpy,pandas
    p=PINS[k];g='control' if k=='control' else 'delayed'
    rec=dict(status='HOLD_RAW_REPLAY',shard=k,python=sys.version,platform=platform.platform(),numpy=numpy.__version__,pandas=pandas.__version__)
    try:
        need(not sys.flags.optimize,'assertions disabled')
        need(numpy.__version__=='2.1.3' and pandas.__version__=='2.2.3','environment mismatch')
        reducer=script('payoff_macro59_gps_shard.py',M['reducer_blob'])
        try:run(reducer,[k,out/'scratch'],out/'reducer.log')
        finally:
            f=out/'scratch'/'receipt.json'
            if f.exists():
                r=json.loads(f.read_text());rec['reducer_status']=r['status'];rec['source_receipt']=r
        r=rec['source_receipt']
        need(r['status']=='GPS_SHARD_VERIFIED_REDUCED_NO_SCORES' and r['shard']==k and r['group']==g,'reducer gate')
        need(r['crc_full_member_read'] is True,'full CSV CRC not verified')
        need(r['gps']['sha256']==p['gps_sha256'],'original GPS SHA256 mismatch')
        need(r['reference']['sha256']==REF[g],'reference SHA256 mismatch')
        need(r['member']['crc32']==p['crc32'],'CSV CRC mismatch')
        need(sha(out/'scratch'/'daily.csv')==p['daily_sha256']==r['daily_sha256'],'daily CSV not byte-identical')
        for field in ('rows','accepted'):need(r[field]==p[field],field+' mismatch')
        need(r['roster_coverage']['daily_rows']==p['daily_rows'] and r['roster_coverage']['accepted_identity_count']==p['birds'] and r['roster_coverage']['gps_identity_count']==p['birds'],'daily or roster count mismatch')
        rec['status']='PASS_RAW_TO_IDENTICAL_DAILY'
        rec['checks']={'original_gps_sha256':p['gps_sha256'],'daily_sha256':p['daily_sha256'],'rows':p['rows'],'accepted':p['accepted'],'daily_rows':p['daily_rows'],'birds':p['birds'],'crc32':p['crc32']}
    except Exception as e:
        rec['reason']=type(e).__name__+': '+str(e);raise
    finally:save(out/'receipt.json',rec)
def score(recs,inputs,out):
    rec=dict(status='HOLD_RAW_TO_SCORE',shards={},scores={})
    try:
        need(not sys.flags.optimize,'assertions disabled')
        for k,p in PINS.items():
            x=json.loads((recs/k/'receipt.json').read_text())
            need(x['status']=='PASS_RAW_TO_IDENTICAL_DAILY' and x['shard']==k,'missing successful raw replay '+k)
            need(x['checks']=={a:p[a] for a in ('daily_sha256','rows','accepted','daily_rows','birds','crc32')}|{'original_gps_sha256':p['gps_sha256']},'raw replay receipt mismatch '+k)
            rec['shards'][k]=x['checks']
        pins={x['name']:x['sha256'] for x in OLD['artifacts']}
        names=['macro58_reference.zip',*FILES.values()]
        for n in names:
            f=inputs/n
            need(sha(f)==pins[n],'original scoring archive mismatch '+n)
            with zipfile.ZipFile(f) as z:
                need(z.testzip() is None,'archive CRC '+n)
                if n in FILES.values():
                    k=next(k for k,v in FILES.items() if v==n)
                    need(hashlib.sha256(z.read('daily.csv')).hexdigest()==rec['shards'][k]['daily_sha256'],'daily linkage mismatch '+k)
        args=[inputs/n for n in names]
        for n,scriptname,key in [('payoff_macro59_first_fix_results.json','payoff_macro59_first_fix_score.py','scorer59_blob'),('payoff_macro60_results.json','payoff_macro60_deadline_reach.py','scorer60_blob')]:
            p=out/n;run(script(scriptname,M[key]),[*args,p],out/(n+'.log'))
            h=sha(p);rec['scores'][n]={'sha256':h,'expected':M['final_hashes'][n]}
            need(h==M['final_hashes'][n],'result hash mismatch '+n)
        rec['totals']={k:sum(p[k] for p in PINS.values()) for k in ('rows','accepted','daily_rows','birds')}
        rec['status']='PASS_RAW_TO_FROZEN_SCORES'
        rec['scope']='Regenerated daily bytes proven identical to original archived daily members; unchanged scorers retain original outer ZIP identity contract. Not independent algorithm or field validation.'
    except Exception as e:
        rec['reason']=type(e).__name__+': '+str(e);raise
    finally:save(out/'receipt.json',rec)
def main():
    p=argparse.ArgumentParser();p.add_argument('--shard',choices=list(PINS));p.add_argument('--receipts',type=Path);p.add_argument('--inputs',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=False)
    if a.shard:shard(a.shard,a.out)
    else:
        need(a.receipts is not None and a.inputs is not None,'score inputs missing')
        score(a.receipts.resolve(),a.inputs.resolve(),a.out)
    print(json.dumps(json.loads((a.out/'receipt.json').read_text()),indent=2),flush=True)
if __name__=='__main__':main()
