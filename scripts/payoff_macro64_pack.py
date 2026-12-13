#!/usr/bin/env python3
"""Create a source-only handoff with the exact scripts, aggregate and evidence reports."""
import hashlib,json,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main(out):
    m=json.loads((ROOT/'data/payoff_macro64_replay_manifest.json').read_text())
    files=set(m['source_blobs'])
    files.update(('data/payoff_macro64_replay_manifest.json','scripts/payoff_macro64_replay.py','scripts/payoff_macro64_fetch_artifacts.py','scripts/payoff_macro64_pack.py','.github/workflows/payoff_macro64_replay.yml'))
    files.update(str(x.relative_to(ROOT)) for x in (ROOT/'reproduction/payoff_b_dec13').glob('*') if x.is_file())
    for pat in ('PAYOFF_B_MACRO4[3-9]*RESULTS*.md','PAYOFF_B_MACRO5[0-9]*RESULTS*.md','PAYOFF_B_MACRO60*RESULTS*.md','PAYOFF_B_MACRO63*.md','PAYOFF_B_MACRO62*.md','PAYOFF_B_DEC13_INTEGRATED_EVIDENCE_LEDGER*.md','PAYOFF_B_DEC10_REPRODUCTION_REPLAY*.md'):
        files.update(str(x.relative_to(ROOT)) for x in (ROOT/'docs').glob(pat))
    for pat in ('payoff_macro43*results*.json','payoff_macro44*results*.json','payoff_macro55*receipt*.json','payoff_macro58*receipt*.json','payoff_macro59*receipt*.json','payoff_macro60*receipt*.json','payoff_macro54*receipt*.json'):
        files.update(str(x.relative_to(ROOT)) for x in (ROOT/'data').glob(pat))
    # Only listed source/code and aggregate receipts; no input archives or coordinates.
    manifest={}
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n in sorted(files):
            b=(ROOT/n).read_bytes()
            if n in m['source_blobs']:
                if hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()!=m['source_blobs'][n]:raise ValueError('source blob mismatch: '+n)
            zi=zipfile.ZipInfo(n,(2026,12,13,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,b);manifest[n]=hashlib.sha256(b).hexdigest()
        zi=zipfile.ZipInfo('SHA256SUMS.json',(2026,12,13,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    print('Packaged',len(manifest),'files, sha256',hashlib.sha256(Path(out).read_bytes()).hexdigest())
if __name__=='__main__':main(sys.argv[1])
