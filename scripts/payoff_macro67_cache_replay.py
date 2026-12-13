#!/usr/bin/env python3
"""Offline audit of Macro67 POWER cache. No network or biological refit."""
import csv, datetime as dt, hashlib, io, json, math, sys, zipfile
from collections import Counter
from decimal import Decimal
from pathlib import Path

ARCH='d61afae4a4dcf62f0947c5ec49684aeb4cebad18fabde9b8eb74035fe4326388'
CACHE='15a23bd5e12959724702dda727844a1a2e10c776d2b3861af567e589d2c1d2c7'
MEM={'stage3_wigeon_power_tgs_cells.csv':'b2eb169fd09f573d597a7dcc7aeccc31cf28d249bf372ffa47ecb1828a9aa2ab','stage3_wigeon_tgs_events.csv':'79b3b528bedcc6c1d95da67a5282f0762e63a5371e85194c5a0ebdf7309ea7f3'}

def need(ok,why):
    if not ok: raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def zcheck(p,h):
    need(sha(Path(p).read_bytes())==h,'archive digest');z=zipfile.ZipFile(p);need(z.testzip() is None,'archive CRC');need(len(z.namelist())==len(set(z.namelist())),'duplicate ZIP members');return z

def load(z,n):
    b=z.read(n);need(sha(b)==MEM[n],'member digest');return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def cell(r):return float(r['cell_lat']),float(r['cell_lon'])
def calc(rows):
    # Same sequential binary-float accumulation and first-minimum rule as historical tgs.py.
    s=0.;cs=[];ds=[];q=Decimal(0)
    for day,temp in rows:
        s+=float(temp)-5.;cs.append(s)
        q+=Decimal(str(temp))-Decimal(5);ds.append(q)
    i=min(range(len(cs)),key=cs.__getitem__)
    d=min(ds);ties=[k for k,v in enumerate(ds) if v==d]
    return rows[i][0].timetuple().tm_yday,rows[ties[0]][0].timetuple().tm_yday,len(ties)

def main(src,cache,out):
    with zcheck(src,ARCH) as z,zcheck(cache,CACHE) as c:
        cr=load(z,'stage3_wigeon_power_tgs_cells.csv');ev=load(z,'stage3_wigeon_tgs_events.csv')
        old={(cell(r),int(r['year'])):int(float(r['tgs_onset_doy'])) for r in cr}
        cells=sorted(set(map(cell,cr)));need(len(cells)==232 and len(old)==len(cr)==696 and all(r['status']=='PASS' for r in cr),'frozen support')
        need(len(ev)==256 and len({(r['individual_id'],r['year'],r['segment']) for r in ev})==256,'event support')
        r=json.loads(c.read('receipt.json'));need(r['status']=='PASS_ALL_ONSETS_IDENTICAL' and r['lane']=='power' and r['support']==696,'receipt')
        names={f'power_{i:03d}.json' for i in range(232)}
        need(set(r['cache_sha256'])==names and set(c.namelist())=={'receipt.json'}|{'private_temperature_cache/'+n for n in names},'cache coverage')
        requests={x['ordinal']:x for x in r['requests']};need(len(requests)==len(r['requests'])==232 and set(requests)==set(range(232)),'request coverage')
        full_dates=[dt.date(2018,1,1)+dt.timedelta(days=i) for i in range((dt.date(2021,1,1)-dt.date(2018,1,1)).days)]
        counts=Counter();headers=Counter();delt=Counter();decimal_delta=Counter();new={};checks=0;total=0;eligible=0;ties=0;fill=0
        for i,cc in enumerate(cells):
            name=f'power_{i:03d}.json';b=c.read('private_temperature_cache/'+name);need(sha(b)==r['cache_sha256'][name],'cached series digest');j=json.loads(b);req=requests[i]
            need(req['status']=='PASS' and j['request_ordinal']==i and j['source_response_sha256']==req['response_sha256'],'response receipt identity')
            h=j['header'];headers[(h['api']['version'],h['time_standard'],tuple(h['sources']))]+=1
            raw=[(dt.date.fromisoformat(d),float(t)) for d,t in j['daily_t2m_c']]
            need([d for d,t in raw]==full_dates and all(math.isfinite(t) for d,t in raw),'complete ordered source dates')
            total+=len(raw);fill+=sum(t<=-900 for d,t in raw)
            yrows={q['year']:q for q in req['years']};need(len(yrows)==len(req['years'])==3 and set(yrows)=={2018,2019,2020},'year receipt')
            for y in (2018,2019,2020):
                series=[(d,t) for d,t in raw if d.year==y and d.month<8 and t>-900];expected=(dt.date(y,8,1)-dt.date(y,1,1)).days
                need(len(series)>=expected-2,'coverage gate');eligible+=len(series);counts[len(series)]+=1
                day,exact,nt=calc(series);ties+=int(nt>1);decimal_delta[exact-day]+=1;before=old[cc,y]
                need(yrows[y]=={'year':y,'valid_days':len(series),'old':before,'new':day,'difference':day-before},'receipt disagreement')
                new[cc,y]=day;delt[day-before]+=1;checks+=1
        need(len(new)==696 and delt=={0:696},'onset mismatch')
        evdiff=Counter();max_phase_error=0.
        for row in ev:
            d=new[cell(row),int(row['year'])];prior=int(float(row['tgs_onset_doy']));evdiff[d-prior]+=1
            error=abs(float(row['arrival_doy'])-d-float(row['arrival_phase_days']));max_phase_error=max(max_phase_error,error)
            need(error<1e-9,'phase linkage')
        need(evdiff=={0:256},'event onset mismatch')
        o={'status':'PASS_OFFLINE_POWER_CACHE_REPLAY','source_sha256':ARCH,'cache_artifact_sha256':CACHE,'cached_series_verified':232,'calendar_daily_values':total,'fill_values_entire_window':fill,'admitted_jan_jul_daily_values':eligible,'coverage_days_per_cell_year':dict(sorted(counts.items())),'onset_checks':checks,'onset_difference_counts':dict(delt),'event_onset_difference_counts':dict(evdiff),'max_event_phase_arithmetic_error_days':max_phase_error,'provider_headers':[{'api_version':k[0],'time_standard':k[1],'sources':list(k[2]),'count':n} for k,n in sorted(headers.items())],'exact_decimal_tied_minimum_cell_years':ties,'exact_decimal_minus_historical_float_onset_counts':dict(sorted(decimal_delta.items())),'limits':'Freshly retrieved temperature-only values, not original September series or raw provider response bytes. Cached response digests link to retrieval receipts, not recoverable original HTTP bytes. Decimal is a diagnostic, not a replacement for the historical estimator. POWER and ERA5 use different source/time standards; no independence or biological validation claim. No new requests.'}
    Path(out).write_text(json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+'\n');print(json.dumps(o,indent=2,sort_keys=True))
if __name__=='__main__':main(*sys.argv[1:])
