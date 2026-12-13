#!/usr/bin/env python3
"""Replay archived wigeon climate requests; compare onsets, retain temperature cache privately."""
import argparse,csv,datetime as dt,hashlib,io,json,math,sys,threading,time,zipfile
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode,urlparse,parse_qs
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from statistics import mean,median
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
PINS=('d61afae4a4dcf62f0947c5ec49684aeb4cebad18fabde9b8eb74035fe4326388','f65dac21dd23cdc38c84b2165daec06c5290688e90992eb824496cca82cf409f')
POWER='https://power.larc.nasa.gov/api/temporal/daily/point'
ERA='https://archive-api.open-meteo.com/v1/archive'
MEM={'stage3_wigeon_power_tgs_cells.csv':'b2eb169fd09f573d597a7dcc7aeccc31cf28d249bf372ffa47ecb1828a9aa2ab',
 'stage3_wigeon_tgs_events.csv':'79b3b528bedcc6c1d95da67a5282f0762e63a5371e85194c5a0ebdf7309ea7f3',
 'outputs/wigeon_power_era5_event_calibration.csv':'5b020ca71db59597734314d0a231ce1b9d672fad142d71cd61b2bf9669c0e215',
 'outputs/wigeon_era5_request_receipt.json':'71c51e16b08d6a86d55967343a68efcc0d3d9a195c6ff7ca11df52a3bf9f3c7f'}
def need(v,msg):
    if not v:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(p):
    b=p.read_bytes();return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
def member(z,n):
    b=z.read(n);need(sha(b)==MEM[n],'member digest');return b
