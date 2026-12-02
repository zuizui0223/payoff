"""Authenticate in your own Earth Engine project; metadata preflight by default.
No Earth Engine requests have been executed in the ChatGPT runtime.
"""
import argparse
import hashlib
import json
from datetime import date, timedelta
from pathlib import Path
import numpy as np
import pandas as pd

GRID_SHA='1406cd6925cef1dc5a6419fc450903026508ffeaf4fe937f877d264f0c406686'
PAIR_SHA='09134347d93edb7e4a23edf7a4861535843bf849b210f64291610704440a45b4'
PH='MODIS/061/MCD12Q2'; LC='MODIS/061/MCD12Q1'; CL='ECMWF/ERA5_LAND/DAILY_AGGR'
CRS='EPSG:6933'; STEP=100000; YEARS=range(2001,2025)
PH_FIELDS=['lc_area_m2','natural_area_m2','valid_area_m2','greenup_day_area','best_area_m2']

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def days(y):return [date(y,1,1)+timedelta(days=i) for i in range((date(y,7,1)-date(y,1,1)).days)]
def climate_fields(y):return [f'{b}_{d:%Y%m%d}' for d in days(y) for b in ('T','V')]
def selected_grid(root,full):
    assert sha(root/'land_grid.csv')==GRID_SHA and sha(root/'geometry_pairs.csv')==PAIR_SHA,'geometry hash mismatch'
    g=pd.read_csv(root/'land_grid.csv');p=pd.read_csv(root/'geometry_pairs.csv')
    assert len(g)==5903 and g.cell_id.is_unique
    if full:return g,[]
    targets=p[p.complete_quartet].groupby('target_id').size();targets=sorted(targets[targets==12].index)
    chosen=[targets[i] for i in np.linspace(0,len(targets)-1,12,dtype=int)]
    sources=p[p.target_id.isin(chosen)&p.complete_quartet].source_id.tolist()
    return g[g.cell_id.isin(set(chosen+sources))].copy(),chosen

def image_for_year(ee,collection,year,bands):
    q=ee.ImageCollection(collection).filterDate(f'{year}-01-01',f'{year+1}-01-01')
    idx=q.aggregate_array('system:index').getInfo()
    if len(idx)!=1:raise RuntimeError(f'HOLD: {collection} {year} has {len(idx)} images')
    im=ee.Image(q.first());actual=im.bandNames().getInfo()
    if not set(bands)<=set(actual):raise RuntimeError(f'HOLD: missing bands in {collection} {year}')
    return im,idx[0]

def polygons(ee,g):
    return ee.FeatureCollection([ee.Feature(ee.Geometry.Rectangle([int(r.ix)*STEP,int(r.iy)*STEP,(int(r.ix)+1)*STEP,(int(r.iy)+1)*STEP],proj=CRS,geodesic=False),{'cell_id':r.cell_id}) for r in g.itertuples()])

def phenology(ee,lc,im,y,fc):
    raw=im.select('Greenup_1');doy=raw.subtract((date(y,1,1)-date(1970,1,1)).days).add(1)
    qa=im.select('QA_Detailed_1').bitwiseAnd(3)
    natural=lc.gte(1).And(lc.lte(11)).unmask(0,False)
    classified=lc.gte(1).And(lc.lte(17)).unmask(0,False)
    valid=natural.And(im.select('NumCycles').eq(1)).And(qa.lte(1)).And(im.select('QA_Overall_1').lte(1)).And(doy.gte(1)).And(doy.lte(len(days(y)))).unmask(0,False)
    best=valid.And(qa.eq(0)).And(im.select('QA_Overall_1').eq(0)).unmask(0,False)
    # Fixed equal-area sampling pixels: nominal 500 m × 500 m.
    area=ee.Image.constant(250000)
    stack=ee.Image.cat(*[b.multiply(area).rename(n) for b,n in zip([classified,natural,valid,doy.unmask(0,False).multiply(valid),best],PH_FIELDS)])
    return stack.reduceRegions(collection=fc,reducer=ee.Reducer.sum(),crs=CRS,crsTransform=[500,0,0,0,-500,0],tileScale=4)

