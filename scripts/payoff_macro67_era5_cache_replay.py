#!/usr/bin/env python3
"""Offline ERA5 temperature-to-onset replay; no network, no new field fit."""
import csv,datetime as dt,hashlib,io,json,math,sys,zipfile
from collections import Counter
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlparse,parse_qs
PINS=('d61afae4a4dcf62f0947c5ec49684aeb4cebad18fabde9b8eb74035fe4326388','f65dac21dd23cdc38c84b2165daec06c5290688e90992eb824496cca82cf409f','0a256165a19c862a99921fbda1a61710eb164078947ff54e498d8bcaaaf5ca32')
MEM={'stage3_wigeon_tgs_events.csv':'79b3b528bedcc6c1d95da67a5282f0762e63a5371e85194c5a0ebdf7309ea7f3','outputs/wigeon_power_era5_event_calibration.csv':'5b020ca71db59597734314d0a231ce1b9d672fad142d71cd61b2bf9669c0e215','outputs/wigeon_era5_request_receipt.json':'71c51e16b08d6a86d55967343a68efcc0d3d9a195c6ff7ca11df52a3bf9f3c7f'}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def zcheck(p,h):
    need(sha(Path(p).read_bytes())==h,'ZIP digest');z=zipfile.ZipFile(p);need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'ZIP CRC/member uniqueness');return z
def mem(z,n):
    b=z.read(n);need(sha(b)==MEM[n],'member hash');return b