def rows(z,n):return list(csv.DictReader(io.StringIO(member(z,n).decode('utf-8-sig'))))
def key(r):return r['individual_id'],int(r['year']),int(r['segment'])
def cell(r):return float(r['cell_lat']),float(r['cell_lon'])
def write(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n')
def get(u,base):
    p=urlparse(u);b=urlparse(base);need((p.scheme,p.netloc,p.path)==(b.scheme,b.netloc,b.path),'endpoint')
    with urlopen(Request(u,headers={'User-Agent':'PAYOFF-scientific-reproduction/1.0','Accept':'application/json'}),timeout=120) as f:
        p=urlparse(f.url);need((p.scheme,p.netloc,p.path)==(b.scheme,b.netloc,b.path),'redirect endpoint')
        raw=f.read(32*1024*1024+1);need(len(raw)<=32*1024*1024,'response cap');need(f.status==200,'HTTP status')
    return json.loads(raw),sha(raw)
def tgs_check(d):
    cum=0.;m=None;day=None
    for t,v in d:
        cum+=v-5.
        if m is None or cum<m:m=cum;day=t
    return day.timetuple().tm_yday
def yrdates(y):
    return [dt.date(y,1,1)+dt.timedelta(days=i) for i in range((dt.date(y,8,1)-dt.date(y,1,1)).days)]
def expected_hourly(y):return [f'{d.isoformat()}T{h:02d}:00' for d in yrdates(y) for h in range(24)]
def diffstats(v):
    return {'n':len(v),'equal':sum(x==0 for x in v),'different':sum(x!=0 for x in v),'mean_signed_days':mean(v) if v else None,'median_signed_days':median(v) if v else None,'max_absolute_days':max(map(abs,v),default=None),'signed_day_counts':dict(sorted(Counter(v).items()))}
def status(err):
    return {'status':'HOLD','http':err.code} if isinstance(err,HTTPError) else {'status':'HOLD','error_type':type(err).__name__}
def main():
    p=argparse.ArgumentParser();p.add_argument('--lane',choices=['power','era5'],required=True);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--historical',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);cache=out/'private_temperature_cache';cache.mkdir();rec={'status':'HOLD_INCOMPLETE','lane':a.lane,'retrieval_started_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_archives':list(PINS),'requests':[],'support':0,'source_series_byte_identity':'UNIDENTIFIABLE_HISTORICAL_SERIES_NOT_RETAINED','limits':'Fresh historical climate retrieval, not original source bytes or new biological fit. Exact original support; private temperature-only cache. No animal IDs/coordinates in exported tables.'}
    try:
        filenames=('payoff_wigeon_original_reconstruction.zip','payoff_wigeon_calibration_archive.zip')
        paths=[a.inputs/n for n in filenames]
        for f,h in zip(paths,PINS):need(fsha(f)==h,'source archive digest')
        with zipfile.ZipFile(paths[0]) as z,zipfile.ZipFile(paths[1]) as c:
            need(z.testzip() is None and c.testzip() is None,'archive CRC')
            cr=rows(z,'stage3_wigeon_power_tgs_cells.csv');ev=rows(z,'stage3_wigeon_tgs_events.csv');ec=rows(c,'outputs/wigeon_power_era5_event_calibration.csv');rr=json.loads(member(c,'outputs/wigeon_era5_request_receipt.json'))
        cells=sorted(set(map(cell,cr)));old={(cell(r),int(r['year'])):int(float(r['tgs_onset_doy'])) for r in cr};need(len(cells)==232 and len(cr)==len(old)==696 and all(r['status']=='PASS' for r in cr),'POWER support')
        need(all((cc,y) in old for cc in cells for y in (2018,2019,2020)),'POWER year support')
        eold={key(r):r for r in ec};need(len(ev)==len(ec)==len(eold)==256 and set(map(key,ev))==eold.keys() and all(r['status']=='PASS' for r in ec),'event support')
        differences=[];eventdiff=[];onset_new={};meta_changes=0;stop=threading.Event()
        if a.lane=='power':
            historical=a.historical.resolve()
            need(blob(historical/'analysis/movement_phenology/tgs.py')=='cf67c3349c78c05634d6aa2a30fa4bfc4c43e7bf','TGS code')
            sys.path.insert(0,str(historical))
            from analysis.movement_phenology.tgs import thermal_growing_season_onset
            def task(item):
                i,cc=item
                if stop.is_set():return {'ordinal':i,'status':'NOT_REQUESTED_AFTER_HOLD'}
                try:
                    lat,lon=cc
                    params={'parameters':'T2M','community':'AG','longitude':f'{lon:.4f}','latitude':f'{lat:.4f}','start':'20180101','end':'20201231','format':'JSON'}
                    j,h=get(POWER+'?'+urlencode(params),POWER);v=j['properties']['parameter']['T2M'];need(isinstance(v,dict),'temperature format')
                    allrows=[]
                    for date,value in sorted(v.items()):
                        d=dt.datetime.strptime(date,'%Y%m%d').date();t=float(value);need(2018<=d.year<=2020 and math.isfinite(t),'date/value')
                        allrows.append((d,t))
                    need(len({d for d,t in allrows})==len(allrows),'duplicate day')
                    write(cache/f'power_{i:03d}.json',{'request_ordinal':i,'source_response_sha256':h,'header':{k:v for k,v in j.get('header',{}).items() if k not in ('coordinates','latitude','longitude')},'daily_t2m_c':[[d.isoformat(),t] for d,t in allrows]})
                    scores=[]
                    for y in (2018,2019,2020):
                        d=[(d,t) for d,t in allrows if d.year==y and d.month<8 and t>-900]
                        need(len(d)>=len(yrdates(y))-2,'insufficient Jan-Jul coverage')
                        n=thermal_growing_season_onset([t for d,t in d],[d.timetuple().tm_yday for d,t in d],threshold_c=5.).onset_day
                        need(n==tgs_check(d),'independent TGS index')
                        scores.append({'year':y,'valid_days':len(d),'old':old[cc,y],'new':n,'difference':n-old[cc,y]})
                    return {'ordinal':i,'status':'PASS','response_sha256':h,'years':scores}
                except Exception as e:
                    stop.set();return {'ordinal':i,**status(e)}
            with ThreadPoolExecutor(max_workers=3) as ex:
                for item in ex.map(task,enumerate(cells)):
                    rec['requests'].append(item)
            for item in rec['requests']:
                if item['status']!='PASS':continue
                for y in item['years']:
                    differences.append(y['difference']);onset_new[cells[item['ordinal']],y['year']]=y['new']
            for r in ev:
                k=(cell(r),int(r['year']))
                if k in onset_new:eventdiff.append(onset_new[k]-int(float(r['tgs_onset_doy'])))
            need(len(eventdiff)==256 or len(differences)<696,'event mapping')
            rec['support']=len(differences);rec['expected_support']=696;rec['expected_requests']=232
        else:
            for path,h in [('scripts/calibrate_wigeon_phase_error_era5.py','5607d721927ec4b15f27dd05024e62e446a0be25'),('src/wigeon_phase_error_calibration.py','5d0dc57226e42291cbdb9bfd8e74847b75cf93fe'),('src/phase_retention_recovery.py','928b56cbeb82ea15a79e8a46a4db04f4afbbd656')]:need(blob(ROOT/path)==h,'ERA5 code')
            from scripts.calibrate_wigeon_phase_error_era5 import finite_daily_pairs,tgs_onset_from_daily_mean
            batches=[]
            for y in (2018,2019,2020):
                q=[r for r in ev if int(r['year'])==y]
                batches.extend((y,i//20+1,q[i:i+20]) for i in range(0,len(q),20))
            need(len(batches)==len(rr['requests'])==rr['request_count']==14,'ERA5 batch count')
            for i,((y,batch,rs),req) in enumerate(zip(batches,rr['requests'])):
                need(req['year']==y and req['batch_index']==batch and req['locations']==len(rs) and req['status_code']==200,'historical request identity')
                u=urlparse(req['url']);need(u.scheme=='https' and u.netloc=='archive-api.open-meteo.com' and u.path=='/v1/archive','historical URL')
                params={'latitude':','.join(f"{float(r['lat']):.8f}" for r in rs),'longitude':','.join(f"{float(r['lon']):.8f}" for r in rs),'start_date':f'{y}-01-01','end_date':f'{y}-07-31','hourly':'temperature_2m','models':'era5','timezone':','.join(['GMT']*len(rs)),'cell_selection':'nearest','elevation':','.join(['nan']*len(rs)),'temperature_unit':'celsius'}
                need(parse_qs(u.query)=={k:[v] for k,v in params.items()},'historical query parameter mismatch')
            last_start=None
            for i,((y,batch,rs),req) in enumerate(zip(batches,rr['requests'])):
                try:
                    if last_start is not None:time.sleep(max(0.,65.-(time.monotonic()-last_start)))
                    last_start=time.monotonic();j,h=get(req['url'],ERA)
                    if isinstance(j,dict):j=[j]
                    need(isinstance(j,list) and len(j)==len(rs),'location count')
                    values=[];scores=[]
                    for ordinal,(r,payload) in enumerate(zip(rs,j)):
                        hourly=payload['hourly'];ts=hourly['time'];temp=hourly['temperature_2m']
                        need(ts==expected_hourly(y) and len(temp)==len(ts),'hourly timestamp/length mismatch')
                        need(payload['hourly_units']['temperature_2m']=='°C' and payload['utc_offset_seconds']==0,'hourly units/timezone')
                        vals=finite_daily_pairs(payload);need(len(vals)>=210,'insufficient daily values')
                        new=tgs_onset_from_daily_mean([d for d,t in vals],[t for d,t in vals],threshold_c=5.)
                        need(new==tgs_check([(dt.date.fromisoformat(d),t) for d,t in vals]),'independent TGS index')
                        prior=eold[key(r)];old_onset=int(float(prior['era5_tgs_onset_doy']))
                        grid_equal=all(math.isclose(float(payload[k]),float(prior['provider_grid_'+c]),rel_tol=0.,abs_tol=1e-8) for k,c in [('latitude','lat'),('longitude','lon'),('elevation','elevation')])
                        coverage_equal=len(vals)==int(prior['valid_daily_values'])
                        scores.append({'batch_location_ordinal':ordinal,'old':old_onset,'new':new,'difference':new-old_onset,'valid_days':len(vals),'grid_equal':grid_equal,'coverage_equal':coverage_equal})
                        values.append({'batch_location_ordinal':ordinal,'temperature_2m_c':temp})
                    write(cache/f'era5_{i:02d}.json',{'batch_ordinal':i,'year':y,'source_response_sha256':h,'hourly_time':expected_hourly(y),'locations':values})
                    rec['requests'].append({'ordinal':i,'status':'PASS','year':y,'batch':batch,'response_sha256':h,'events':scores})
                    differences.extend(x['difference'] for x in scores);meta_changes+=sum(not(x['grid_equal'] and x['coverage_equal']) for x in scores)
                except Exception as e:
                    rec['requests'].append({'ordinal':i,'year':y,'batch':batch,**status(e)});break
            eventdiff=differences.copy();rec['support']=len(differences);rec['expected_support']=256;rec['expected_requests']=14;rec['grid_or_coverage_changes']=meta_changes
        rec['onset_differences']=diffstats(differences);rec['event_onset_differences']=diffstats(eventdiff)
        rec['status']='HOLD_INCOMPLETE' if rec['support']!=rec['expected_support'] else ('PASS_ALL_ONSETS_IDENTICAL' if all(x==0 for x in differences) and meta_changes==0 else 'COMPLETE_DIFFERENCE')
    except Exception as e:
        rec['failure']=status(e)
    finally:
        rec['retrieval_finished_utc']=dt.datetime.now(dt.timezone.utc).isoformat()
        rec['cache_sha256']={p.name:fsha(p) for p in sorted(cache.glob('*.json'))}
        write(out/'receipt.json',rec)
        print(json.dumps({k:v for k,v in rec.items() if k not in ('requests','cache_sha256')},indent=2),flush=True)
    if rec['status']=='HOLD_INCOMPLETE':sys.exit(1)
if __name__=='__main__':main()
