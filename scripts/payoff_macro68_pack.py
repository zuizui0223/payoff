#!/usr/bin/env python3
"""Build a deterministic source-only author kit from pinned paths and historical checkout."""
import hashlib,json,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
M='data/payoff_macro68_handoff_manifest.json'
def main(hist,out):
    m=json.loads((ROOT/M).read_text());files={}
    for n,h in m['files'].items():files[n]=(ROOT/n,h)
    for n,h in m['historical_files'].items():files['historical/'+n]=(Path(hist)/n,h)
    bmap={};digests={}
    for n,(p,h) in files.items():
        b=p.read_bytes()
        if hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()!=h:raise ValueError('blob '+n)
        bmap[n]=b
    bmap[M]=(ROOT/M).read_bytes()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(bmap.items()):
            zi=zipfile.ZipInfo(n,(2026,12,13,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,b);digests[n]=hashlib.sha256(b).hexdigest()
        zi=zipfile.ZipInfo('SHA256SUMS.json',(2026,12,13,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,json.dumps(digests,sort_keys=True,indent=2)+'\n')
    print('Source-only package',len(bmap),'files',hashlib.sha256(Path(out).read_bytes()).hexdigest())
if __name__=='__main__':main(*sys.argv[1:])
