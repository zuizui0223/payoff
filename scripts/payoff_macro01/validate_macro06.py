"""Macro06: verify original annual native MODIS, and separate center-only weather.
No main-grid score. Optional scoring requires a reviewed, unchanged support receipt.
"""
import argparse, csv, datetime as dt, hashlib, importlib.util, io, json, re, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from pyproj import Transformer
from forecast_macro import fold, YEARS, TEST

MODIS04_SHA='1f7fc7bba3cddbe6d1660721469de645259ada3c8b8355333c057076516bbedb'
MACRO05_SHA='fca6e24ebc65c3e844dabdaf82f9419e51232c1b0165ee846ce894ceeedbe886'
GRID='1406cd6925cef1dc5a6419fc450903026508ffeaf4fe937f877d264f0c406686'
PAIRS='09134347d93edb7e4a23edf7a4861535843bf849b210f64291610704440a45b4'
BANDS={'greenup':'Greenup.Num_Modes_01','cycles':'NumCycles','overall':'QA_Overall.Num_Modes_01','detailed':'QA_Detailed.Num_Modes_01'}
ID=['x+000_y+049','x-001_y+051','x+003_y+050','x-001_y+047','x-003_y+049']

def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,msg):
    if not v:raise ValueError('HOLD: '+msg)

def load(path,digest):
    b=path.read_bytes();need(sha(b)==digest,'archive digest')
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'ZIP integrity');return {n:z.read(n) for n in z.namelist()}

def verify_responses(files,entries):
    for e in entries:
        if e['status']=='RECEIVED':
            ext='.csv' if e.get('accept')=='text/csv' else '.json';name=e['name']+ext
            need(e['http_status']==200 and name in files and sha(files[name])==e['sha256'] and len(files[name])==e['bytes'],'response '+name)
    return {e['name'] for e in entries if e['status']=='RECEIVED'}

def geom(d):return (float(d['xllcorner']),float(d['yllcorner']),float(d['cellsize']),int(d['nrows']),int(d['ncols']))
def witnesses(raw,prod):
    out={}
    for row in csv.reader(io.StringIO(raw.decode('utf-8-sig'))):
        if not row or not row[0].startswith(prod+'.'):continue
        p=row[0].split('.');need(len(p)>=6 and p[3]=='061' and p[2]=='h18v04' and len(row)==6,'point collection/tile/record');year=int(p[1][1:5]);need(p[1]==f'A{year}001' and row[1]==prod and row[2]==p[1] and row[4]==p[4],'point identity')
        band='.'.join(p[5:]);w=out.setdefault(year,{})
        need(band not in w,'duplicate point band');w[band]=(p[4],int(row[5]))
    return out

def area(raw,band,g,c):
    d=json.loads(raw);need(geom(d)==g,'area geometry changed');need(abs(float(d['latitude'])-c['lat'])<1e-7 and abs(float(d['longitude'])-c['lon'])<1e-7,'area coordinate changed');out={}
    for r in d['subset']:
        y=int(r['modis_date'][1:5]);need(r['modis_date']==f'A{y}001' and r['band']==band and r['tile']=='h18v04' and y not in out,'area identity')
        a=np.asarray(r['data']);need(a.size==g[3]*g[4] and np.isfinite(a).all() and (a%1==0).all(),'native values');out[y]=(r['proc_date'],a.reshape(g[3:]).astype(np.int64))
    return out

def summarize(arr,i,j,year):
    b={k:v[i,j] for k,v in arr.items()};lc=b['lc'];natural=(lc>=1)&(lc<=11);classified=(lc>=1)&(lc<=17)
    H=b['greenup']-(dt.date(year,1,1)-dt.date(1970,1,1)).days+1;n_days=(dt.date(year,7,1)-dt.date(year,1,1)).days
    qa=b['detailed']&3;valid=natural&(b['cycles']==1)&(b['overall']>=0)&(b['overall']<=1)&(b['detailed']>=0)&(b['detailed']<=16383)&(qa<=1)&(H>=1)&(H<=n_days)
    best=valid&(b['overall']==0)&(qa==0);n=int(natural.sum());k=int(valid.sum());ok=n>=20000 and k>=n*.5 and k>0
    return dict(natural_samples=n,valid_samples=k,best_samples=int(best.sum()),classified_samples=int(classified.sum()),natural_fraction=n/40000,valid_fraction=k/n if n else 0, H_doy=float(H[valid].mean()) if ok else None, target_eligible=bool(ok))

