#!/usr/bin/env python3
"""Observed staging-time accounting, not measured compressibility or fitness."""
import csv, hashlib, io, json, sys, zipfile
from collections import defaultdict
from datetime import datetime, timezone
from fractions import Fraction as F
from pathlib import Path
import statistics as st
DESIGN='92a90ffcd527f9b92daaee30254a14d135b7dd02'
SOURCE='d61afae4a4dcf62f0947c5ec49684aeb4cebad18fabde9b8eb74035fe4326388'
CAL='f65dac21dd23cdc38c84b2165daec06c5290688e90992eb824496cca82cf409f'
PINS={'stage3_wigeon_staging_sites.csv':'78e359e9fe9336a9aaeceebcfaf5c3065b6209f3b1da93dcda0ef94c593ead15','stage3_wigeon_controller_transitions.csv':'095b8b63a1a6ee284941be914fef226e360c222cea27ea24ed50c57791db5d48','stage3_wigeon_hmm_reconstruction_receipt.json':'b0b9927618f548e35e4da4967ac371c2a8223c286d51028276685235c6b8fffb','stage3_wigeon_track_summary.csv':'3c842555ff0defdf1a9ceac61382d5833ccf0daeaae11db22c3f4fab6b26f7a8'}
DAY=86400; EPOCH=datetime(1970,1,1,tzinfo=timezone.utc); FS=tuple(F(j,4) for j in range(5)); DELAYS=(1,3,7,14)
def digest(b):return hashlib.sha256(b).hexdigest()
def table(z,n):return list(csv.DictReader(io.StringIO(z.read(n).decode('utf-8-sig'))))
def key(r):return r['individual_id'],int(r['year']),int(r['segment'])
def tk(r):return r['individual_id'],int(r['year']),int(r['origin_segment']),int(r['destination_segment'])
def time(s):
    d=datetime.fromisoformat(s);assert d.utcoffset().total_seconds()==0 and d.microsecond==0;return d,int((d-EPOCH).total_seconds())
def stats(v):
    v=sorted(v);assert v
    def quant(q):
        k=F(len(v)-1)*q;i=k.numerator//k.denominator;j=min(i+1,len(v)-1);return v[i]+(k-i)*(v[j]-v[i])
    return {k:float(z) for k,z in [('mean',st.mean(v)),('q25',quant(F(1,4))),('median',quant(F(1,2))),('q75',quant(F(3,4))),('min',v[0]),('max',v[-1])]}
def weights(rows,fn):
    g=defaultdict(list)
    for r in rows:g[r['bird']].append(fn(r))
    v=[st.mean(x) for x in g.values()];return float(st.mean(v))
def calc(intervals,t):
    rem=[max(F(0),b-max(a,t)) for a,b in intervals]
    # independent overlap by total staging duration minus clipped elapsed duration
    check=sum((b-a)-min(b-a,max(F(0),t-a)) for a,b in intervals)
    assert sum(rem)==check
    return {'all':sum(rem)/DAY,'reserve_24h':sum(max(F(0),g-DAY) for g in rem)/DAY,'half':sum(rem)/(2*DAY)}
