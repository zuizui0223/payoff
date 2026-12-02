"""Macro04: source-verified one-cell native MODIS regridding diagnostic.
Not an Earth Engine equivalence test or a main-series admission.
"""
import argparse,csv,datetime,hashlib,io,json,math,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from pyproj import CRS,Transformer

CELL='x+000_y+049'
GRID_SHA='1406cd6925cef1dc5a6419fc450903026508ffeaf4fe937f877d264f0c406686'
POINT_SHA='3997f9f814fed33e48175b0dff3e42d240b571b14c9bb97ae9cdba9c377ff5e8'
PARTIAL_SHA='43385f7b79a67857e0dc335cea8b2a9a6df8a4bfedfb13df16df86965663e164'
BANDS={'lc':('MCD12Q1','A2001001','LC_Type1'),'greenup':('MCD12Q2','A2017001','Greenup.Num_Modes_01'),'cycles':('MCD12Q2','A2017001','NumCycles'),'overall':('MCD12Q2','A2017001','QA_Overall.Num_Modes_01'),'detailed':('MCD12Q2','A2017001','QA_Detailed.Num_Modes_01')}
SINU=CRS.from_proj4('+proj=sinu +R=6371007.181 +units=m +no_defs')

def sha(b):return hashlib.sha256(b).hexdigest()
def check(ok,msg):
    if not ok:raise ValueError('HOLD: '+msg)

def load_zip(path,expected):
    raw=path.read_bytes();check(sha(raw)==expected,'archive digest')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        check(z.testzip() is None,'ZIP CRC');files={n:z.read(n) for n in z.namelist()}
    r=json.loads(files['receipt.json'])
    for q in r['requests']:
        ext='.csv' if q.get('accept')=='text/csv' else '.json'
        check(q['status']==200 and sha(files[q['name']+ext])==q['sha256'],'response integrity '+q['name'])
    return files,r

def load_area(path,digest):
    files,receipt=load_zip(path,digest);a={};geometry=None;witness={}
    for name,product,day in [('phenology','MCD12Q2','A2017001'),('landcover','MCD12Q1','A2001001')]:
        rows=list(csv.reader(io.StringIO(files[name+'_version_point.csv'].decode('utf-8-sig'))));ids=[r[0].split('.') for r in rows if r and r[0].startswith(product+'.')]
        check(bool(ids) and all(len(x)>=6 and x[1]==day and x[3]=='061' for x in ids),'collection version witness '+product)
        check(len({(x[2],x[4]) for x in ids})==1,'point tile/production mismatch')
        witness[product]=dict(tile=ids[0][2],proc=ids[0][4],collection='061')
    for key,(prod,day,band) in BANDS.items():
        d=json.loads(files[key+'.json']);rows=d['subset'];check(len(rows)==1,'band count')
        v=rows[0];w=witness[prod];check(v['band']==band and v['modis_date']==day and v['tile']==w['tile'] and v['proc_date']==w['proc'],'area identity mismatch '+key)
        g=(float(d['xllcorner']),float(d['yllcorner']),float(d['cellsize']),int(d['nrows']),int(d['ncols']))
        if geometry is None:geometry=g
        else:check(g==geometry,'native grid mismatch')
        values=np.asarray(v['data']);check(values.size==g[3]*g[4] and np.isfinite(values).all() and (values%1==0).all(),'native value census')
        a[key]=values.reshape(g[3],g[4]).astype('int64')
    return geometry,a,receipt,witness

def index(g,x,y):
    x0,y0,s,nr,nc=g;cx=(x-x0)/s;cy=(y-y0)/s
    j=np.floor(cx).astype(int);i=nr-1-np.floor(cy).astype(int)
    valid=(i>=0)&(i<nr)&(j>=0)&(j<nc)
    return i,j,valid

