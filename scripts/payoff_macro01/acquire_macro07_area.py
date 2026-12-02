"""Public Open-Meteo AWS Open Data range reader. 2017 fixed area pilot only."""
import argparse, calendar, hashlib, importlib.metadata, json, re
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from pyproj import Transformer
import requests
from omfiles import OmFileReader
NX,NY=3600,1801
BASE='https://openmeteo.s3.amazonaws.com/data/copernicus_era5_land/temperature_2m/'
BLOCK=65536
MAX_REQUESTS=4096
MAX_BYTES=128*1024*1024
DESIGN=Path('data/payoff_macro05_first_quartet_design_20261202.json')

def need(ok,msg):
    if not ok:raise RuntimeError('HOLD: '+msg)
def sha(b):return hashlib.sha256(b).hexdigest()

class PublicRanges:
    """Read-only fsspec-style size/cat_file interface with exact HTTP Range guard."""
    def __init__(self,url):
        self.url=url;self.session=requests.Session();self.cache={};self.ranges=[];self.bytes=0
        self.session.headers.update({'User-Agent':'PAYOFF-academic-public-open-data/1.0','Accept-Encoding':'identity'})
        r=self.session.head(url,timeout=30,allow_redirects=True)
        need(r.status_code==200,'public HEAD HTTP '+str(r.status_code))
        self.n=int(r.headers['Content-Length']);self.etag=r.headers.get('ETag')
        need(self.n>0 and self.etag,'missing size or ETag')
        self.meta={k:r.headers.get(k) for k in ['Content-Length','ETag','Last-Modified','Accept-Ranges','Content-Type','x-amz-version-id']}
        print('OBJECT',url,self.meta,flush=True)
    def size(self,path,**kwargs):
        need(path==self.url,'unexpected object');return self.n
    def cat_file(self,path,start=None,end=None,**kwargs):
        need(path==self.url,'unexpected object')
        s=0 if start is None else int(start);e=self.n if end is None else int(end)
        if s<0:s+=self.n
        if e<0:e+=self.n
        e=min(e,self.n)
        need(0<=s<=e<=self.n and e-s<=MAX_BYTES,'oversize or invalid requested interval')
        if e==s:return b''
        blocks=[]
        for k in range(s//BLOCK,(e-1)//BLOCK+1):
            if k not in self.cache:
                lo=k*BLOCK;hi=min(lo+BLOCK,self.n)
                need(len(self.ranges)<MAX_REQUESTS and self.bytes+hi-lo<=MAX_BYTES,'range budget')
                with self.session.get(self.url,headers={'Range':f'bytes={lo}-{hi-1}','If-Match':self.etag},stream=True,timeout=45) as r:
                    need(r.status_code==206,'range HTTP '+str(r.status_code))
                    need(r.headers.get('Content-Range')==f'bytes {lo}-{hi-1}/{self.n}','content-range')
                    need(r.headers.get('ETag')==self.etag,'object changed')
                    need(int(r.headers.get('Content-Length','-1'))==hi-lo,'content-length')
                    b=r.raw.read(hi-lo+1)
                    need(len(b)==hi-lo,'range body length')
                self.cache[k]=b;self.bytes+=len(b);self.ranges.append(dict(start=lo,end_exclusive=hi,sha256=sha(b)))
            lo=k*BLOCK
            blocks.append(self.cache[k][max(0,s-lo):min(len(self.cache[k]),e-lo)])
        b=b''.join(blocks);need(len(b)==e-s,'range assembly');return b

def points():
    d=json.loads(DESIGN.read_text());t=Transformer.from_crs(6933,4326,always_xy=True)
    out=[]
    for c in d['cells']:
        for iy in range(10):
            for ix in range(10):
                x=c['ix']*100000+5000+ix*10000;y=c['iy']*100000+5000+iy*10000
                lon,lat=t.transform(x,y)
                out.append(dict(cell_id=c['cell_id'],sample=f'{iy:02d}_{ix:02d}',role='area',lat=lat,lon=lon))
        out.append(dict(cell_id=c['cell_id'],sample='center',role='center',lat=c['lat'],lon=c['lon']))
    for p in out:
        x=int(np.floor((p['lon']+180)*10+.5))%NX
        y=int(np.floor((p['lat']+90)*10+.5))
        need(0<=y<NY,'latitude index')
        p.update(x=x,y=y,native_lon=x/10-180,native_lat=y/10-90)
    return out

def read_year(year,pts,out):
    days=181+calendar.isleap(year);nt=24*(365+calendar.isleap(year));n=days*24
    url=BASE+f'year_{year}.om';fs=PublicRanges(url)
    indices=defaultdict(set)
    for p in pts:indices[p['y']].add(p['x'])
    values={}
    with OmFileReader.from_fsspec(fs,url) as reader:
        flag=reader.is_array;need(flag() if callable(flag) else flag,'root not an array')
        shape=tuple(reader.shape);chunks=tuple(reader.chunks)
        need(shape in ((NY,NX,nt),(NX*NY,nt)),'unknown array shape '+str(shape))
        print('ARRAY',shape,chunks,str(reader.dtype),reader.scale_factor,reader.add_offset,flush=True)
        for y,xs in sorted(indices.items()):
            ordered=sorted(xs);groups=[[ordered[0]]]
            for x in ordered[1:]:
                if x-groups[-1][-1]<=2:groups[-1].append(x)
                else:groups.append([x])
            for group in groups:
                lo,hi=group[0],group[-1]+1
                if len(shape)==3:
                    a=np.asarray(reader[y,lo:hi,0:n]).reshape(hi-lo,n)
                else:
                    a=np.asarray(reader[y*NX+lo:y*NX+hi,0:n]).reshape(hi-lo,n)
                for x in group:values[(y,x)]=a[x-lo].copy()
    A=np.stack([values[p['y'],p['x']] for p in pts]).astype(np.float32)
    finite=A[np.isfinite(A)]
    need(not np.isinf(A).any() and len(finite)>0 and finite.min()>=-100 and finite.max()<=70,'Celsius or missing-value semantics')
    np.savez_compressed(out/f'hourly_{year}.npz',values=A)
    daily=A.reshape(len(pts),days,24).astype(float)
    complete=np.isfinite(daily).all(axis=2)
    d=np.where(complete,np.sum(np.where(np.isfinite(daily),daily,0),axis=2)/24,np.nan)
    np.savez_compressed(out/f'daily_{year}.npz',values=d)
    area=[]
    dates=pd.date_range(f'{year}-01-01',f'{year}-06-30')
    for cell in dict.fromkeys(p['cell_id'] for p in pts):
        ii=[i for i,p in enumerate(pts) if p['cell_id']==cell and p['role']=='area']
        need(len(ii)==100,'fixed area samples')
        z=d[ii];nvalid=np.isfinite(z).sum(axis=0);m=np.divide(np.nansum(z,axis=0),nvalid,out=np.full(days,np.nan),where=nvalid>=50)
        area.extend(dict(cell_id=cell,date=str(day.date()),temperature_c=float(v) if np.isfinite(v) else None,valid_fraction=int(k)/100) for day,v,k in zip(dates,m,nvalid))
    pd.DataFrame(area).to_csv(out/f'area_{year}.csv',index=False)
    result=dict(year=year,url=url,object_metadata=fs.meta,shape=shape,chunks=chunks,range_requests=len(fs.ranges),range_bytes=fs.bytes,ranges=fs.ranges,unique_native_points=len(values),sample_points=len(pts),hourly_finite=int(np.isfinite(A).sum()),hourly_expected=int(A.size),daily_finite=int(np.isfinite(d).sum()),daily_expected=int(d.size),area_rows=len(area),area_valid=sum(v['temperature_c'] is not None for v in area),output_sha256={p.name:sha(p.read_bytes()) for p in out.glob(f'*_{year}.*')})
    (out/f'receipt_{year}.json').write_text(json.dumps(result,indent=2)+'\n')
    print('MACRO07_YEAR='+json.dumps({k:v for k,v in result.items() if k!='ranges'}),flush=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    a.out.mkdir(exist_ok=False);pts=points();pd.DataFrame(pts).to_csv(a.out/'sample_points.csv',index=False)
    (a.out/'environment.json').write_text(json.dumps({k:importlib.metadata.version(k) for k in ('omfiles','numpy','pandas','pyproj','requests')},indent=2))
    read_year(2017,pts,a.out)
if __name__=='__main__':main()
