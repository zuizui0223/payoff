"""Read documented public 504-hour objects for 2022–24, unchanged footprint."""
import argparse,calendar,datetime as dt,importlib.metadata,json
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from omfiles import OmFileReader
from acquire_macro07_area import points,PublicRanges,BASE,NX,NY,need,sha
CHUNK=504
def hour(year,month,day):
    return int(dt.datetime(year,month,day,tzinfo=dt.timezone.utc).timestamp())//3600
def acquire(year,pts,out):
    start,end=hour(year,1,1),hour(year,7,1);days=(end-start)//24
    need(days==181+calendar.isleap(year),'Gregorian calendar')
    A=np.full((len(pts),end-start),np.nan,dtype=np.float32);filled=np.zeros(end-start,dtype=bool);objects=[]
    iy=defaultdict(set)
    for p in pts:iy[p['y']].add(p['x'])
    for idx in range(start//CHUNK,(end-1)//CHUNK+1):
        need(904<=idx<=989,'object absent from published inventory')
        lo=max(start,idx*CHUNK);hi=min(end,(idx+1)*CHUNK);n=hi-lo
        url=BASE+f'chunk_{idx}.om';fs=PublicRanges(url);values={}
        with OmFileReader.from_fsspec(fs,url) as r:
            flag=r.is_array;need(flag() if callable(flag) else flag,'root array')
            shape=tuple(r.shape);need(shape in ((NY,NX,CHUNK),(NX*NY,CHUNK)),'unexpected chunk shape '+str(shape));chunks=tuple(r.chunks)
            for y,xs in sorted(iy.items()):
                q=sorted(xs);groups=[[q[0]]]
                for x in q[1:]:
                    if x-groups[-1][-1]<=2:groups[-1].append(x)
                    else:groups.append([x])
                for g in groups:
                    a,b=g[0],g[-1]+1;s=slice(lo-idx*CHUNK,hi-idx*CHUNK)
                    v=np.asarray(r[y,a:b,s] if len(shape)==3 else r[y*NX+a:y*NX+b,s]).reshape(b-a,n)
                    for x in g:values[(y,x)]=v[x-a].copy()
        need(not filled[lo-start:hi-start].any(),'duplicate UTC hour')
        A[:,lo-start:hi-start]=np.stack([values[p['y'],p['x']] for p in pts]);filled[lo-start:hi-start]=True
        objects.append(dict(chunk=idx,url=url,start_hour=lo,end_hour=hi,shape=shape,chunks=chunks,object_metadata=fs.meta,range_requests=len(fs.ranges),range_bytes=fs.bytes,ranges=fs.ranges))
        print('CHUNK',year,idx,n,len(fs.ranges),fs.bytes,flush=True)
    need(filled.all() and not np.isinf(A).any(),'hour census');f=A[np.isfinite(A)];need(len(f)>0 and f.min()>=-100 and f.max()<=70,'Celsius values')
    np.savez_compressed(out/f'hourly_{year}.npz',values=A)
    raw=A.reshape(len(pts),days,24).astype(float);complete=np.isfinite(raw).all(axis=2);d=np.where(complete,np.sum(np.where(np.isfinite(raw),raw,0),axis=2)/24,np.nan)
    np.savez_compressed(out/f'daily_{year}.npz',values=d)
    rows=[];dates=pd.date_range(f'{year}-01-01',f'{year}-06-30')
    for c in dict.fromkeys(p['cell_id'] for p in pts):
        ids=[i for i,p in enumerate(pts) if p['cell_id']==c and p['role']=='area'];need(len(ids)==100,'sample count');z=d[ids];n=np.isfinite(z).sum(axis=0);m=np.divide(np.nansum(z,axis=0),n,out=np.full(days,np.nan),where=n>=50)
        rows.extend(dict(cell_id=c,date=str(t.date()),temperature_c=float(v) if np.isfinite(v) else None,valid_fraction=int(k)/100) for t,v,k in zip(dates,m,n))
    pd.DataFrame(rows).to_csv(out/f'area_{year}.csv',index=False)
    result=dict(year=year,source_kind='PUBLIC_504_HOUR_CHUNKS',start_hour=start,end_hour=end,source_objects=objects,range_requests=sum(x['range_requests'] for x in objects),range_bytes=sum(x['range_bytes'] for x in objects),unique_native_points=len({(p['y'],p['x']) for p in pts}),sample_points=len(pts),hourly_finite=int(np.isfinite(A).sum()),hourly_expected=int(A.size),daily_finite=int(np.isfinite(d).sum()),daily_expected=int(d.size),area_rows=len(rows),area_valid=sum(x['temperature_c'] is not None for x in rows),output_sha256={p.name:sha(p.read_bytes()) for p in out.glob(f'*_{year}.*')})
    (out/f'receipt_{year}.json').write_text(json.dumps(result,indent=2)+'\n')
    print('MACRO07_CHUNK_YEAR='+json.dumps({k:v for k,v in result.items() if k!='source_objects'}),flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument('--year',type=int,choices=[2022,2023,2024],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);pts=points();pd.DataFrame(pts).to_csv(a.out/'sample_points.csv',index=False)
    (a.out/'environment.json').write_text(json.dumps({k:importlib.metadata.version(k) for k in ('omfiles','numpy','pandas','pyproj','requests')},indent=2));acquire(a.year,pts,a.out)
if __name__=='__main__':main()