def calc(g,a,ix,iy):
    x,y=np.meshgrid(ix*100000+np.arange(250,100000,500),iy*100000+np.arange(250,100000,500))
    t=Transformer.from_crs('EPSG:6933',SINU,always_xy=True);sx,sy=t.transform(x,y)
    i,j,ok=index(g,sx,sy)
    result={'sample_count':int(ok.size),'covered':int(ok.sum()),'coverage':float(ok.mean())}
    if not ok.all():return result,None,None
    s=g[2];u=(sx-g[0])/s;v=(sy-g[1])/s
    # Reported origins are not exactly lattice-aligned across the two requests.
    # Perturb each by 0.10 m as a sensitivity to the observed discrepancy, not a proven bound.
    boundary_dist=np.minimum(abs(u-np.rint(u)),abs(v-np.rint(v)))*s
    result['min_distance_native_boundary_m']=float(boundary_dist.min());result['within_0_10m_native_boundary']=int((boundary_dist<.10).sum())
    b={k:z[i,j] for k,z in a.items()};base=(datetime.date(2017,1,1)-datetime.date(1970,1,1)).days
    def summarize(z):
        lc=z['lc'];natural=(lc>=1)&(lc<=11);classified=(lc>=1)&(lc<=17);doy=z['greenup']-base+1
        quality=z['detailed']&3
        valid=natural&(z['cycles']==1)&(z['overall']>=0)&(z['overall']<=1)&(z['detailed']>=0)&(z['detailed']<=16383)&(quality<=1)&(doy>=1)&(doy<=181)
        best=valid&(z['overall']==0)&(quality==0)
        n=int(natural.sum());k=int(valid.sum());eligible=n>=20000 and k>=n*.5 and k>0
        return dict(classified_samples=int(classified.sum()),natural_samples=n,valid_samples=k,best_samples=int(best.sum()),natural_fraction=n/40000,valid_fraction=k/n if n else 0.,H_doy=float(doy[valid].mean()) if eligible else None,target_eligible=eligible,greenup_day_area=int(doy[valid].sum())*250000,lc_area_m2=int(classified.sum())*250000,natural_area_m2=n*250000,valid_area_m2=k*250000,best_area_m2=int(best.sum())*250000)
    result.update(summarize(b))
    sensitivity=[]
    for dx in (-.10,.10):
        for dy in (-.10,.10):
            ii,jj,kk=index((g[0]+dx,g[1]+dy,*g[2:]),sx,sy);check(kk.all(),'rounded-corner sensitivity loses coverage')
            sensitivity.append(dict(dx_m=dx,dy_m=dy,**summarize({k:z[ii,jj] for k,z in a.items()})))
    result['corner_sensitivity']=sensitivity
    return result,b,(sx,sy)

def main():
    p=argparse.ArgumentParser();p.add_argument('--grid',type=Path,required=True);p.add_argument('--point',type=Path,required=True);p.add_argument('--partial',type=Path,required=True);p.add_argument('--full',type=Path,required=True);p.add_argument('--full-sha',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    check(sha(a.grid.read_bytes())==GRID_SHA,'frozen grid changed');g=pd.read_csv(a.grid);r=g[g.cell_id==CELL].iloc[0];check((int(r.ix),int(r.iy))==(0,49),'cell identity')
    point,pr=load_zip(a.point,POINT_SHA);pg=json.loads(point['phenology.json']);pl=json.loads(point['landcover.json']);pdct={x['band']:x['data'][0] for x in pg['subset']};ldct={x['band']:x['data'][0] for x in pl['subset']}
    g0,a0,r0,w0=load_area(a.partial,PARTIAL_SHA);g1,a1,r1,w1=load_area(a.full,a.full_sha);check(w0==w1,'version witnesses changed')
    # Verify full/partial native overlap, independently of EASE grid scoring.
    x0,y0,s,n0,m0=g0;x1,y1,s1,n1,m1=g1;check(abs(s-s1)<1e-9,'native cell size changed');dx=round((x0-x1)/s);dy=round((y0-y1)/s);origin_residual=[x0-x1-dx*s,y0-y1-dy*s];check(max(map(abs,origin_residual))<.10,'native origin mismatch exceeds measured-diagnostic tolerance')
    top=n1-dy-n0;check(0<=top<=n1-n0 and 0<=dx<=m1-m0,'partial overlap out of range')
    for k in BANDS:check(np.array_equal(a0[k],a1[k][top:top+n0,dx:dx+m0]),'partial/full overlap values '+k)
    # Check both point request and frozen grid center map to the same native pixel.
    t=Transformer.from_crs(4326,SINU,always_xy=True)
    for lon,lat in [(float(pg['longitude']),float(pg['latitude'])),(float(r.lon),float(r.lat))]:
        sx,sy=t.transform(lon,lat);ii,jj,ok=index(g1,np.array(sx),np.array(sy));check(bool(ok),'center outside full area')
        for key,(prod,_,band) in BANDS.items():check(int(a1[key][ii,jj])==(ldct if prod=='MCD12Q1' else pdct)[band],'center value mismatch '+key)
    partial,_,_=calc(g0,a0,int(r.ix),int(r.iy));full,_,_=calc(g1,a1,int(r.ix),int(r.iy));check(partial['covered']==37535,'unexpected first coverage');check(full['covered']==40000,'expanded rectangle still incomplete')
    out=dict(status='ONE_CELL_YEAR_NATIVE_MODIS_DIAGNOSTIC',source='ORNL DAAC TESViS',source_doi=['10.5067/MODIS/MCD12Q2.061','10.5067/MODIS/MCD12Q1.061'],source_version_witness=w1,cell_id=CELL,year=2017,grid_sha256=GRID_SHA,archive_sha256=dict(point=POINT_SHA,partial=PARTIAL_SHA,full=a.full_sha),native_shapes=dict(partial=list(g0),full=list(g1)),origin_residual_m=origin_residual,overlap_values_compared=5*n0*m0,center_values_verified=True,partial=partial,full=full,environment_rows_admitted_to_frozen_main=0,climate_rows_acquired=0,notes='Nearest-neighbor sampling of native MODIS data at fixed EPSG6933 sample centers. Point CSV collection and production identifiers, exact overlap arrays, and full sample support verified for this cell; native origin discrepancy retained and tested, not assumed to be just rounding; Earth Engine cross-implementation equivalence and full spatial/temporal coverage not established. No forecast score.')
    a.out.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))

if __name__=='__main__':main()
