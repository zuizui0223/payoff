#!/usr/bin/env python3
"""Run original frozen scoring programs from verified local archives, not raw-source acquisition."""
import argparse, concurrent.futures, hashlib, json, os, shutil, subprocess, sys, zipfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--archives',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--only',type=int,nargs='+');p.add_argument('--godwit-source',type=Path);a=p.parse_args()
R=a.archives.resolve();O=a.out.resolve();O.mkdir(parents=True,exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
review=R/'payoff_b_dec10_review_revised.zip';assert sha(review)=='857cab4e79f99fb8a008b9556f7f12538d9c4525060c4b1de69bb055932e7b75'
with zipfile.ZipFile(review) as z:m=json.loads(z.read('data/payoff_b_dec10_synthesis_manifest.json'))
pins={x['macro']:(x['name'],x['sha256']) for x in m['verified_local_archives']}
pins.update({21:('payoff_macro21_results_20261206.zip','483249a0a1176cf4ed768be5dbe62a42c82483dae6768ab7a569d2aa9e160b22'),23:('payoff_macro23_results_20261206.zip','38210d1b65f626b45cb6e42ee828105f0dc5e57294d9c0e222711818e875a642'),'w':('macro36-wigeon-two-surface.zip','f65dac21dd23cdc38c84b2165daec06c5290688e90992eb824496cca82cf409f'),'c':('macro36-wigeon-predictive-connectivity.zip','323efb5a34b96d5f779340a5ce777a272dd2300ba078eec6fd079b4d3bbec262'),'r':('macro38-resource-source-v2.zip','0aa2397cdfdec500363bcb7aa2879b154588f3eb919a759cd5436010688d0b71'),'s':('macro41-individual-fuel-source.zip','8e258f4c0fc24f0d516660e56cacf9145f1a0db59df5aa0cd61b551cc4cf46f2')})
A={k:R/v[0] for k,v in pins.items()};inv=[]
for k,(name,h) in pins.items():
 assert sha(A[k])==h,name
 with zipfile.ZipFile(A[k]) as z:assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),name
 inv.append(dict(id=k,name=name,sha256=h,bytes=A[k].stat().st_size))
