"""Macro20: three held-out five-cell climate quartets, public bulk data with original source guards."""
import argparse,importlib.metadata,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import acquire_macro07_area as a
import acquire_macro07_chunks as c
from pyproj import Transformer,Geod
D=Path('data/payoff_macro20_three_climate_design_20261206.json')
GROUPS={str(i):list(range(2001,2025))[i::6] for i in range(6)}
def main():
    p=argparse.ArgumentParser();p.add_argument('--group',choices=GROUPS,required=True);p.add_argument('--out',type=Path,required=True);x=p.parse_args()
    design=json.loads(D.read_text());cells=design['cells'];assert len(cells)==15 and len({v['cell_id'] for v in cells})==15
    lookup={v['cell_id']:v for v in cells}
    t=Transformer.from_crs(6933,4326,always_xy=True);geod=Geod(ellps='WGS84')
    max_coordinate_residual=0.
    for v in cells:
        lon,lat=t.transform((v['ix']+.5)*1e5,(v['iy']+.5)*1e5)
        max_coordinate_residual=max(max_coordinate_residual,abs(lon-v['lon']),abs(lat-v['lat']))
    assert max_coordinate_residual<1e-7, f'coordinate residual exceeds prior validated bound: {max_coordinate_residual}'
    for quart in design['quartets']:
        root=lookup[quart['target_id']];assert [q['direction'] for q in quart['sources']]==['N','E','S','W']
        for q in quart['sources']:
            v=lookup[q['source_id']];assert abs(geod.inv(root['lon'],root['lat'],v['lon'],v['lat'])[2]/1000-q['distance_km'])<1e-6
    a.DESIGN=D;pts=a.points();assert len(pts)==1515
    # Strong discrete identity guard: expected indices computed independently from the
    # previously hash-verified geometry tables, not from this runner's outcome data.
    raw=''.join(f"{p['cell_id']},{p['role']},{p['sample']},{p['x']},{p['y']}\n" for p in pts).encode()
    native_sha=hashlib.sha256(raw).hexdigest()
    assert native_sha=='1291b5ca6cc6ca9506c9148814d3252175bf349aa1c42f521e820fc7b328794e', f'native index identity failed: {native_sha}'
    print('MACRO20_GEOMETRY='+json.dumps(dict(max_coordinate_residual_deg=max_coordinate_residual,native_index_sha256=native_sha,points=len(pts))),flush=True)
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
    print('MACRO20_CLIMATE='+json.dumps(rows),flush=True)
if __name__=='__main__':main()