def climate(ee,col,y,fc):
    def add(img):
        t=img.select('temperature_2m').subtract(273.15).rename('T')
        v=t.mask().unmask(0,False).rename('V')
        return t.addBands(v).copyProperties(img,['system:time_start'])
    stack=col.sort('system:time_start').map(add).toBands().rename(climate_fields(y))
    return stack.reduceRegions(collection=fc,reducer=ee.Reducer.mean(),crs=CRS,crsTransform=[10000,0,0,0,-10000,0],tileScale=4)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path(__file__).parent);ap.add_argument('--project',required=True);ap.add_argument('--start-year',type=int,default=2017);ap.add_argument('--end-year',type=int,default=2017);ap.add_argument('--full',action='store_true');ap.add_argument('--submit',action='store_true');ap.add_argument('--authenticate',action='store_true');ap.add_argument('--folder',default='PAYOFF_macro01');ap.add_argument('--manifest',type=Path,required=True);a=ap.parse_args()
    assert a.start_year in YEARS and a.end_year in YEARS and a.start_year<=a.end_year
    assert not a.manifest.exists(),'Choose a new manifest path; do not accidentally relaunch tasks.'
    g,chosen=selected_grid(a.root,a.full)
    import ee
    if a.authenticate:ee.Authenticate()
    ee.Initialize(project=a.project)
    run='full' if a.full else 'pilot';fc=polygons(ee,g)
    lci,lidx=image_for_year(ee,LC,2001,['LC_Type1']);lc=lci.select('LC_Type1')
    m={'status':'PREFLIGHT_ONLY','mode':run,'sources':{'phenology':PH,'landcover':LC,'climate':CL},'lc_image_index':lidx,'grid_sha256':GRID_SHA,'pairs_sha256':PAIR_SHA,'cell_ids':sorted(g.cell_id.tolist()),'pilot_target_ids':chosen,'years':[],'tasks':[],'climate_notice':'Contains modified Copernicus Climate Change Service Information [2001–2024]. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus Information or Data it contains.'}
    def save():a.manifest.write_text(json.dumps(m,indent=2)+'\n')
    # Verify every requested year and daily timestamp before launching any export.
    ready=[]
    for y in range(a.start_year,a.end_year+1):
        ph,pidx=image_for_year(ee,PH,y,['Greenup_1','NumCycles','QA_Detailed_1','QA_Overall_1'])
        col=ee.ImageCollection(CL).filterDate(f'{y}-01-01',f'{y}-07-01').sort('system:time_start')
        observed=[date(1970,1,1)+timedelta(days=int(t)//86400000) for t in col.aggregate_array('system:time_start').getInfo()]
        if observed!=days(y):raise RuntimeError(f'HOLD: climate date census failed for {y}')
        assert 'temperature_2m' in ee.Image(col.first()).bandNames().getInfo()
        m['years'].append({'year':y,'phenology_image_index':pidx,'climate_days':len(observed),'climate_first':str(observed[0]),'climate_last':str(observed[-1]),'climate_indices':col.aggregate_array('system:index').getInfo()})
        ready.append((y,ph,col))
    save();print('metadata verified',len(g),len(ready),'years',flush=True)
    if not a.submit:return
    m['status']='SUBMITTING_NOT_COMPLETED';save()
    for y,ph,col in ready:
        for kind,table,fields in [('phenology',phenology(ee,lc,ph,y,fc),PH_FIELDS),('temperature',climate(ee,col,y,fc),climate_fields(y))]:
            prefix=f'payoff_macro01_{run}_{kind}_{y}'
            task=ee.batch.Export.table.toDrive(collection=table,description=prefix,folder=a.folder,fileNamePrefix=prefix,fileFormat='CSV',selectors=['cell_id']+fields)
            task.start();m['tasks'].append({'year':y,'kind':kind,'prefix':prefix,'id':task.id});save();print('submitted',prefix,task.id,flush=True)
    m['status']='SUBMITTED_NOT_COMPLETED';save()

if __name__=='__main__':main()
