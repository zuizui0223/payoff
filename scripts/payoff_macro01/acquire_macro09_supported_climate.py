"""Macro09: fixed 15 supported cells, public bulk data with original source guards."""
import argparse,importlib.metadata,json
from pathlib import Path
import numpy as np
import pandas as pd
import acquire_macro07_area as a
import acquire_macro07_chunks as c
from acquire_macro08_targets import idcheck
D=Path('data/payoff_macro09_supported_climate_batch_20261204.json')
OLD=Path('data/payoff_macro08_fixed_quartets_20261202.json')
GROUPS={str(i):[y for y in range(2001,2025) if y!=2017][i::6] for i in range(6)}
def main():
    p=argparse.ArgumentParser();p.add_argument('--group',choices=GROUPS,required=True);p.add_argument('--out',type=Path,required=True);x=p.parse_args()
    design=json.loads(D.read_text());old=json.loads(OLD.read_text());cells=idcheck(old)
    assert len(design['cells'])==15 and all(cells[z['cell_id']]==z for z in design['cells'])
    a.DESIGN=D;pts=a.points();assert len(pts)==1515
    x.out.mkdir(exist_ok=False);pd.DataFrame(pts).to_csv(x.out/'sample_points.csv',index=False)
    (x.out/'environment.json').write_text(json.dumps({k:importlib.metadata.version(k) for k in ('omfiles','numpy','pandas','pyproj','requests')},indent=2))
    rows=[]
    for y in GROUPS[x.group]:
        # Any failed source stops this shard; preserve earlier successful years.
        if y<=2021:a.read_year(y,pts,x.out)
        else:c.acquire(y,pts,x.out)
        # Independent recomputation from saved hourly file before marking validated.
        raw=np.load(x.out/f'hourly_{y}.npz',allow_pickle=False)['values'];d=np.load(x.out/f'daily_{y}.npz',allow_pickle=False)['values']
        n=d.shape[1];assert raw.shape==(1515,n*24) and d.shape==(1515,n)
        h=raw.reshape(1515,n,24).astype(float);complete=np.isfinite(h).all(axis=2);v=np.where(complete,np.nansum(h,axis=2)/24,np.nan)
        assert np.array_equal(v,d,equal_nan=True)
        table=pd.read_csv(x.out/f'area_{y}.csv');assert len(table)==15*n
        for cell in dict.fromkeys(z['cell_id'] for z in pts):
            ids=[i for i,z in enumerate(pts) if z['cell_id']==cell and z['role']=='area'];assert len(ids)==100
            vals=v[ids];valid=np.isfinite(vals).sum(axis=0);means=np.divide(np.nansum(vals,axis=0),valid,out=np.full(n,np.nan),where=valid>=50)
            q=table[table.cell_id==cell];assert np.allclose(q.temperature_c,means,atol=1e-12,rtol=0,equal_nan=True) and np.allclose(q.valid_fraction,valid/100,atol=1e-12,rtol=0)
        rows.append(dict(year=y,area_rows=len(table),area_valid=int(table.temperature_c.notna().sum()),hourly_finite=int(np.isfinite(raw).sum())))
        (x.out/'validation.json').write_text(json.dumps({'status':'INDEPENDENT_AGGREGATION_CHECK','years':rows},indent=2)+'\n')
    print('MACRO09_CLIMATE='+json.dumps(rows),flush=True)
if __name__=='__main__':main()
