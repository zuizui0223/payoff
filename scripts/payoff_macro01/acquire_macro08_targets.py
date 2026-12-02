"""Macro08: fixed 12-target 2017 MODIS coverage gate. No forecasts."""
import argparse,csv,hashlib,io,json,math,time,urllib.request,urllib.parse,urllib.error,datetime as dt
from pathlib import Path
import numpy as np
from pyproj import CRS,Transformer,Geod
DESIGN=Path('data/payoff_macro08_fixed_quartets_20261202.json')
S=463.312716528; WIDTH=S*2400
SINU=CRS.from_proj4('+proj=sinu +R=6371007.181 +units=m +no_defs')
EASE=Transformer.from_crs(6933,SINU,always_xy=True);LL=Transformer.from_crs(SINU,4326,always_xy=True);TO_NATIVE=Transformer.from_crs(4326,SINU,always_xy=True);GEO=Transformer.from_crs(6933,4326,always_xy=True)
BANDS={'lc':('MCD12Q1',2001,'LC_Type1'),'greenup':('MCD12Q2',2017,'Greenup.Num_Modes_01'),'cycles':('MCD12Q2',2017,'NumCycles'),'overall':('MCD12Q2',2017,'QA_Overall.Num_Modes_01'),'detailed':('MCD12Q2',2017,'QA_Detailed.Num_Modes_01')}
BASE='https://modis.ornl.gov/rst/api/v1/'
def sha(x):return hashlib.sha256(x).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def tile(x,y):
    h=int(math.floor((x+18*WIDTH)/WIDTH));v=int(math.floor((9*WIDTH-y)/WIDTH))
    need(0<=h<36 and 0<=v<18,'MODIS tile bounds');return f'h{h:02d}v{v:02d}'
def idcheck(D):
    cells={x['cell_id']:x for x in D['cells']};need(len(cells)==60,'cell count')
    for c in cells.values():
        lon,lat=GEO.transform((c['ix']+.5)*1e5,(c['iy']+.5)*1e5)
        need(abs(lon-c['lon'])<1e-8 and abs(lat-c['lat'])<1e-8,'coordinate transcription '+c['cell_id'])
    geod=Geod(ellps='WGS84')
    for q in D['quartets']:
        a=cells[q['target_id']]
        for s in q['sources']:
            z=cells[s['cell_id']];dist=geod.inv(a['lon'],a['lat'],z['lon'],z['lat'])[2]/1000
            need(abs(dist-s['distance_km'])<1e-6,'distance transcription')
    return cells
def geometry(c):
    x,y=np.meshgrid(c['ix']*1e5+np.arange(250,100000,500),c['iy']*1e5+np.arange(250,100000,500))
    sx,sy=EASE.transform(x,y)
    parts=[]
    def split(i,j):
        a,b=sx[i:j],sy[i:j];cx=(a.min()+a.max())/2;cy=(b.min()+b.max())/2
        hw=int(np.ceil((np.max(abs(a-cx))/S+4)/2));hh=int(np.ceil((np.max(abs(b-cy))/S+4)/2))
        if max(hw,hh)>100:
            need(j-i>1,'cannot partition');m=(i+j)//2;split(i,m);split(m,j)
        else:
            lon,lat=LL.transform(cx,cy);w={tile(cx,cy):(cx,cy)}
            # The first planned target sample in each additional intersected native tile.
            for X,Y in zip(a.flat,b.flat):
                key=tile(X,Y)
                if key not in w:w[key]=(X,Y)
            parts.append(dict(row0=i,row1=j,lon=lon,lat=lat,hw=hw,hh=hh,witnesses=[dict(tile=k,lon=LL.transform(X,Y)[0],lat=LL.transform(X,Y)[1]) for k,(X,Y) in sorted(w.items())]))
    split(0,200);return sx,sy,parts
