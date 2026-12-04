"""Macro09: original annual target reconstruction on frozen Macro08 footprint."""
import argparse, calendar, csv, datetime as dt, hashlib, io, json, time, urllib.request, urllib.parse, urllib.error, zipfile
from pathlib import Path
import numpy as np
import acquire_macro08_targets as m
DESIGN=Path('data/payoff_macro09_fixed_design_20261202.json')
BASELINE=['cdcad62671342ed4f37ba8347ce44b20e7a094a971228146130379315010e680','96d0effe52b713e3e38e32495f36242419a89ac1de6647b1b2b7e99651c1923f','c578f21210513ee865d9a7f0c27d6b12533e0bfae2a96270fabf5e01b070ae72']
BATCHES=[(2001,2008),(2009,2016),(2017,2024)]
BANDS={k:band for k,(prod,y,band) in m.BANDS.items() if k!='lc'}
def need(x,msg):m.need(x,msg)
def sha(x):return hashlib.sha256(x).hexdigest()
def baseline(path,group):
    need(sha(path.read_bytes())==BASELINE[group],'baseline ZIP digest')
    with zipfile.ZipFile(path) as z:
        need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'baseline CRC');files={n:z.read(n) for n in z.namelist()}
    rec=json.loads(files['receipt.json'])
    for e in rec['requests']:
        if e['status']=='RECEIVED':
            n=e['name']+('.csv' if e['accept']=='text/csv' else '.json');need(sha(files[n])==e['sha256'],'baseline member')
    return files,rec
class Source:
    def __init__(self,out):
        self.out=out;self.entries=[];self.total=0;self.refused=False
    def get(self,name,lo,hi,lat,lon,hh,hw,band=None,point=False):
        need(not self.refused and len(self.entries)<100,'source request budget or refusal')
        p=dict(latitude=round(lat,9),longitude=round(lon,9),startDate=f'A{lo}001',endDate=f'A{hi}001',kmAboveBelow=hh,kmLeftRight=hw)
        if band:p['band']=band
        url=m.BASE+'MCD12Q2/subset?'+urllib.parse.urlencode(p);accept='text/csv' if point else 'application/json'
        e=dict(name=name,url=url,accept=accept);self.entries.append(e)
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':accept,'User-Agent':'PAYOFF bounded academic annual pilot'}),timeout=75) as f:
                e['http_status']=f.status;b=f.read(8*1024**2+1)
            need(e['http_status']==200 and len(b)<=8*1024**2 and self.total+len(b)<=160*1024**2,'source response budget')
            self.total+=len(b);e.update(status='RECEIVED',bytes=len(b),sha256=sha(b));(self.out/(name+('.csv' if point else '.json'))).write_bytes(b);return b
        except Exception as ex:
            if isinstance(ex,urllib.error.HTTPError):
                e['http_status']=ex.code
                if ex.code in (401,403,429):self.refused=True
            e.update(status='HOLD',error=str(ex)[:300]);raise
        finally:
            print('SOURCE',name,e.get('http_status'),e.get('status'),flush=True);time.sleep(.5)
def geom(d):return (float(d['xllcorner']),float(d['yllcorner']),float(d['cellsize']),int(d['nrows']),int(d['ncols']))
def array(r,g):
    a=np.asarray(r['data']);need(a.size==g[3]*g[4] and np.isfinite(a).all() and (a%1==0).all(),'native array census');return a.reshape(g[3:]).astype(np.int64)
def yearly_witness(raw,tile,lo,hi):
    out={}
    for r in csv.reader(io.StringIO(raw.decode('utf-8-sig'))):
        if not r or not r[0].startswith('MCD12Q2.'):continue
        p=r[0].split('.');need(len(p)>=6 and p[2]==tile and p[3]=='061' and len(r)==6,'point identity')
        y=int(p[1][1:5]);need(lo<=y<=hi and p[1]==f'A{y}001','point year')
        band='.'.join(p[5:]);w=out.setdefault(y,{});need(band not in w,'duplicate band');w[band]=(p[4],int(r[5]))
    return out
def summary(lc,a,y):
    n=(lc>=1)&(lc<=11);d=a['greenup']-(dt.date(y,1,1)-dt.date(1970,1,1)).days+1;q=a['detailed']&3
    v=n&(a['cycles']==1)&(a['overall']>=0)&(a['overall']<=1)&(a['detailed']>=0)&(a['detailed']<=16383)&(q<=1)&(d>=1)&(d<=181+calendar.isleap(y))
    b=v&(q==0)&(a['overall']==0);nn=int(n.sum());nv=int(v.sum());ok=nn>=20000 and nv>=.5*nn and nv>0
    return dict(natural_samples=nn,valid_samples=nv,best_samples=int(b.sum()),natural_fraction=nn/40000,valid_fraction=nv/nn if nn else 0.,H_doy=float(d[v].mean()) if ok else None,target_eligible=bool(ok))
