"""Validate exact export support; never silently drop a failed cell/year or impute a target."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from export_ee import PH_FIELDS, climate_fields, days, sha, GRID_SHA, PAIR_SHA, selected_grid

AREA=1e10

def read_group(root,prefix,ids,fields):
    files=sorted(root.glob(prefix+'*.csv'))
    assert files,f'HOLD missing export {prefix}'
    d=pd.concat([pd.read_csv(p) for p in files],ignore_index=True)
    assert set(['cell_id']+fields)<=set(d.columns),f'HOLD fields {prefix}'
    assert d.cell_id.is_unique and set(d.cell_id)==set(ids),f'HOLD cell keys {prefix}'
    d=d.set_index('cell_id').loc[ids,fields].apply(pd.to_numeric,errors='raise')
    return d,{p.name:sha(p) for p in files}

def normalize(ph,cl,y):
    lc,nat,va,ga,ba=(ph[c].to_numpy(float) for c in PH_FIELDS)
    assert np.isfinite(ph.to_numpy()).all(),'HOLD missing area summaries'
    assert (np.stack([lc,nat,va,ba])>=0).all() and (lc<=AREA+1).all()
    assert (ba<=va+1).all() and (va<=nat+1).all() and (nat<=lc+1).all()
    assert (ga>=va-1).all() and (ga<=va*len(days(y))+1).all()
    H=np.divide(ga,va,out=np.full_like(ga,np.nan),where=va>0)
    valid_frac=np.divide(va,nat,out=np.zeros_like(va),where=nat>0)
    # Baseline natural vegetation >=50% of the entire cell; annual valid support >=50% of baseline vegetation.
    ok=(nat>=.5*AREA)&(valid_frac>=.5)&np.isfinite(H)
    target=pd.DataFrame(dict(cell_id=ph.index,year=y,lc_fraction=lc/AREA,natural_fraction=nat/AREA,valid_fraction=valid_frac,best_fraction=np.divide(ba,nat,out=np.zeros_like(ba),where=nat>0),target_eligible=ok,H_doy=np.where(ok,H,np.nan)))
    t=cl.to_numpy(float)[:,0::2];v=cl.to_numpy(float)[:,1::2]
    assert np.isfinite(v).all() and ((v>=-1e-9)&(v<=1+1e-9)).all(),'HOLD invalid climate fractions'
    assert not np.isinf(t).any() and not ((np.isfinite(t))&((t< -100)|(t>70))).any(),'HOLD climate units/range'
    assert not ((v>1e-9)&~np.isfinite(t)).any(),'HOLD missing temperature despite valid pixels'
    good=np.isfinite(t)&(v>=.5)
    # Preserve per-day coverage. Do not remove low-coverage rows.
    weather=pd.DataFrame(dict(cell_id=np.repeat(cl.index.to_numpy(),len(days(y))),date=np.tile([str(d) for d in days(y)],len(cl)),temperature_c=np.where(good,t,np.nan).ravel(),valid_fraction=v.ravel()))
    return target,weather

def main():
    a=argparse.ArgumentParser();a.add_argument('--manifest',required=True,type=Path);a.add_argument('--exports',required=True,type=Path);a.add_argument('--root',type=Path,default=Path(__file__).parent);a.add_argument('--out',required=True,type=Path);p=a.parse_args()
    m=json.loads(p.manifest.read_text());assert m['grid_sha256']==GRID_SHA and m['pairs_sha256']==PAIR_SHA
    assert m['status']=='SUBMITTED_NOT_COMPLETED','HOLD manifest does not record submission'
    mode=m['mode'];assert mode in ('pilot','full')
    g,_=selected_grid(p.root,mode=='full');ids=sorted(g.cell_id.tolist());assert m['cell_ids']==ids
    years=[x['year'] for x in m['years']];assert years==sorted(set(years)) and years==list(range(min(years),max(years)+1))
    p.out.mkdir(parents=True,exist_ok=True);stats=[];hashes={};baseline=None
    for y in years:
        ph,h1=read_group(p.exports,f'payoff_macro01_{mode}_phenology_{y}',ids,PH_FIELDS)
        cl,h2=read_group(p.exports,f'payoff_macro01_{mode}_temperature_{y}',ids,climate_fields(y))
        target,weather=normalize(ph,cl,y)
        cur=target[['lc_fraction','natural_fraction']].to_numpy()
        if baseline is None:baseline=cur
        else:assert np.allclose(cur,baseline,rtol=0,atol=1e-8),'HOLD baseline land-cover support changed by year'
        hashes.update(h1);hashes.update(h2)
        target.to_csv(p.out/f'target_{y}.csv',index=False);weather.to_csv(p.out/f'temperature_{y}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
        stats.append({'year':y,'cell_years':len(target),'target_eligible':int(target.target_eligible.sum()),'climate_rows':len(weather),'climate_valid':int(weather.temperature_c.notna().sum())})
    r={'status':'COVERAGE_VALIDATED_NOT_FORECASTED','source_manifest_sha256':sha(p.manifest),'mode':mode,'years':stats,'export_sha256':hashes}
    (p.out/'coverage_receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))

if __name__=='__main__':main()
