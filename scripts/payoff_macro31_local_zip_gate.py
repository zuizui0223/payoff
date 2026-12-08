#!/usr/bin/env python3
"""Verify user-supplied original Dryad ZIP and run Macro31 support gate offline.
No network calls, no writes into source archive, no outcome estimation.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import tempfile
import zipfile
import payoff_macro31_arctic_gate as gate

MANIFEST = Path(__file__).resolve().parents[1] / "data/payoff_macro31_public_manifest_20261209.json"

def run(zip_path, out):
    pinned = json.loads(MANIFEST.read_text())
    out.mkdir(parents=True, exist_ok=False)
    verified = []
    result = {"status":"HOLD_LOCAL_ARCHIVE", "score_rows":0,"model_fits":0}
    try:
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(zip_path) as z:
            names = z.infolist()
            src = Path(tmp)
            for f in pinned["required_files"]:
                hits = [x for x in names if not x.is_dir() and
                        PurePosixPath(x.filename).name == f["name"]]
                gate.need(len(hits)==1,"missing/ambiguous pinned member "+f["name"])
                info = hits[0]
                gate.need(info.file_size==f["bytes"],"size mismatch "+f["name"])
                raw = z.read(info)
                gate.need(hashlib.sha256(raw).hexdigest()==f["sha256"],
                          "source digest mismatch "+f["name"])
                (src/f["name"]).write_bytes(raw)
                verified.append({"name":f["name"],"sha256":f["sha256"],"bytes":len(raw)})
            result = gate.coverage(src,out)
    except (gate.Hold, OSError, ValueError, zipfile.BadZipFile, RuntimeError) as e:
        result = {"status":"HOLD_LOCAL_ARCHIVE_OR_COVERAGE","reason":str(e)[:400],
                  "score_rows":0,"model_fits":0}
    result["verified_members"]=verified
    result["network_requests"]=0
    gate.write(out/"receipt.json",result)
    print(json.dumps({k:v for k,v in result.items() if k!="population_support"},indent=2))
    return 0 if result["status"]=="PASS_SUPPORT_GATE" else 2

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--zip",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    raise SystemExit(run(a.zip,a.out))