(O/'inventory.json').write_text(json.dumps(inv,indent=2)+'\n')
E=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
def job(n):
 d=O/f'm{n}';d.mkdir();log=d/'replay.log';pairs=[];patch=[]
 try:
  with zipfile.ZipFile(A[n]) as z:
   assert all((d/f).resolve().is_relative_to(d) for f in z.namelist());z.extractall(d)
  w=d/f'payoff_macro{n}_work';w=w if w.is_dir() else d
  if n==41:w=d/'payoff_macro41'
  dest=w/'fresh';cmds=[]
  def run(s,*a):cmds.append([sys.executable,str(w/s),*map(str,a)])
  def cp(old,new):pairs.append((w/old,w/new))
  def group(old,new):
   for f in sorted((w/old).rglob('*')):
    if f.is_file():cp(f.relative_to(w),Path(new)/f.relative_to(w/old))
  def digest(path):return json.loads((w/path).read_text())['support_digest']
  if n==24:
   old=d/'expected';old.mkdir()
   for f in ['support.json','support_rows.jsonl','new_scores.json','predictions.csv','primary_target_years.csv']:shutil.copyfile(w/f,old/f)
   source=w/'score_macro24.py';t=source.read_text();anchor="P=Path('/mnt/data')";assert t.count(anchor)==1
   source.write_text(t.replace(anchor,f'P=Path({str(d)!r})'));patch.append('Macro24 scratch root literal; wrapper hash only changed in local approval, all support/inputs unchanged')
   approval=json.loads((old/'support.json').read_text());approval['hashes']['wrapper']=sha(source);(d/'relocated_approval.json').write_text(json.dumps(approval,indent=2)+'\n')
   run('score_macro24.py','--score','--approval',d/'relocated_approval.json')
   pairs=[(old/f,w/f) for f in ['support_rows.jsonl','new_scores.json','predictions.csv','primary_target_years.csv']]
  elif n==25:
   run('score_origin_only.py','--root',R,'--out',dest)
   for f in ['origin_predictions.csv','site_summary.csv','results.json']:cp(f,'fresh/'+f)
  elif n==26:run('score_deadlines.py','--root',R,'--out',dest,'--approved-support',digest('score/support.json'));group('score','fresh')
  elif n==27:run('analyze_asymmetry.py','--input',A[26],'--out',dest);group('results','fresh')
  elif n==28:run('score_cost_aware.py','--out',dest,'--approved',digest('score/support.json'));group('score','fresh')
  elif n==29:
   s=w/'extend_six.py';t=s.read_text();old="ROOT=Path('/mnt/data')";assert t.count(old)==1;s.write_text(t.replace(old,f'ROOT=Path({str(R)!r})'));patch.append('Macro29 scratch root literal only');run('extend_six.py','--root',R,'--out',dest,'--approved',digest('score/support.json'));group('score','fresh')
  elif n==30:run('extend_eight.py','--out',dest,'--approved',digest('score/support.json'));group('score','fresh')
  elif n==33:run('macro33.py','--source',A[32],'--out',dest,'--score','--approved-support',w/'support/support.json');group('score','fresh');cp('support/support.json','fresh/support.json')
  elif n==34:run('macro34.py','--source',A[32],'--macro33-bundle',A[33],'--out',dest,'--approved-support',w/'support/support.json');group('score','fresh');cp('support/support.json','fresh/support.json')
  elif n==35:run('macro35.py','--source',A[32],'--bundle33',A[33],'--bundle34',A[34],'--out',dest,'--approved-support',w/'support/support.json');cp('score/results.json','fresh/results.json');cp('support/support.json','fresh/support.json')
  elif n==36:run('macro36.py','--macro35',A[35],'--wigeon',A['w'],'--connectivity',A['c'],'--out',dest,'--approved-support',w/'support/support.json');group('score','fresh');cp('support/support.json','fresh/support.json')
  elif n==37:run('score_macro37.py','--archive',w/'macro37-songbird-source.zip','--out',dest,'--mode','score','--locked-support',w/'support/support.json','--support-sha',sha(w/'support/support.json'));group('scores','fresh')
  elif n==38:run('score_macro38.py','--source',A['r'],'--out',dest);group('results','fresh')
  elif n==39:run('resource_information.py',dest);group('run1','fresh')
  elif n==40:
   if a.godwit_source is None:return dict(macro=n,status='HOLD_INPUT',reason='six pinned author CSVs needed; not redistributed')
   shutil.copytree(a.godwit_source,w/'source');shutil.move(w/'output',w/'expected');run('macro40.py');group('expected','output')
  elif n==41:run('score.py','--source',A['s'],'--out',dest);group('out','fresh')
  elif n==42:run('factorial_design.py',dest);group('run1','fresh')
  else:raise ValueError(n)
  with log.open('wb') as f:
   for c in cmds:
    q=subprocess.run(c,cwd=w,env=E,stdout=f,stderr=subprocess.STDOUT,timeout=100);assert q.returncode==0, f'exit {q.returncode}'
  files=[dict(output=str(old.relative_to(d)),same_bytes=new.is_file() and old.read_bytes()==new.read_bytes(),expected_sha256=sha(old),replay_sha256=sha(new) if new.is_file() else None) for old,new in pairs]
  if n in (29,30) and files and all(x['same_bytes'] for x in files):
   # Exact synthesis scripts consume pinned earlier bundles, already replayed independently.
   names=['ten_site_summary.csv','ten_site_waiting.csv','ten_site_results.json'] if n==29 else ['eighteen_site_summary.csv','eighteen_site_waiting.csv','eighteen_site_results.json']
   exp=w/'synthesis_expected';exp.mkdir()
   for name in names:shutil.copyfile(w/name,exp/name)
   shutil.move(w/'score',w/'archived_score');shutil.copytree(dest,w/'score');shutil.copyfile(A[28 if n==29 else 29],d/A[28 if n==29 else 29].name)
   synth='summarize_ten.py' if n==29 else 'synthesize_eighteen.py'
   with (d/'synthesis_replay.log').open('wb') as f:
    q=subprocess.run([sys.executable,str(w/synth)],cwd=w,env=E,stdout=f,stderr=subprocess.STDOUT,timeout=100);assert q.returncode==0,'synthesis exit'
   for name in names:files.append(dict(output=str((exp/name).relative_to(d)),same_bytes=(w/name).read_bytes()==(exp/name).read_bytes(),expected_sha256=sha(exp/name),replay_sha256=sha(w/name)))
  return dict(macro=n,status='PASS_BYTE_IDENTICAL' if files and all(x['same_bytes'] for x in files) else 'DIFFERENT_OUTPUT',files=files,path_adapters=patch)
 except Exception as e:return dict(macro=n,status='HOLD_REPLAY',reason=str(e),path_adapters=patch,log_tail=log.read_text(errors='replace')[-1800:] if log.exists() else '')
ns=a.only or [24,25,26,27,28,29,30,33,34,35,36,37,38,39,40,41,42];res=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
 for f in concurrent.futures.as_completed([ex.submit(job,n) for n in ns]):
  r=f.result();res.append(r);print(r['macro'],r['status'],r.get('reason',''),flush=True);(O/'receipt.json').write_text(json.dumps(sorted(res,key=lambda x:x['macro']),indent=2)+'\n')
