#!/usr/bin/env python3
"""Authorized acquisition of exact archived ZIPs, not original provider data.
Uses the current repo's read-only Actions token. No token is printed or forwarded
to the signed storage URL (curl strips credentials at cross-host redirects).
"""
import argparse,hashlib,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    token=os.environ['GH_TOKEN'];repo=os.environ.get('GITHUB_REPOSITORY','zuizui0223/payoff')
    if repo!='zuizui0223/payoff':raise ValueError('wrong repository')
    m=json.loads((ROOT/'data/payoff_macro64_replay_manifest.json').read_text())
    for x in m['artifacts']:
        f=a.out/x['name']
        if not f.exists():
            tmp=f.with_suffix('.part')
            # Do not use --location-trusted. Do not log request headers or signed URLs.
            if not token or any(ch in token for ch in '\r\n"\\'):raise ValueError('unexpected token format')
            config='header = "Authorization: Bearer '+token+'"\n'
            cp=subprocess.run(['curl','--config','-','--silent','--show-error','--fail','--location','--max-time','180','--proto','=https','--proto-redir','=https','-H','Accept: application/vnd.github+json','-o',str(tmp),'https://api.github.com/repos/'+repo+'/actions/artifacts/'+str(x['id'])+'/zip'],input=config,text=True)
            if cp.returncode:raise RuntimeError('artifact request failed: '+x['name'])
            if hashlib.sha256(tmp.read_bytes()).hexdigest()!=x['sha256']:raise ValueError('archive hash mismatch: '+x['name'])
            tmp.rename(f)
        if hashlib.sha256(f.read_bytes()).hexdigest()!=x['sha256']:raise ValueError('archive hash mismatch: '+x['name'])
        with zipfile.ZipFile(f) as z:
            if z.testzip() is not None:raise ValueError('CRC mismatch: '+x['name'])
        print('Verified',x['name'],flush=True)
if __name__=='__main__':main()