def target(files,prior,c,ok):
    orig=json.loads(prior['lc.json']);g=geom(orig);need('lc' in ok and 'lc_point' in ok,'missing LC')
    mod=importlib.util.spec_from_file_location('macro04',Path(__file__).with_name('aggregate_native_cell.py'));m=importlib.util.module_from_spec(mod);mod.loader.exec_module(m)
    l=area(files['lc.json'],'LC_Type1',g,c)[2001];lp=witnesses(files['lc_point.csv'],'MCD12Q1')[2001]['LC_Type1'];need(l[0]==lp[0],'LC production mismatch');need(np.array_equal(l[1],np.asarray(orig['subset'][0]['data']).reshape(g[3:])),'baseline LC differs from Macro04')
    t=Transformer.from_crs(6933,m.SINU,always_xy=True);x,y=np.meshgrid(np.arange(250,100000,500),4900000+np.arange(250,100000,500));sx,sy=t.transform(x,y);i,j,mask=m.index(g,sx,sy);need(mask.all() and i.size==40000,'geometry incomplete');t0=Transformer.from_crs(4326,m.SINU,always_xy=True);cx,cy=t0.transform(c['lon'],c['lat']);pi,pj,po=m.index(g,np.array(cx),np.array(cy));need(bool(po) and int(l[1][pi,pj])==lp[1],'LC center witness')
    shifts=[]
    for dx in (-.1,.1):
        for dy in (-.1,.1):
            ii,jj,kk=m.index((g[0]+dx,g[1]+dy,*g[2:]),sx,sy);need(kk.all(),'corner sensitivity coverage');shifts.append((ii,jj))
    rows=[]
    for lo,hi in [(2001,2008),(2009,2016),(2017,2024)]:
        suffix=f'_{lo}_{hi}'
        try:
            need(all(k+suffix in ok for k in [*BANDS,'point']),'batch not retrieved')
            w=witnesses(files['point'+suffix+'.csv'],'MCD12Q2');v={k:area(files[k+suffix+'.json'],band,g,c) for k,band in BANDS.items()}
            need(all(set(a)<=set(range(lo,hi+1)) for a in [w,*v.values()]),'unexpected date in batch')
        except (ValueError,KeyError,TypeError) as e:
            rows.extend(dict(year=y,status='HOLD_BATCH',reason=str(e),target_eligible=False,H_doy=None) for y in range(lo,hi+1));continue
        for y in range(lo,hi+1):
            try:
                arr={'lc':l[1]}
                for k,band in BANDS.items():
                    prod,a=v[k][y];point=w[y][band];need(prod==point[0] and a[pi,pj]==point[1],'point and area mismatch');arr[k]=a
                    if y==2017:
                        old=json.loads(prior[k+'.json'])['subset'][0];need(prod==old['proc_date'] and np.array_equal(a,np.asarray(old['data']).reshape(g[3:])),'2017 baseline array changed')
                z=summarize(arr,i,j,y);ss=[summarize(arr,ii,jj,y) for ii,jj in shifts];h=[q['H_doy'] for q in [z,*ss] if q['H_doy'] is not None]
                rows.append(dict(year=y,status='RECONSTRUCTED',**z,corner_H_min=min(h) if h else None,corner_H_max=max(h) if h else None,corner_eligibility_stable=all(q['target_eligible']==z['target_eligible'] for q in ss)))
            except (ValueError,KeyError,TypeError) as e:rows.append(dict(year=y,status='HOLD_YEAR',reason=str(e),target_eligible=False,H_doy=None))
    z=next(r for r in rows if r['year']==2017);need(z['status']=='RECONSTRUCTED' and abs(z['H_doy']-77.2258786363038)<1e-9 and z['valid_samples']==22791,'2017 reference not reproduced')
    return rows

def temperature(files,rec,prior,ok):
    T=np.full((5,24,182),np.nan);audit=[];rows=[];ref=json.loads(prior['weather_centers.json']);pts=[(c['lat'],c['lon']) for c in rec['design']['cells']]
    for y in YEARS:
        name=f'centers_{y}';dates=pd.date_range(f'{y}-01-01',f'{y}-06-30').strftime('%Y-%m-%d').tolist()
        try:
            need(name in ok,'not retrieved');d=json.loads(files[name+'.json']);need(isinstance(d,list) and len(d)==5,'weather cardinality');vs=[]
            for k,(x,(lat,lon)) in enumerate(zip(d,pts)):
                need(x['utc_offset_seconds']==0 and x['daily']['time']==dates and x['daily_units']['temperature_2m_mean']=='°C','weather dates/units');need(abs(x['latitude']-lat)<=.0501 and abs((x['longitude']-lon+180)%360-180)<=.0501,'served grid not nearest')
                if 'location_id' in x:need(x['location_id']==k,'location order')
                a=np.asarray(x['daily']['temperature_2m_mean'],float);need(a.shape==(len(dates),) and not np.isinf(a).any() and np.all((a[np.isfinite(a)]>=-100)&(a[np.isfinite(a)]<=70)),'weather values');vs.append(a)
                if y==2017:need((x['latitude'],x['longitude'])==(ref[k]['latitude'],ref[k]['longitude']) and np.array_equal(a,ref[k]['daily']['temperature_2m_mean'],equal_nan=True),'2017 center weather mismatch')
            T[:,int(y)-2001,:len(dates)]=vs;audit.append(dict(year=int(y),status='RECEIVED_VALIDATED',finite=int(np.isfinite(vs).sum()),expected=5*len(dates)))
        except (KeyError,ValueError,TypeError) as e:audit.append(dict(year=int(y),status='HOLD',reason=str(e),finite=0,expected=5*len(dates)))
        for k,cell in enumerate(ID):
            rows.extend(dict(cell_id=cell,date=d,temperature_c=float(v) if np.isfinite(v) else None) for d,v in zip(dates,T[k,int(y)-2001,:len(dates)]))
    return T,audit,rows

