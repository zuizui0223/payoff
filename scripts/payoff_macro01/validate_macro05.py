"""Validate Macro05 actual source responses; preserve separate native/API diagnostic.
Requires the prior exact Macro04 full-cell receipt and aggregate_native_cell.py.
Not admission of the frozen Earth Engine dataset or forecast results.
"""
import argparse,csv,hashlib,io,json,zipfile,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pyproj import Transformer

GRID='1406cd6925cef1dc5a6419fc450903026508ffeaf4fe937f877d264f0c406686'
PAIRS='09134347d93edb7e4a23edf7a4861535843bf849b210f64291610704440a45b4'
ORDER=['target','N','E','S','W']
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def point_witness(files,c,w):
    z={};meta={}
    for prod,day in [('MCD12Q1','A2001001'),('MCD12Q2','A2017001')]:
        name=f"{c['cell_id']}_{w['tile']}_{prod}.csv"
        rows=list(csv.reader(io.StringIO(files[name].decode('utf-8-sig'))))
        records=[r for r in rows if r and r[0].startswith(prod+'.')]
        need(bool(records),'missing point CSV product '+prod)
        p=[r[0].split('.') for r in records]
        need(all(len(v)>=6 and v[1]==day and v[2]==w['tile'] and v[3]=='061' for v in p),'point date/tile/version mismatch')
        need(len({v[4] for v in p})==1 and all(len(r)==6 for r in records),'point record shape')
        meta[prod]=p[0][4]
        for r,v in zip(records,p):
            band='.'.join(v[5:]);need(band not in z,'duplicate witness band');z[band]=int(r[5])
    return z,meta

def satellite(files,c,mod):
    geom=None;arr={};pointmeta={};witnesses=[]
    for w in c['witness']:
        z,meta=point_witness(files,c,w);pointmeta[w['tile']]=meta;witnesses.append((w,z))
    for key,(prod,day,band) in mod.BANDS.items():
        d=json.loads(files[c['cell_id']+'_'+key+'.json']);r=d['subset'];need(len(r)==1,'multiple subset rows')
        v=r[0];need(v['band']==band and v['modis_date']==day,'wrong band/year')
        need(v['tile'] in pointmeta and v['proc_date']==pointmeta[v['tile']][prod],'center tile production witness absent')
        g=(float(d['xllcorner']),float(d['yllcorner']),float(d['cellsize']),int(d['nrows']),int(d['ncols']))
        need(abs(float(d['latitude'])-c['lat'])<1e-6 and abs(float(d['longitude'])-c['lon'])<1e-6,'response coordinates')
        if geom is None:geom=g
        else:need(geom==g,'band geometry mismatch')
        a=np.asarray(v['data']);need(a.size==g[3]*g[4] and np.isfinite(a).all() and (a%1==0).all(),'native value census')
        arr[key]=a.reshape(g[3],g[4]).astype(np.int64)
    t=Transformer.from_crs(4326,mod.SINU,always_xy=True);verified=0
    for w,z in witnesses:
        x,y=t.transform(w['lon'],w['lat']);i,j,ok=mod.index(geom,np.array(x),np.array(y));need(bool(ok),'point outside returned array')
        for k,(_,_,band) in mod.BANDS.items():
            need(int(arr[k][i,j])==z[band],f"witness mismatch {w['tile']} {band}");verified+=1
    result,_,_=mod.calc(geom,arr,c['ix'],c['iy']);need(result['covered']==40000,'native rectangle incomplete')
    return dict(status='NATIVE_AGGREGATE_DIAGNOSTIC',native_geometry=geom,point_values_verified=verified,tile_witnesses=pointmeta,**result)