class Source:
    def __init__(self,out):
        self.out=out;self.entries=[];self.nbytes=0;self.refused=False
    def get(self,name,prod,y,lat,lon,hh,hw,band=None,point=False):
        need(not self.refused,'provider refusal; no retry');need(len(self.entries)<100 and self.nbytes<160*1024**2,'fixed group budget')
        p=dict(latitude=round(lat,9),longitude=round(lon,9),startDate=f'A{y}001',endDate=f'A{y}001',kmAboveBelow=hh,kmLeftRight=hw)
        if band:p['band']=band
        url=BASE+prod+'/subset?'+urllib.parse.urlencode(p);e=dict(name=name,url=url,accept='text/csv' if point else 'application/json');self.entries.append(e)
        try:
            req=urllib.request.Request(url,headers={'Accept':e['accept'],'User-Agent':'PAYOFF bounded academic satellite pilot'})
            with urllib.request.urlopen(req,timeout=65) as f:
                e['http_status']=f.status;b=f.read(8*1024**2+1)
            need(len(b)<=8*1024**2 and self.nbytes+len(b)<=160*1024**2,'response exceeds budget')
            self.nbytes+=len(b);e.update(status='RECEIVED',bytes=len(b),sha256=sha(b));(self.out/(name+('.csv' if point else '.json'))).write_bytes(b)
            return b
        except Exception as ex:
            if isinstance(ex,urllib.error.HTTPError):
                e['http_status']=ex.code
                if ex.code in (401,403,429):self.refused=True
            e.update(status='HOLD',error=str(ex)[:250]);raise
        finally:
            print('SOURCE',name,e.get('http_status'),e.get('status'),flush=True);time.sleep(.5)
def witness(raw,prod,y,expected_tile):
    rows={}
    for r in csv.reader(io.StringIO(raw.decode('utf-8-sig'))):
        if not r or not r[0].startswith(prod+'.'):continue
        p=r[0].split('.');need(len(p)>=6 and p[1]==f'A{y}001' and p[2]==expected_tile and p[3]=='061' and len(r)==6,'witness date/tile/version')
        band='.'.join(p[5:]);need(band not in rows,'duplicate witness');rows[band]=(p[4],int(r[5]))
    need(bool(rows) and len({v[0] for v in rows.values()})==1,'point production identity');return rows
def idx(g,x,y,dx=0,dy=0):
    x0,y0,s,nr,nc=g;j=np.floor((x-x0-dx)/s).astype(int);i=nr-1-np.floor((y-y0-dy)/s).astype(int)
    need(np.all((i>=0)&(i<nr)&(j>=0)&(j<nc)),'incomplete native rectangle');return i,j
def summarize(a):
    lc=a['lc'];n=(lc>=1)&(lc<=11);d=a['greenup']-(dt.date(2017,1,1)-dt.date(1970,1,1)).days+1;q=a['detailed']&3
    v=n&(a['cycles']==1)&(a['overall']>=0)&(a['overall']<=1)&(a['detailed']>=0)&(a['detailed']<=16383)&(q<=1)&(d>=1)&(d<=181)
    best=v&(q==0)&(a['overall']==0);nn=int(n.sum());nv=int(v.sum());eligible=nn>=20000 and nv>=.5*nn and nv>0
    return dict(samples=40000,natural_samples=nn,valid_samples=nv,best_samples=int(best.sum()),classified_samples=int(((lc>=1)&(lc<=17)).sum()),natural_fraction=nn/40000,valid_fraction=nv/nn if nn else 0.,H_doy=float(d[v].mean()) if eligible else None,target_eligible=bool(eligible))