def rows(z,n):return list(csv.DictReader(io.StringIO(mem(z,n).decode('utf-8-sig'))))
def key(r):return r['individual_id'],int(r['year']),int(r['segment'])
def dates(y):return [dt.date(y,1,1)+dt.timedelta(days=i) for i in range((dt.date(y,8,1)-dt.date(y,1,1)).days)]
def main(src,cal,cache,out):
    with zcheck(src,PINS[0]) as z,zcheck(cal,PINS[1]) as c,zcheck(cache,PINS[2]) as v:
        ev=rows(z,'stage3_wigeon_tgs_events.csv');ec=rows(c,'outputs/wigeon_power_era5_event_calibration.csv');old={key(r):r for r in ec}
        need(len(ev)==len(ec)==len(old)==256 and set(map(key,ev))==old.keys(),'event support');need(all(r['status']=='PASS' for r in ec),'historical status')
        q=json.loads(mem(c,'outputs/wigeon_era5_request_receipt.json'));r=json.loads(v.read('receipt.json'))
        need(r['status']=='PASS_ALL_ONSETS_IDENTICAL' and r['lane']=='era5' and r['support']==256 and r['grid_or_coverage_changes']==0,'receipt status')
        batches=[]
        for y in (2018,2019,2020):
            a=[w for w in ev if int(w['year'])==y];batches.extend((y,i//20+1,a[i:i+20]) for i in range(0,len(a),20))
        names={f'era5_{i:02d}.json' for i in range(14)};need(len(batches)==len(q['requests'])==q['request_count']==len(r['requests'])==14,'request support')
        need(set(r['cache_sha256'])==names and set(v.namelist())=={'receipt.json'}|{'private_temperature_cache/'+n for n in names},'cache members')
        n=0;hourly=0;daily=0;nulls=0;coverage=Counter();diff=Counter();decimal_diff=Counter();ties=0;max_phase_error=0.;grids=0
        for i,((y,b,rs),qr,rr) in enumerate(zip(batches,q['requests'],r['requests'])):
            need(qr['year']==y and qr['batch_index']==b and qr['locations']==len(rs) and qr['status_code']==200,'historical batch identity')
            u=urlparse(qr['url']);need((u.scheme,u.netloc,u.path)==('https','archive-api.open-meteo.com','/v1/archive'),'historical endpoint')
            params={'latitude':','.join(f"{float(x['lat']):.8f}" for x in rs),'longitude':','.join(f"{float(x['lon']):.8f}" for x in rs),'start_date':f'{y}-01-01','end_date':f'{y}-07-31','hourly':'temperature_2m','models':'era5','timezone':','.join(['GMT']*len(rs)),'cell_selection':'nearest','elevation':','.join(['nan']*len(rs)),'temperature_unit':'celsius'}
            need(parse_qs(u.query)=={k:[w] for k,w in params.items()},'historical query identity')
            name=f'era5_{i:02d}.json';raw=v.read('private_temperature_cache/'+name);need(sha(raw)==r['cache_sha256'][name],'cache hash');j=json.loads(raw)
            ds=dates(y);ts=[f'{d.isoformat()}T{h:02d}:00' for d in ds for h in range(24)]
            need(j['batch_ordinal']==i and j['year']==y and j['hourly_time']==ts,'cache timestamp grid')
            need(rr['ordinal']==i and rr['year']==y and rr['batch']==b and rr['status']=='PASS' and rr['response_sha256']==j['source_response_sha256'],'response receipt')
            need(len(j['locations'])==len(rr['events'])==len(rs),'batch count')
            for k,(row,loc,score) in enumerate(zip(rs,j['locations'],rr['events'])):
                need(loc['batch_location_ordinal']==score['batch_location_ordinal']==k,'location ordinal');temps=loc['temperature_2m_c'];need(len(temps)==len(ts),'hourly count')
                need(all(x is None or (isinstance(x,(int,float)) and math.isfinite(x)) for x in temps),'nonfinite temperature');hourly+=len(temps);nulls+=sum(x is None for x in temps)
                f=0.;dec=Decimal(0);flo=[];exact=[];valid=[]
                for p,d in enumerate(ds):
                    t=temps[p*24:(p+1)*24]
                    if any(x is None for x in t):continue
                    f+=sum(t)/24.-5.;flo.append(f)
                    # Scale cumulative mean by 24 to keep exact decimal arithmetic.
                    dec+=sum(Decimal(str(x)) for x in t)-Decimal(120);exact.append(dec);valid.append(d)
                need(len(valid)>=210,'daily coverage');daily+=len(valid);coverage[len(valid)]+=1
                onset=valid[min(range(len(flo)),key=flo.__getitem__)].timetuple().tm_yday
                dm=min(exact);ix=[a for a,x in enumerate(exact) if x==dm];ties+=int(len(ix)>1);decimal_diff[valid[ix[0]].timetuple().tm_yday-onset]+=1
                prior=old[key(row)];o=int(float(prior['era5_tgs_onset_doy']));need(len(valid)==int(prior['valid_daily_values']),'historical daily count')
                need(score['grid_equal'] and score['coverage_equal'] and score['old']==o and score['new']==onset and score['difference']==onset-o and score['valid_days']==len(valid),'score receipt');grids+=1
                diff[onset-o]+=1;n+=1
                e=abs(float(prior['arrival_doy'])-onset-float(prior['era5_phase_days']));max_phase_error=max(max_phase_error,e);need(e<1e-9,'phase linkage')
        need(n==256 and diff=={0:256},'onset difference')
        result={'status':'PASS_OFFLINE_ERA5_CACHE_REPLAY','source_archive_sha256':list(PINS[:2]),'cache_artifact_sha256':PINS[2],'verified_batches':14,'event_count':n,'hourly_values':hourly,'null_hourly_values':nulls,'admitted_daily_values':daily,'coverage_days_per_event':dict(sorted(coverage.items())),'event_onset_difference_counts':dict(diff),'grid_and_coverage_equal_retrieval_receipt_events':grids,'max_event_phase_arithmetic_error_days':max_phase_error,'exact_decimal_tied_minimum_events':ties,'exact_decimal_minus_historical_float_onset_counts':dict(sorted(decimal_diff.items())),'limits':'Fresh cached ERA5 hourly values; GMT daily aggregation. Grid identity checked at retrieval and linked receipt, not independently reconstructed from temperature-only cache. Original September raw series and HTTP payloads absent. No new retrieval, source-equivalence or biological inference.'}
    Path(out).write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n');print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':main(*sys.argv[1:])