def main():
    p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--sha256',required=True);p.add_argument('--prior04',type=Path,required=True);p.add_argument('--prior05',type=Path,required=True);p.add_argument('--grid',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--approved-support',type=Path);a=p.parse_args()
    files=load(a.archive,a.sha256);prior04=load(a.prior04,MODIS04_SHA);prior05=load(a.prior05,MACRO05_SHA);rec=json.loads(files['receipt.json']);cells=rec['design']['cells'];need([c['cell_id'] for c in cells]==ID,'fixed quartet IDs');need(sha((a.grid/'land_grid.csv').read_bytes())==GRID and sha((a.grid/'geometry_pairs.csv').read_bytes())==PAIRS,'geometry hashes');g=pd.read_csv(a.grid/'land_grid.csv').set_index('cell_id');pairs=pd.read_csv(a.grid/'geometry_pairs.csv');q=pairs[(pairs.target_id==ID[0])&(pairs.band_km==250)&pairs.complete_quartet].set_index('direction').loc[['N','E','S','W']];need(q.source_id.tolist()==ID[1:],'fixed quartet');dist=q.distance_km.to_numpy(float)
    for c in cells:
        v=g.loc[c['cell_id']];need(int(v.ix)==c['ix'] and int(v.iy)==c['iy'] and abs(v.lat-c['lat'])<1e-9 and abs(v.lon-c['lon'])<1e-9,'cell coordinate')
    ok=verify_responses(files,rec['modis']+rec['weather']);rows=target(files,prior04,cells[0],ok);T,weather,wrows=temperature(files,rec,prior05,ok);H=np.full((5,24),np.nan)
    for z in rows:
        if z['target_eligible']:H[0,z['year']-2001]=z['H_doy']
    support=[]
    for mode in ('nominal','actual'):
        for y in TEST:
            z,_=fold(H,T,0,[1,2,3,4],dist,250,y-2001,mode,False);support.append(dict(year=y,mode=mode,**z))
    digest=sha(json.dumps(support,sort_keys=True,allow_nan=False).encode());meta=dict(status='CENTER_ONLY_SUPPORT_NO_SCORES',archive_sha256=a.sha256,validator_sha256=sha(Path(__file__).read_bytes()),forecast_sha256=sha(Path(__file__).with_name('forecast_macro.py').read_bytes()),support_digest=digest,admitted_main_rows=0,source_requests=dict(modis=len(rec['modis']),weather=len(rec['weather']),received=len(ok)),targets=rows,weather=weather,support=support,eligible_nominal_years=sum(r['mode']=='nominal' and r['status']=='ELIGIBLE_NOT_SCORED' for r in support))
    a.out.mkdir(parents=True,exist_ok=False);pd.DataFrame(rows).to_csv(a.out/'target_annual.csv',index=False);pd.DataFrame(wrows).to_csv(a.out/'centers_daily.csv.gz',index=False,compression={'method':'gzip','mtime':0});(a.out/'support.json').write_text(json.dumps(meta,indent=2,allow_nan=False)+'\n')
    if a.approved_support:
        old=json.loads(a.approved_support.read_text());need(all(old[k]==meta[k] for k in ('status','archive_sha256','validator_sha256','forecast_sha256','support_digest')),'support receipt mismatch')
        pred=[]
        for mode in ('nominal','actual'):
            for y in TEST:
                z,b=fold(H,T,0,[1,2,3,4],dist,250,y-2001,mode,True);pred.extend(dict(year=y,mode=mode,**v) for v in b)
        summary=[]
        if pred:
            d=pd.DataFrame(pred);d.to_csv(a.out/'predictions.csv',index=False)
            for key,t in d.groupby(['mode','speed','direction']):
                summary.append(dict(mode=key[0],speed=int(key[1]),direction=key[2],n_years=len(t),local_mse=float(t.local_error.mean()),combined_mse=float(t.combined_error.mean()),remote_gain=float(t.remote_gain.mean()),improved_years=int((t.remote_gain>0).sum())))
        result=dict(status='CENTER_ONLY_DESCRIPTIVE_SCORES' if pred else 'HOLD_NO_ELIGIBLE_FOLDS',support_digest=digest,rows=len(pred),summary=summary,admitted_main_rows=0);(a.out/'scores.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
    print(json.dumps({'target_reconstructed':sum(z['status']=='RECONSTRUCTED' for z in rows),'target_eligible':sum(z['target_eligible'] for z in rows),'weather_finite':sum(z['finite'] for z in weather),'weather_expected':sum(z['expected'] for z in weather),'eligible_nominal_years':meta['eligible_nominal_years'],'support':support},indent=2))
if __name__=='__main__':main()
