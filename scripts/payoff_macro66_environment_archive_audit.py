#!/usr/bin/env python3
"""Audit retained environmental inputs: no weather series reconstruction or new fit."""
import csv, io, json, sys, zipfile, hashlib, math
from pathlib import Path
from collections import Counter
PINS=('d61afae4a4dcf62f0947c5ec49684aeb4cebad18fabde9b8eb74035fe4326388','f65dac21dd23cdc38c84b2165daec06c5290688e90992eb824496cca82cf409f')
def need(b,msg):
    if not b: raise ValueError(msg)
def rows(z,n):return list(csv.DictReader(io.StringIO(z.read(n).decode('utf-8-sig'))))
def keyed(rr,f):
    d={f(r):r for r in rr};need(len(d)==len(rr),'duplicate key');return d
def k(r):return r['individual_id'],int(r['year']),int(r['segment'])
def cell(r):return float(r['cell_lat']),float(r['cell_lon']),int(r['year'])
def main(src,cal,out):
    for p,h in zip((src,cal),PINS):need(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,'archive digest')
    with zipfile.ZipFile(src) as z,zipfile.ZipFile(cal) as c:
        need(z.testzip() is None and c.testzip() is None,'archive CRC')
        cc=keyed(rows(z,'stage3_wigeon_power_tgs_cells.csv'),cell)
        ev=keyed(rows(z,'stage3_wigeon_tgs_events.csv'),k)
        ec=keyed(rows(c,'outputs/wigeon_power_era5_event_calibration.csv'),k)
        tr=rows(c,'outputs/wigeon_power_era5_transition_calibration.csv'); req=json.loads(c.read('outputs/wigeon_era5_request_receipt.json'))
        need(len(cc)==696 and len(ev)==len(ec)==256 and ev.keys()==ec.keys() and len(tr)==224,'support')
        need(all(r['status']=='PASS' for r in cc.values()) and all(r['status']=='PASS' for r in ec.values()),'onset support')
        maxerr=0.;checks=0
        def eq(a,b):
            nonlocal maxerr,checks
            a,b=float(a),float(b);err=abs(a-b);need(math.isfinite(err) and err<1e-9,'phase mismatch');maxerr=max(maxerr,err);checks+=1
        for key,r in ev.items():
            v=ec[key];h=cc[cell(r)];eq(h['tgs_onset_doy'],r['tgs_onset_doy']);eq(r['tgs_onset_doy'],v['power_tgs_onset_doy']);eq(r['arrival_doy'],v['arrival_doy']);eq(float(r['arrival_doy'])-float(h['tgs_onset_doy']),v['power_phase_days']);eq(float(v['arrival_doy'])-float(v['era5_tgs_onset_doy']),v['era5_phase_days']);eq(float(v['era5_phase_days'])-float(v['power_phase_days']),v['era5_minus_power_phase_days'])
        tk=keyed(tr,lambda r:(r['individual_id'],int(r['year']),int(r['origin_segment']),int(r['destination_segment'])))
        for (bird,y,i,j),r in tk.items():
            need(j==i+1,'stage order');a,b=ec[bird,y,i],ec[bird,y,j]
            for surface in ('power','era5'):
                eq(r[surface+'_origin_phase'],a[surface+'_phase_days']);eq(r[surface+'_destination_phase'],b[surface+'_phase_days'])
            eq(r['origin_replicate_difference'],a['era5_minus_power_phase_days']);eq(r['destination_replicate_difference'],b['era5_minus_power_phase_days'])
        need(len(req['requests'])==req['request_count']==14 and all(x['status_code']==200 for x in req['requests']),'request receipt')
        result={'status':'PASS_RETAINED_ONSET_AND_PHASE_LINKAGE_ONLY','archives':list(PINS),'power_cell_years':len(cc),'power_cells':len({key[:2] for key in cc}),'event_keys':len(ev),'transition_keys':len(tk),'identity_checks':checks,'max_absolute_difference_days':maxerr,'era5_valid_daily_value_counts':dict(Counter(r['valid_daily_values'] for r in ec.values())),'era5_request_receipts':14,'raw_temperature_series_in_audited_archives':False,'limits':'Only the two exact archived bundles audited. Retained derived onset tables and request logs, not the daily/hourly temperature series. Cannot establish original provider byte equality, reproduce onset derivation, or infer environmental cue use. No new weather requests or effects.'}
    Path(out).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main(*sys.argv[1:])
