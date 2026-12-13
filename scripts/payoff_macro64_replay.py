#!/usr/bin/env python3
"""Macro64: strict replay of frozen PAYOFF-B scores; never fetch source data implicitly."""
import argparse, gzip, hashlib, importlib.metadata as md, json, os, platform, subprocess, sys, time, zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'data/payoff_macro64_replay_manifest.json'
CSV_UNCOMPRESSED={'payoff_macro48_results.csv.gz':'344ac00d5b4b04960f90900fa7ef8d821442c8ea62ba0973eb4099e519539bba','payoff_macro49_results.csv.gz':'8a8363bd9540686d1e6c4093f62705c2e4dc95c54c7215f3b23c0a195fd61568'}
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def gitblob(p):
    b=p.read_bytes();return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def main():
    p=argparse.ArgumentParser();p.add_argument('--lane',choices=('recourse','movement','published','empirical','figures','prepare'),required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--inputs',type=Path);p.add_argument('--results',type=Path,help='prepare: directory containing already verified JSONs');a=p.parse_args()
    a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=False)
    m=json.loads(MANIFEST.read_text());r={'status':'HOLD','lane':a.lane,'manifest_sha256':sha(MANIFEST),'python':sys.version,'platform':platform.platform(),'dependencies':{},'code_checks':0,'inputs':[],'steps':[]}
    def receipt():(a.out/'receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+'\n')
    try:
        need(not sys.flags.optimize,'assertions must remain enabled')
        for dep in ('numpy','matplotlib','sympy'):
            try:r['dependencies'][dep]=md.version(dep)
            except md.PackageNotFoundError:r['dependencies'][dep]=None
        for name,h in m['source_blobs'].items():
            need(gitblob(ROOT/name)==h,'source blob mismatch: '+name);r['code_checks']+=1
        inp={}
        if a.lane in ('empirical','prepare'):
            need(a.inputs is not None,'--inputs required')
            for x in m['artifacts']:
                f=a.inputs.resolve()/x['name'];need(sha(f)==x['sha256'],'input hash: '+x['name'])
                with zipfile.ZipFile(f) as z:need(z.testzip() is None,'input CRC: '+x['name'])
                inp[x['name']]=f;r['inputs'].append({'name':x['name'],'sha256':x['sha256']})
        def run(label,name,args,outputs=()):
            log=a.out/(label+'.log');s={'name':label,'script':name,'status':'RUNNING','outputs':[]};r['steps'].append(s);receipt();start=time.monotonic()
            env={**os.environ,'PYTHONHASHSEED':'0','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','TZ':'UTC','MPLCONFIGDIR':str(a.out/'mpl-cache')}
            with log.open('wb') as f:
                cp=subprocess.run([sys.executable,str(ROOT/'scripts'/('payoff_macro'+name+'.py')),*map(str,args)],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=env,timeout=900)
            s.update(returncode=cp.returncode,seconds=round(time.monotonic()-start,3))
            need(cp.returncode==0,'step failed: '+label)
            for n in outputs:
                f=a.out/n;h=sha(f);expect=m['expected_json_sha256'][n];s['outputs'].append({'name':n,'sha256':h,'expected':expect,'match':h==expect})
                need(h==expect,'JSON differs: '+n)
            s['status']='PASS';receipt();print('PASS',label,flush=True)
        def score(n,script,ins=()):
            run(n,script,[*ins,a.out/n],[n])
        if a.lane=='recourse':
            score('payoff_macro46_recourse_game_results.json','46_recourse_game')
            score('payoff_macro47_results.json','47_asymmetric_recourse')
            run('macro47_audit','47_audit',[a.out/'payoff_macro47_results.json',a.out/'payoff_macro46_recourse_game_results.json'])
            for n,script,extra in [(48,'48_delayed_disclosure',[a.out/'payoff_macro47_results.json']),(49,'49_private_recourse',[])]:
                prefix=a.out/f'payoff_macro{n}_results';run(f'macro{n}',script,[prefix,*extra],[prefix.name+'.json'])
                fn=prefix.name+'.csv.gz';f=a.out/fn
                with gzip.open(f,'rb') as gz:plain=hashlib.file_digest(gz,'sha256').hexdigest()
                need(plain==CSV_UNCOMPRESSED[fn],'uncompressed CSV differs')
                r['steps'][-1]['csv']={'name':fn,'gzip_sha256':sha(f),'original_gzip_sha256':m['compressed_csv_sha256'][fn],'uncompressed_sha256':plain,'uncompressed_match':True}
                receipt()
        elif a.lane=='movement':
            for n,script in [(50,'50_move_wait'),(51,'51_region'),(52,'52_observation_time'),(53,'53_affordability')]:
                fn='payoff_macro51_region_results.json' if n==51 else f'payoff_macro{n}_results.json'
                score(fn,script)
        elif a.lane=='published':
            score('payoff_macro57_aggregate_results.json','57_aggregate_bounds')
            score('payoff_macro58_results.json','58_joint_bounds')
        elif a.lane=='empirical':
            w=[inp[n] for n in ('payoff_wigeon_original_reconstruction.zip','payoff_wigeon_calibration_archive.zip','payoff_wigeon_connectivity_archive.zip')]
            st=[inp[n] for n in ('macro58_reference.zip','macro59-control-reduced.zip','macro59-delayed1-reduced.zip','macro59-delayed2.zip','macro59-delayed3-reduced.zip')]
            score('payoff_macro45_pair_gap_results.json','45_pair_gap',[inp['payoff_macro43_aggregate.zip']])
            score('payoff_macro55_results.json','55_staging_budget',w[:2])
            score('payoff_macro56_results.json','56_recourse_components',w)
            score('payoff_macro59_first_fix_results.json','59_first_fix_score',st)
            score('payoff_macro60_results.json','60_deadline_reach',st)
        elif a.lane=='figures':
            run('theory_audit','62_audit_theory',[])
            run('render','62_render_figures',[ROOT/'data/payoff_macro62_figure_data.json',a.out/'figures'])
            r['figures']={f.name:sha(f) for f in sorted((a.out/'figures').iterdir())};need(len(r['figures'])==8,'figure count')
        else:
            need(a.results is not None,'--results required')
            # The preparation code expects inputs and regenerated JSONs in one folder.
            # Symlinks keep large archives outside the delivered output directory.
            import tempfile
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp)
                for n,f in inp.items():(p/n).symlink_to(f)
                for n in ('payoff_macro51_region_results.json','payoff_macro53_results.json','payoff_macro56_results.json','payoff_macro60_results.json'):
                    f=a.results.resolve()/n;need(sha(f)==m['expected_json_sha256'][n],'upstream output mismatch: '+n);(p/n).symlink_to(f)
                score('figure_data.json','62_prepare_figures',[p])
        r['status']='PASS_FROZEN_REPLAY'
    except Exception as e:
        r['reason']=type(e).__name__+': '+str(e);receipt();raise
    finally:receipt()
if __name__=='__main__':main()