def run(c,files,prior,source):
    sx,sy,parts=m.geometry(c);frozen=next(p['parts'] for p in json.loads(files['plans.json']) if p['cell_id']==c['cell_id'])
    need(parts==frozen,'partition mismatch')
    lc=np.empty((200,200),np.int64);values={y:{k:np.empty((200,200),np.int64) for k in BANDS} for y in range(2001,2025)}
    failures={};filled={y:np.zeros(200,bool) for y in values};witness_count=0
    for j,p in enumerate(parts):
        name=c['cell_id']+f'_p{j}';old=json.loads(files[name+'_lc.json']);g=geom(old);need(len(old['subset'])==1,'baseline LC');lr=old['subset'][0];need(lr['band']=='LC_Type1' and lr['modis_date']=='A2001001','baseline land-cover identity')
        l=array(lr,g);lo,hi=p['row0'],p['row1'];i,k=m.idx(g,sx[lo:hi],sy[lo:hi]);lc[lo:hi]=l[i,k]
        for y0,y1 in BATCHES:
            try:
                need(not source.refused,'provider refusal')
                out={}
                for key,band in BANDS.items():
                    d=json.loads(source.get(name+f'_{key}_{y0}_{y1}',y0,y1,p['lat'],p['lon'],p['hh'],p['hw'],band))
                    need(geom(d)==g and abs(float(d['latitude'])-round(p['lat'],9))<1e-6 and abs(float(d['longitude'])-round(p['lon'],9))<1e-6,'native geometry changed')
                    rows={}
                    for r in d['subset']:
                        yy=int(r['modis_date'][1:5]);need(y0<=yy<=y1 and r['modis_date']==f'A{yy}001' and r['band']==band and yy not in rows,'native date/band identity');rows[yy]=(r,array(r,g))
                    out[key]=rows
                ws=[]
                for w in p['witnesses']:
                    z=yearly_witness(source.get(name+f"_{w['tile']}_point_{y0}_{y1}",y0,y1,w['lat'],w['lon'],0,0,point=True),w['tile'],y0,y1)
                    xx,yy=m.TO_NATIVE.transform(w['lon'],w['lat']);pi,pj=m.idx(g,np.array(xx),np.array(yy));ws.append((w['tile'],z,pi,pj))
                for y in range(y0,y1+1):
                    try:
                        arr={}
                        for key,band in BANDS.items():
                            r,a=out[key][y];seen=False
                            for tile,z,pi,pj in ws:
                                proc,v=z[y][band];need(a[pi,pj]==v,'point/area value mismatch');witness_count+=1
                                if tile==r['tile']:
                                    need(proc==r['proc_date'],'point production mismatch');seen=True
                            need(seen,'center production witness absent')
                            if y==2017:
                                old=json.loads(files[name+'_'+key+'.json'])['subset'][0];need(r['proc_date']==old['proc_date'] and np.array_equal(a,array(old,g)),'2017 source differs')
                            arr[key]=a
                        for key,a in arr.items():values[y][key][lo:hi]=a[i,k]
                        filled[y][lo:hi]=True
                    except Exception as e:failures.setdefault(y,[]).append(str(e)[:200])
            except Exception as e:
                for y in range(y0,y1+1):failures.setdefault(y,[]).append(str(e)[:200])
                if source.refused:break
        if source.refused:break
    rows=[]
    for y in range(2001,2025):
        if filled[y].all():
            z=summary(lc,values[y],y);need(z['natural_samples']==prior['natural_samples'],'fixed land cover differs');rows.append(dict(cell_id=c['cell_id'],year=y,status='RECONSTRUCTED',**z))
        else:rows.append(dict(cell_id=c['cell_id'],year=y,status='HOLD_SOURCE',reason='; '.join(failures.get(y,['incomplete strips']))[:500],target_eligible=False,H_doy=None))
    ref=rows[16];need(ref['year']==2017 and ref['status']=='RECONSTRUCTED' and ref['valid_samples']==prior['valid_samples'] and ref['H_doy']==prior['H_doy'],'2017 baseline not reproduced')
    return rows,witness_count
def main():
    p=argparse.ArgumentParser();p.add_argument('--target-index',type=int,choices=range(8),required=True);p.add_argument('--baseline',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    D=json.loads(DESIGN.read_text());target=D['new_targets'][a.target_index];c=next(x for x in D['cells'] if x['cell_id']==target);group=D['source_group_by_target'][target];files,rec=baseline(a.baseline,group);prior=next(x for x in rec['targets'] if x['cell_id']==target)
    a.out.mkdir(exist_ok=False);source=Source(a.out)
    try:rows,n=run(c,files,prior,source)
    except Exception as e:rows=[dict(cell_id=target,year=y,status='HOLD_VALIDATION',reason=str(e)[:500],target_eligible=False,H_doy=None) for y in range(2001,2025)];n=0
    result=dict(status='ANNUAL_TARGET_COVERAGE_ONLY',target=target,design_sha256=sha(DESIGN.read_bytes()),baseline_sha256=BASELINE[group],rows=rows,witness_checks=n,requests=source.entries,bytes=source.total)
    (a.out/'receipt.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print('MACRO09_TARGET='+json.dumps({k:v for k,v in result.items() if k!='requests'},allow_nan=False),flush=True)
if __name__=='__main__':main()