def main(src,cal,out):
    assert digest(Path(src).read_bytes())==SOURCE and digest(Path(cal).read_bytes())==CAL
    with zipfile.ZipFile(src) as z,zipfile.ZipFile(cal) as c:
        assert z.testzip() is None and c.testzip() is None
        for p,h in PINS.items():assert digest(z.read(p))==h
        s=table(z,'stage3_wigeon_staging_sites.csv');t=table(z,'stage3_wigeon_controller_transitions.csv');ts=table(z,'stage3_wigeon_track_summary.csv');es=table(c,'outputs/wigeon_power_era5_event_calibration.csv');ct=table(c,'outputs/wigeon_power_era5_transition_calibration.csv')
    assert len(s)==len(es)==256 and len(t)==len(ct)==224 and len(ts)==33
    sd={key(r):r for r in s};ed={key(r):r for r in es};td={tk(r):r for r in t};cd={tk(r):r for r in ct}
    assert len(sd)==len(ed)==256 and len(td)==len(cd)==224 and sd.keys()==ed.keys() and td.keys()==cd.keys()
    chains=defaultdict(list);trackkeys={(r['individual_id'],int(r['year'])) for r in ts};assert len(trackkeys)==33
    for k,r in sd.items():
        a,u=time(r['arrival']);b,v=time(r['last_loc']);assert a.year==b.year==k[1] and v>=u
        assert r['arrival_before_july']=='True' and r['manual_within_winter_exclusion']=='False'
        assert float(r['duration_days'])==(b.date()-a.date()).days
        assert abs(float(ed[k]['arrival_doy'])-(a.timetuple().tm_yday+F(u%DAY,DAY)))<1e-9
        chains[k[:2]].append((k[2],u,v,r))
    assert len(chains)==32 and len({k[0] for k in chains})==28 and set(chains)<=trackkeys
    rows=[];held=[];seen=set();checks=0
    for (bird,year),rr in sorted(chains.items()):
        rr=sorted(rr);pairs=list(zip(rr,rr[1:]));issues=[]
        if len(rr)<2:issues.append('short_chain')
        for (i,a,b,r),(j,c,d,q) in pairs:
            k=bird,year,i,j;seen.add(k)
            if j!=i+1 or c<b or k not in td:issues.append('chronology_or_link')
            elif abs(float(r['time_btw_days'])-F(c-b,DAY))>1e-9 or float(td[k]['origin_stopover_days'])!=float(r['duration_days']) or float(cd[k]['origin_stopover_days'])!=float(r['duration_days']):issues.append('duration_mismatch')
        if rr[-1][3]['time_btw_days']!='':issues.append('terminal_gap')
        if issues:held.append({'year':year,'issues':sorted(set(issues))});continue
        a0=rr[0][1];end=rr[-1][1];span=end-a0;intervals=[(F(a),F(b)) for _,a,b,_ in rr[:-1]]
        dwell=sum(b-a for a,b in intervals);gap=sum(c-b for (_,a,b,r),(_,c,d,q) in pairs)
        assert span>0 and dwell+gap==span
        r={'bird':bird,'year':year,'span':F(span,DAY),'dwell':dwell/DAY,'gap':F(gap,DAY),'stages':len(rr),'f':{}}
        for f in FS:
            z=calc(intervals,F(a0)+f*span);checks+=1
            assert 0<=z['reserve_24h']<=z['all'] and 0<=z['half']<=z['all'] and z['all']<=(1-f)*r['span']
            r['f'][f]=z
        for m in ('all','reserve_24h','half'):
            v=[r['f'][f][m] for f in FS];assert all(a>=b for a,b in zip(v,v[1:])) and v[-1]==0
        rows.append(r)
    assert seen==set(td) and len(rows)+len(held)==32
    result={'status':'COMPLETE_DESCRIPTIVE_STAGING_BUDGET','design_commit':DESIGN,'archive_sha256':SOURCE,'calibration_sha256':CAL,'members':PINS,'support':{'events':len(s),'transitions':len(t),'source_tracks':len(ts),'source_birds':len({r['individual_id'] for r in ts}),'admitted_chains':len(rows),'admitted_birds':len({r['bird'] for r in rows}),'held_chains':held,'outside_staging_chain':len(trackkeys-set(chains)),'years':{str(y):sum(r['year']==y for r in rows) for y in sorted({r['year'] for r in rows})},'overlap_identity_checks':checks},'budget':{},'checkpoints':[]}
    for name in ('span','dwell','gap'):
        result['budget'][name]={'chain':stats([r[name] for r in rows]),'bird_equal_mean':weights(rows,lambda r:r[name])}
    result['budget']['dwell_fraction']={'chain':stats([r['dwell']/r['span'] for r in rows]),'bird_equal_mean':weights(rows,lambda r:r['dwell']/r['span'])}
    for f in FS:
        rr={'fraction_elapsed':float(f),'scenarios':{}}
        for m in ('all','reserve_24h','half'):
            vals=[r['f'][f][m] for r in rows];ok=[r for r in rows if r['f'][F(0)][m]>0]
            x={'remaining_days':stats(vals),'bird_equal_mean_days':weights(rows,lambda r:r['f'][f][m]),'ratio_support_chains':len(ok),'ratio_support_birds':len({r['bird'] for r in ok}),'ratio_initial':stats([r['f'][f][m]/r['f'][F(0)][m] for r in ok]) if ok else None,'bird_equal_mean_ratio':weights(ok,lambda r:r['f'][f][m]/r['f'][F(0)][m]) if ok else None,'delay':{}}
            for d in DELAYS:
                x['delay'][str(d)]={'chains_with_budget':sum(v>=d for v in vals),'chain_fraction':sum(v>=d for v in vals)/len(vals),'bird_equal_fraction':weights(rows,lambda r:int(r['f'][f][m]>=d)),'bird_equal_residual_days':weights(rows,lambda r:max(F(0),d-r['f'][f][m]))}
            rr['scenarios'][m]=x
        result['checkpoints'].append(rr)
    # independent per-chain exact accounting; only aggregate results leave workspace
    Path(out).write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':main(*sys.argv[1:])
