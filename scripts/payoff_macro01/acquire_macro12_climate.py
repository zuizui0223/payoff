"""Macro09: first held-out five-cell climate quartet, public bulk data with original source guards."""
import argparse,importlib.metadata,json
from pathlib import Path
import numpy as np
import pandas as pd
import acquire_macro07_area as a
import acquire_macro07_chunks as c
from pyproj import Transformer,Geod
D=Path('data/payoff_macro12_first_holdout_climate_20261205.json')
GROUPS={str(i):list(range(2001,2025))[i::6] for i in range(6)}
def main():
    p=argparse.ArgumentParser();p.add_argument('--group',choices=GROUPS,required=True);p.add_argument('--out',type=Path,required=True);x=p.parse_args()
    design=json.loads(D.read_text());cells=design['cells'];assert len(cells)==5 and cells[0]['cell_id']==design['target']
    t=Transformer.from_crs(6933,4326,always_xy=True);geod=Geod(ellps='WGS84')
    for v in cells:
        lon,lat=t.transform((v['ix']+.5)*1e5,(v['iy']+.5)*1e5);assert abs(lon-v['lon'])<1e-8 and abs(lat-v['lat'])<1e-8
    for v,q in zip(cells[1:],design['quartet']):
        assert v['cell_id']==q['source_id'] and abs(geod.inv(cells[0]['lon'],cells[0]['lat'],v['lon'],v['lat'])[2]/1000-q['distance_km'])<1e-6
    a.DESIGN=D;pts=a.points();assert len(pts)==505
    x.out.mkdir(exist_ok=False);pd.DataFrame(pts).to_csv(x.out/'sample_points.csv',index=False)
    (x.out/'environment.json').write_text(json.dumps({k:importlib.metadata.version(k) for k in ('omfiles','numpy','pandas','pyproj','requests')},indent=2))
    rows=[]
    for y in GROUPS[x.group]:
        # Any failed source stops this shard; preserve earlier successful years.
        if y<=2021:a.read_year(y,pts,x.out)
        else:c.acquire(y,pts,x.out)
        # Independent recomputation from saved hourly file before marking validated.
        raw=np.load(x.out/f'hourly_{y}.npz',allow_pickle=False)['values'];d=np.load(x.out/f'daily_{y}.npz',allow_pickle=False)['values']
        n=d.shape[1];assert raw.shape==(505,n*24) and d.shape==(505,n)
        h=raw.reshape(505,n,24).astype(float);complete=np.isfinite(h).all(axis=2);v=np.where(complete,np.nansum(h,axis=2)/24,np.nan)
        assert np.array_equal(v,d,equal_nan=True)
        table=pd.read_csv(x.out/f'area_{y}.csv');assert len(table)==5*n
        for cell in dict.fromkeys(z['cell_id'] for z in pts):
            ids=[i for i,z in enumerate(pts) if z['cell_id']==cell and z['role']=='area'];assert len(ids)==100
            vals=v[ids];valid=np.isfinite(vals).sum(axis=0);means=np.divide(np.nansum(vals,axis=0),valid,out=np.full(n,np.nan),where=valid>=50)
            q=table[table.cell_id==cell];assert np.allclose(q.temperature_c,means,atol=1e-12,rtol=0,equal_nan=True) and np.allclose(q.valid_fraction,valid/100,atol=1e-12,rtol=0)
        rows.append(dict(year=y,area_rows=len(table),area_valid=int(table.temperature_c.notna().sum()),hourly_finite=int(np.isfinite(raw).sum())))
        (x.out/'validation.json').write_text(json.dumps({'status':'INDEPENDENT_AGGREGATION_CHECK','years':rows},indent=2)+'\n')
    print('MACRO12_CLIMATE='+json.dumps(rows),flush=True)
if __name__=='__main__':main()
