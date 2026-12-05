"""Four fixed interior point witnesses; no target admission or annual score."""
import json
from pathlib import Path
import acquire_macro08_targets as m
P=Path('data/payoff_macro12_boundary_probe_design_20261205.json')
out=Path('macro12_boundary');out.mkdir()
d=json.loads(P.read_text());s=m.Source(out);rows=[]
for i,p in enumerate(d['points']):
    try:
        q=m.witness(s.get('point_'+str(i),'MCD12Q1',2001,p['lat'],p['lon'],0,0,point=True),'MCD12Q1',2001,p['tile'])
        proc,v=q['LC_Type1'];rows.append(dict(point=i,actual_class=v,actual_proc=proc,match=proc==p['proc'] and v==p['class']))
    except Exception as e:rows.append(dict(point=i,match=False,error=str(e)[:250]))
    if s.refused:break
r=dict(status='BOUNDARY_WITNESS_DIAGNOSTIC_ONLY',points=rows,requests=s.entries,match_count=sum(x['match'] for x in rows),admitted_targets=0)
(out/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print('BOUNDARY_WITNESS='+json.dumps(r))
