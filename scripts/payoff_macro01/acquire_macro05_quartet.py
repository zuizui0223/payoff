"""Bounded original-data acquisition for one frozen 250 km quartet, 2017.
ORNL MODIS native subsets and Open-Meteo ERA5-Land transport diagnostic.
Do not merge with frozen Earth Engine series; no forecasts.
"""
import concurrent.futures, datetime as dt, hashlib, json, pathlib, threading
import urllib.request, urllib.parse, urllib.error, time
ROOT=pathlib.Path('macro05_raw');ROOT.mkdir(exist_ok=False)
D=json.loads(pathlib.Path('data/payoff_macro05_first_quartet_design_20261202.json').read_text())
ORNL='https://modis.ornl.gov/rst/api/v1/'
WEATHER='https://archive-api.open-meteo.com/v1/archive'
LAT=[42.0445735,42.1495794,42.2547571,42.3601079,42.4656331,42.5713338,42.6772113,42.7832669,42.8895019,42.9959175]
LON=[0.0518208,0.1554625,0.2591042,0.3627459,0.4663876,0.5700292,0.6736709,0.7773126,0.8809543,0.9845959]
bands=[('lc','MCD12Q1',2001,'LC_Type1'),('greenup','MCD12Q2',2017,'Greenup.Num_Modes_01'),('cycles','MCD12Q2',2017,'NumCycles'),('overall','MCD12Q2',2017,'QA_Overall.Num_Modes_01'),('detailed','MCD12Q2',2017,'QA_Detailed.Num_Modes_01')]
def get(name,url,params,accept='application/json',limit=12000000):
    full=url+'?'+urllib.parse.urlencode(params)
    entry=dict(name=name,url=full,accept=accept)
    try:
        req=urllib.request.Request(full,headers={'Accept':accept,'User-Agent':'PAYOFF academic pilot (non-commercial)'})
        with urllib.request.urlopen(req,timeout=60) as f:
            entry['http_status']=f.status;entry['final_url']=f.geturl()
            body=f.read(limit+1)
        if len(body)>limit:raise ValueError('response exceeds bound')
        ext='.csv' if accept=='text/csv' else '.json'
        (ROOT/(name+ext)).write_bytes(body)
        entry.update(status='RECEIVED',bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
    except Exception as e:
        entry.update(status='HOLD',error=type(e).__name__)
        if isinstance(e,urllib.error.HTTPError):entry['http_status']=e.code
    return entry
def probe_modis():
    records=[]
    for c in D['cells'][1:]:
        prefix=c['cell_id']
        jobs=[]
        for key,prod,y,band in bands:
            jobs.append((prefix+'_'+key,prod,y,c['lat'],c['lon'],c['hh'],c['hw'],band,'application/json'))
        for w in c['witness']:
            for prod,y in [('MCD12Q1',2001),('MCD12Q2',2017)]:
                jobs.append((prefix+'_'+w['tile']+'_'+prod,prod,y,w['lat'],w['lon'],0,0,None,'text/csv'))
        # Serial, bounded requests. On auth/rate-limit errors stop this provider entirely.
        for name,prod,y,lat,lon,hh,hw,band,accept in jobs:
            params=dict(latitude=lat,longitude=lon,startDate=f'A{y}001',endDate=f'A{y}001',kmAboveBelow=hh,kmLeftRight=hw)
            if band:params['band']=band
            q=get(name,ORNL+prod+'/subset',params,accept);records.append(q)
            if q.get('http_status') in (401,403,429):return records
    return records
def probe_weather():
    records=[];points=[(lat,lon) for lat in LAT for lon in LON]
    batches=[('target_'+str(i),points[i:i+25]) for i in range(0,100,25)]
    batches.append(('centers',[(c['lat'],c['lon']) for c in D['cells']]))
    for name,xy in batches:
        params=dict(latitude=','.join(map(str,[p[0] for p in xy])),longitude=','.join(map(str,[p[1] for p in xy])),elevation=','.join(['nan']*len(xy)),models='era5_land',daily='temperature_2m_mean',temperature_unit='celsius',cell_selection='nearest',timezone='GMT',start_date='2017-01-01',end_date='2017-06-30')
        q=get('weather_'+name,WEATHER,params);q['requested_points']=xy;records.append(q)
        if q.get('http_status') in (401,403,429):break
    return records
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
    a=ex.submit(probe_modis);b=ex.submit(probe_weather)
    modis=a.result();weather=b.result()
report=dict(status='SOURCE_TRANSPORT_ONLY',design=D,modis=modis,weather=weather,environment_rows_admitted_to_frozen_main=0,climate_attribution='Contains modified Copernicus Climate Change Service Information [2017]; provided via Open-Meteo. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus Information or Data it contains.')
(ROOT/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print('MACRO05_TRANSPORT='+json.dumps({'modis':[{k:v for k,v in q.items() if k in ('name','status','http_status','bytes','sha256','error')} for q in modis],'weather':[{k:v for k,v in q.items() if k in ('name','status','http_status','bytes','sha256','error')} for q in weather]},sort_keys=True))
