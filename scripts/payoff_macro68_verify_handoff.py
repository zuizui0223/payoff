#!/usr/bin/env python3
"""Verify and replay the exact internal author handoff offline."""
import argparse,hashlib,json,os,subprocess,sys,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/'data/payoff_macro68_handoff_manifest.json'
def need(x,s):
    if not x:raise ValueError(s)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(p):
    b=p.read_bytes();return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    inputs=a.inputs.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);m=json.loads(M.read_text());r=dict(status='HOLD',manifest_sha256=sha(M),source_files=0,inputs=[],steps=[])
    def save():(out/'receipt.json').write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n')
    try:
        need(not sys.flags.optimize,'assertions disabled')
        for n,h in m['files'].items():need(blob(ROOT/n)==h,'source blob '+n);r['source_files']+=1
        for n,h in m['historical_files'].items():need(blob(ROOT/'historical'/n)==h,'historical blob '+n);r['source_files']+=1
        for n,h in m['inputs'].items():
            q=inputs/n;need(sha(q)==h,'input SHA256 '+n)
            with zipfile.ZipFile(q) as z:need(z.testzip() is None,'CRC '+n)
            r['inputs'].append({'name':n,'sha256':h})
        env={**os.environ,'PYTHONHASHSEED':'0','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','TZ':'UTC','PYTHONDONTWRITEBYTECODE':'1','MPLCONFIGDIR':str(out/'mpl_cache')}
        def run(name,script,args):
            s={'name':name,'status':'RUNNING'};r['steps'].append(s);save()
            with (out/(name+'.log')).open('wb') as f:
                c=subprocess.run([sys.executable,str(ROOT/'scripts'/script),*map(str,args)],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=1800)
            s['returncode']=c.returncode;need(c.returncode==0,'failed '+name)
            s['status']='PASS';save();print('PASS',name,flush=True)
            return s
        w=inputs/'payoff_wigeon_original_reconstruction.zip';c=inputs/'payoff_wigeon_calibration_archive.zip'
        for name,script,args in [('power','payoff_macro67_cache_replay.py',[w,inputs/'payoff_macro67_power_cache.zip']),('era5','payoff_macro67_era5_cache_replay.py',[w,c,inputs/'payoff_macro67_era5_cache.zip']),('phase_link','payoff_macro66_environment_archive_audit.py',[w,c])]:
            q=out/(name+'.json');s=run(name,script,[*args,q]);s['sha256']=sha(q);need(s['sha256']==m['offline_audit_outputs'][name],'audit result mismatch '+name);save()
        expected=json.loads((ROOT/'data/payoff_macro64_replay_manifest.json').read_text())['expected_json_sha256']
        checked={}
        for lane in ('recourse','movement','published','empirical','figures','prepare'):
            args=['--lane',lane,'--out',out/lane]
            if lane in ('empirical','prepare'):args.extend(['--inputs',inputs])
            if lane=='prepare':
                pp=out/'prepare-input';pp.mkdir()
                for group,n in [('movement','payoff_macro51_region_results.json'),('movement','payoff_macro53_results.json'),('empirical','payoff_macro56_results.json'),('empirical','payoff_macro60_results.json')]:
                    shutil.copyfile(out/group/n,pp/n)
                args.extend(['--results',pp])
            s=run(lane,'payoff_macro64_replay.py',args)
            rr=json.loads((out/lane/'receipt.json').read_text());need(rr['status']=='PASS_FROZEN_REPLAY','lane receipt '+lane)
            for step in rr['steps']:
                for x in step['outputs']:
                    need(x['name'] not in checked and x['match'] and x['sha256']==expected[x['name']],'score receipt mismatch')
                    checked[x['name']]=x['sha256']
            s['receipt_sha256']=sha(out/lane/'receipt.json');save()
        need(checked==expected,'missing frozen output')
        r['matched_jsons']=len(checked);r['status']='PASS_OFFLINE_HANDOFF'
    except Exception as e:r['reason']=type(e).__name__+': '+str(e);raise
    finally:save()
if __name__=='__main__':main()
