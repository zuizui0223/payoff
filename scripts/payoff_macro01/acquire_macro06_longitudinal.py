"""Macro06 bounded original MODIS and center ERA5-Land acquisition; no score."""
import urllib.request,urllib.parse,urllib.error,json,pathlib,hashlib,time,concurrent.futures
D=json.loads(pathlib.Path('data/payoff_macro05_first_quartet_design_20261202.json').read_text())
ROOT=pathlib.Path('macro06_raw');ROOT.mkdir(exist_ok=False)
ORNL='https://modis.ornl.gov/rst/api/v1/'
WEATHER='https://archive-api.open-meteo.com/v1/archive'
c=D['cells'][0]
def get(name,endpoint,params,accept='application/json',limit=12000000):
    url=endpoint+'?'+urllib.parse.urlencode(params)
    q=dict(name=name,url=url,accept=accept)
    try:
        req=urllib.request.Request(url,headers={'Accept':accept,'User-Agent':'PAYOFF academic noncommercial bounded pilot'})
        with urllib.request.urlopen(req,timeout=65) as f:
            q['http_status']=f.status;b=f.read(limit+1)
        if len(b)>limit:raise ValueError('response limit')
        ext='.csv' if accept=='text/csv' else '.json'
        (ROOT/(name+ext)).write_bytes(b);q.update(status='RECEIVED',bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
        if ext=='.json':
            x=json.loads(b)
            if isinstance(x,dict) and x.get('error'):q['status']='HOLD_PROVIDER_ERROR'
    except Exception as e:
        q.update(status='HOLD',error=type(e).__name__)
        if isinstance(e,urllib.error.HTTPError):q['http_status']=e.code
    print('RESPONSE',name,q.get('http_status'),q['status'],flush=True)
    return q
def modis():
    out=[]
    def subset(name,prod,y0,y1,band=None,point=False):
        p=dict(latitude=c['lat'],longitude=c['lon'],startDate=f'A{y0}001',endDate=f'A{y1}001',kmAboveBelow=0 if point else 65,kmLeftRight=0 if point else 50)
        if band:p['band']=band
        q=get(name,ORNL+prod+'/subset',p,'text/csv' if point else 'application/json');out.append(q);return q
    for name,prod,band,point in [('lc','MCD12Q1','LC_Type1',False),('lc_point','MCD12Q1',None,True)]:
        if subset(name,prod,2001,2001,band,point).get('http_status') in (401,403,429):return out
    for lo,hi in [(2001,2008),(2009,2016),(2017,2024)]:
        for name,band,point in [('greenup','Greenup.Num_Modes_01',False),('cycles','NumCycles',False),('overall','QA_Overall.Num_Modes_01',False),('detailed','QA_Detailed.Num_Modes_01',False),('point',None,True)]:
            q=subset(f'{name}_{lo}_{hi}','MCD12Q2',lo,hi,band,point)
            if q.get('http_status') in (401,403,429):return out
    return out
def weather():
    out=[]
    pts=[(z['lat'],z['lon']) for z in D['cells']]
    for y in range(2001,2025):
        p=dict(latitude=','.join(str(v[0]) for v in pts),longitude=','.join(str(v[1]) for v in pts),elevation=','.join(['nan']*5),models='era5_land',daily='temperature_2m_mean',temperature_unit='celsius',cell_selection='nearest',timezone='GMT',start_date=f'{y}-01-01',end_date=f'{y}-06-30')
        q=get(f'centers_{y}',WEATHER,p);q['requested_points']=pts;out.append(q)
        # conservative accounting of multi-location long time ranges; no retry/refusal bypass
        if q.get('http_status') in (401,403,429) or q['status']=='HOLD_PROVIDER_ERROR':break
        if y<2024:time.sleep(10)
    return out
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
    a=ex.submit(modis);b=ex.submit(weather);m=a.result();w=b.result()
rec=dict(status='LONGITUDINAL_SOURCE_ONLY',design=D,modis=m,weather=w,notes='Native target MODIS and secondary center-only weather; no frozen main admission. Contains modified Copernicus Climate Change Service Information [2001–2024]; provided via Open-Meteo. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus Information or Data it contains.')
(ROOT/'receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
print('MACRO06_COUNTS='+json.dumps({k:{'attempted':len(v),'received':sum(q['status']=='RECEIVED' for q in v),'http_statuses':[q.get('http_status') for q in v]} for k,v in [('modis',m),('weather',w)]}))