def weather(files,entry):
    data=json.loads(files[entry['name']+'.json']);items=data if isinstance(data,list) else [data];pts=entry['requested_points'];need(len(items)==len(pts),'weather response cardinality')
    dates=pd.date_range('2017-01-01','2017-06-30').strftime('%Y-%m-%d').tolist();out=[]
    for i,(x,(lat,lon)) in enumerate(zip(items,pts)):
        need(not x.get('error',False),'provider error');need(x['utc_offset_seconds']==0,'non-UTC weather');need(x['daily']['time']==dates,'daily date support');need(x['daily_units']['temperature_2m_mean']=='°C','temperature units')
        if 'location_id' in x:need(int(x['location_id'])==i,'provider returned different location order')
        y=np.array(x['daily']['temperature_2m_mean'],float);need(len(y)==181 and not np.isinf(y).any() and np.all((y[np.isfinite(y)]>=-100)&(y[np.isfinite(y)]<=70)),'temperature range/shape')
        # Report actual served grid and its distance from requested coordinates. No implicit source mask reconstruction.
        actual=(float(x['latitude']),float(x['longitude']));dlon=abs((actual[1]-lon+180)%360-180)
        out.append(dict(request_lat=lat,request_lon=lon,served_lat=actual[0],served_lon=actual[1],nearest_0_1deg=abs(actual[0]-lat)<=.0501 and dlon<=.0501,temperature_c=y))
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--sha256',required=True);p.add_argument('--grid-root',type=Path,required=True);p.add_argument('--prior',type=Path,required=True);p.add_argument('--prior-script',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    import importlib.util
    s=importlib.util.spec_from_file_location('macro04',a.prior_script);mod=importlib.util.module_from_spec(s);s.loader.exec_module(mod)
    need(sha((a.grid_root/'land_grid.csv').read_bytes())==GRID and sha((a.grid_root/'geometry_pairs.csv').read_bytes())==PAIRS,'geometry hashes');g=pd.read_csv(a.grid_root/'land_grid.csv').set_index('cell_id');pairs=pd.read_csv(a.grid_root/'geometry_pairs.csv')
    raw=a.archive.read_bytes();need(sha(raw)==a.sha256,'archive digest')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:need(z.testzip() is None,'CRC');files={n:z.read(n) for n in z.namelist()}
    rec=json.loads(files['receipt.json']);design=rec['design'];cells=design['cells'];ids=[c['cell_id'] for c in cells];q=pairs[(pairs.target_id==ids[0])&(pairs.band_km==250)&pairs.complete_quartet].set_index('direction');need(ids[1:]==q.loc[ORDER[1:]].source_id.tolist(),'wrong quartet')
    for c in cells:
        r=g.loc[c['cell_id']];need(int(r.ix)==c['ix'] and int(r.iy)==c['iy'] and abs(r.lat-c['lat'])<1e-9 and abs(r.lon-c['lon'])<1e-9,'geometry coordinates')
    for e in rec['modis']+rec['weather']:
        if e['status']=='RECEIVED':
            ext='.csv' if e['accept']=='text/csv' else '.json';need(e['http_status']==200 and sha(files[e['name']+ext])==e['sha256'],'source response digest')
    prior=json.loads(a.prior.read_text());need(prior['cell_id']==ids[0] and prior['year']==2017,'prior cell/year');ss=[dict(cell_id=ids[0],direction='target',status='REUSED_MACRO04',**prior['full'])]
    for c,d in zip(cells[1:],ORDER[1:]):
        try:res=satellite(files,c,mod)
        except (KeyError,ValueError,AssertionError) as e:res=dict(status='HOLD',reason=str(e))
        ss.append(dict(cell_id=c['cell_id'],direction=d,**res))
    wrecords={};fail=[]
    for entry in rec['weather']:
        if entry['status']!='RECEIVED':fail.append(dict(name=entry['name'],status=entry['status'],http_status=entry.get('http_status')));continue
        try:wrecords[entry['name']]=weather(files,entry)
        except (KeyError,ValueError,AssertionError) as e:fail.append(dict(name=entry['name'],reason=str(e)))
    out=dict(status='NATIVE_AND_PUBLIC_API_PILOT_ONLY',source_sha256=a.sha256,source_doi=['10.5067/MODIS/MCD12Q2.061','10.5067/MODIS/MCD12Q1.061'],year=2017,cells=ss,weather_failures=fail,weather_batches={},admitted_frozen_main_rows=0,forecast_scores=0)
    for name,w in wrecords.items():
        out['weather_batches'][name]=dict(points=len(w),days=181,finite_values=sum(int(np.isfinite(r['temperature_c']).sum()) for r in w),nearest_points=sum(r['nearest_0_1deg'] for r in w),unique_served_points=len({(r['served_lat'],r['served_lon']) for r in w}))
    if all('weather_target_'+str(i) in wrecords for i in (0,25,50,75)):
        w=sum([wrecords['weather_target_'+str(i)] for i in (0,25,50,75)],[]);need(len(w)==100,'target sample count')
        x,y=np.meshgrid(np.arange(5000,100000,10000),4900000+np.arange(5000,100000,10000));lon,lat=Transformer.from_crs(6933,4326,always_xy=True).transform(x,y);need(np.max(abs(lat.ravel()-np.array([r['request_lat'] for r in w])))<1e-6 and np.max(abs(lon.ravel()-np.array([r['request_lon'] for r in w])))<1e-6,'target fixed sample geometry')
        z=np.stack([r['temperature_c'] for r in w]);n=np.isfinite(z).sum(axis=0);near=all(r['nearest_0_1deg'] for r in w)
        out['weather_target']=dict(points=100,days=181,finite_values=int(n.sum()),min_daily_support=int(n.min()),all_nearest=near,unique_served_points=len({(r['served_lat'],r['served_lon']) for r in w}),mean_available=float(np.nanmean(z)) if n.sum() else None)
        if near:
            mean=np.divide(np.nansum(z,axis=0),n,out=np.full(181,np.nan),where=n>=50)
            pd.DataFrame(dict(date=pd.date_range('2017-01-01','2017-06-30').strftime('%Y-%m-%d'),temperature_c=mean,api_returned_fraction=n/100)).to_csv(a.out.with_name('target_api_daily_2017.csv'),index=False)
    if 'weather_centers' in wrecords:
        w=wrecords['weather_centers'];need(len(w)==5,'center count');out['weather_centers']=[dict(cell_id=c['cell_id'],nearest=r['nearest_0_1deg'],served_lat=r['served_lat'],served_lon=r['served_lon'],finite_days=int(np.isfinite(r['temperature_c']).sum()),mean_c=float(np.nanmean(r['temperature_c'])) if np.isfinite(r['temperature_c']).any() else None) for c,r in zip(cells,w)]
    a.out.write_text(json.dumps(out,indent=2,allow_nan=False)+'\n');print(json.dumps(out,indent=2,allow_nan=False))
if __name__=='__main__':main()