def target(c,source):
    sx,sy,parts=geometry(c);shifts=[(0,0),(-.1,-.1),(-.1,.1),(.1,-.1),(.1,.1)]
    values=[{k:np.empty((200,200),dtype=np.int64) for k in BANDS} for _ in shifts];filled=np.zeros((200,200),bool);proof=[]
    for j,p in enumerate(parts):
        prefix=c['cell_id']+f'_p{j}';arr={};g=None;meta={}
        for k,(prod,y,band) in BANDS.items():
            d=json.loads(source.get(prefix+'_'+k,prod,y,p['lat'],p['lon'],p['hh'],p['hw'],band))
            need(len(d['subset'])==1,'unexpected subset rows');r=d['subset'][0];need(r['band']==band and r['modis_date']==f'A{y}001','band/date identity')
            gg=(float(d['xllcorner']),float(d['yllcorner']),float(d['cellsize']),int(d['nrows']),int(d['ncols']))
            need(abs(gg[2]-S)<1e-6,'native pixel size')
            if g is None:g=gg
            else:need(g==gg,'band grid mismatch')
            need(abs(float(d['latitude'])-round(p['lat'],9))<1e-6 and abs(float(d['longitude'])-round(p['lon'],9))<1e-6,'requested center mismatch')
            a=np.asarray(r['data']);need(a.size==g[3]*g[4] and np.isfinite(a).all() and (a%1==0).all(),'native array shape')
            arr[k]=a.reshape(g[3:]).astype(np.int64);meta[k]=(r['tile'],r['proc_date'])
        wmeta={};nmatch=0
        for w in p['witnesses']:
            px,py=TO_NATIVE.transform(w['lon'],w['lat']);ii,jj=idx(g,np.array(px),np.array(py))
            for prod,year in [('MCD12Q1',2001),('MCD12Q2',2017)]:
                z=witness(source.get(prefix+'_'+w['tile']+'_'+prod,prod,year,w['lat'],w['lon'],0,0,point=True),prod,year,w['tile'])
                wmeta[(w['tile'],prod)]=next(iter(z.values()))[0]
                for k,(pr,y,band) in BANDS.items():
                    if pr==prod:need(int(arr[k][ii,jj])==z[band][1],'point-area witness mismatch '+w['tile']+' '+k);nmatch+=1
        for k,(prod,_,_) in BANDS.items():
            a,b=meta[k];need(wmeta.get((a,prod))==b,'reported center production not witnessed')
        lo,hi=p['row0'],p['row1'];need(not filled[lo:hi].any(),'sample duplication')
        for z,(dx,dy) in zip(values,shifts):
            ii,jj=idx(g,sx[lo:hi],sy[lo:hi],dx,dy)
            for k in BANDS:z[k][lo:hi]=arr[k][ii,jj]
        filled[lo:hi]=True
        proof.append(dict(part=j,row0=lo,row1=hi,geometry=g,points_witnessed=nmatch,tile_witnesses=p['witnesses']))
    need(filled.all(),'sample coverage')
    zz=[summarize(z) for z in values];h=[z['H_doy'] for z in zz if z['H_doy'] is not None];return dict(status='RECONSTRUCTED',parts=proof,**zz[0],corner_eligibility_stable=all(z['target_eligible']==zz[0]['target_eligible'] for z in zz),corner_H_range=[min(h),max(h)] if h else None)
def main():
    p=argparse.ArgumentParser();p.add_argument('--group',type=int,required=True,choices=[0,1,2]);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False)
    D=json.loads(DESIGN.read_text());cells=idcheck(D);targets=[cells[q['target_id']] for q in D['quartets']];need(len(targets)==12,'target count')
    plans=[dict(cell_id=c['cell_id'],parts=geometry(c)[2]) for c in targets];need(sum(len(x['parts']) for x in plans)==22,'fixed strip count')
    (a.out/'plans.json').write_text(json.dumps(plans,indent=2)+'\n')
    # First target previously admitted in Macro04. No repeated retrieval of it.
    chosen=[c for j,c in enumerate(targets) if j>0 and (j-1)%3==a.group];s=Source(a.out);rows=[]
    for c in chosen:
        try:r=target(c,s)
        except Exception as e:r=dict(status='HOLD',reason=str(e)[:300])
        rows.append(dict(cell_id=c['cell_id'],**r))
        print('MACRO08_TARGET='+json.dumps(rows[-1],allow_nan=False),flush=True)
        if s.refused:break
    for c in chosen:
        if c['cell_id'] not in {r['cell_id'] for r in rows}:rows.append(dict(cell_id=c['cell_id'],status='HOLD_NOT_ATTEMPTED_PROVIDER_REFUSAL'))
    out=dict(status='MODIS_COVERAGE_ONLY',group=a.group,design_sha256=sha(DESIGN.read_bytes()),targets=rows,requests=s.entries,request_bytes=s.nbytes)
    (a.out/'receipt.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print('MACRO08_MODIS_SUMMARY='+json.dumps(dict(group=a.group,requests=len(s.entries),bytes=s.nbytes,targets=[{k:v for k,v in row.items() if k!='parts'} for row in rows])),flush=True)
if __name__=='__main__':main()
