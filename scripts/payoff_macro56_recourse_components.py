#!/usr/bin/env python3
"""Partition observed timing departures from a past-only reference, not causal correction."""
import csv, hashlib, io, json, math, sys, zipfile
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from pathlib import Path
import statistics as st
DESIGN='e39a800f8bb1ec88daa3c3b54a2164a42eec6bda'
PINS=('d61afae4a4dcf62f0947c5ec49684aeb4cebad18fabde9b8eb74035fe4326388','f65dac21dd23cdc38c84b2165daec06c5290688e90992eb824496cca82cf409f','323efb5a34b96d5f779340a5ce777a272dd2300ba078eec6fd079b4d3bbec262')
SURF=('power','era5')
DAY=86400

def require(b,msg):
    if not b:raise ValueError(msg)
def key(r):return r['individual_id'],int(r['year']),int(r['segment'])
def tkey(r):return r['individual_id'],int(r['year']),int(r['origin_segment']),int(r['destination_segment'])
def read(z,n):return list(csv.DictReader(io.StringIO(z.read(n).decode('utf-8-sig'))))
def stamp(s):
    d=datetime.fromisoformat(s);require(d.utcoffset().total_seconds()==0 and d.microsecond==0,'UTC seconds');return d

def doy(d):return F((d-d.replace(month=1,day=1,hour=0,minute=0,second=0)).days)+1+F(d.hour*3600+d.minute*60+d.second,DAY)
def mean(xs):return st.mean(xs)
def close(a,b,tol=1e-8):return abs(float(a-b))<tol

def load(paths):
    for p,pin in zip(paths,PINS):require(hashlib.sha256(Path(p).read_bytes()).hexdigest()==pin,'archive digest')
    with zipfile.ZipFile(paths[0]) as z,zipfile.ZipFile(paths[1]) as c,zipfile.ZipFile(paths[2]) as g:
        require(all(f.testzip() is None for f in (z,c,g)),'CRC')
        s=read(z,'stage3_wigeon_staging_sites.csv');t=read(z,'stage3_wigeon_controller_transitions.csv');e=read(c,'outputs/wigeon_power_era5_event_calibration.csv');ct=read(c,'outputs/wigeon_power_era5_transition_calibration.csv');gt=read(g,'wigeon_predictive_connectivity_transitions.csv')
    sd={key(r):r for r in s};ed={key(r):r for r in e};td={tkey(r):r for r in t};cd={tkey(r):r for r in ct};gd={tkey(r):r for r in gt}
    require(len(s)==len(sd)==len(e)==len(ed)==256 and sd.keys()==ed.keys(),'event identity')
    require(len(t)==len(td)==len(ct)==len(cd)==len(gt)==len(gd)==224 and td.keys()==cd.keys()==gd.keys(),'transition identity')
    rows=[]
    for (bird,y,i,j),r in sorted(td.items()):
        a,b=sd[bird,y,i],sd[bird,y,j];ea,eb=ed[bird,y,i],ed[bird,y,j];k=bird,y,i,j;cc=cd[k];gg=gd[k]
        u,v,w=stamp(a['arrival']),stamp(a['last_loc']),stamp(b['arrival'])
        require(u.year==v.year==w.year==y and u<=v<=w and j==i+1,'chronology')
        for stg in (a,b):require(stg['arrival_before_july']=='True' and stg['manual_within_winter_exclusion']=='False','stage admission')
        S=F(int((v-u).total_seconds()),DAY);G=F(int((w-v).total_seconds()),DAY);A,D=doy(u),doy(w)
        require(D-A==S+G and close(G,float(a['time_btw_days'])),'elapsed decomposition')
        require(float(a['duration_days'])==(v.date()-u.date()).days==float(r['origin_stopover_days'])==float(cc['origin_stopover_days'])==float(gg['origin_stopover_days']),'calendar dwell identity')
        require(close(A,float(ea['arrival_doy'])) and close(D,float(eb['arrival_doy'])),'arrival identity')
        row=dict(bird=bird,year=y,pair=(i,j),A=A,D=D,S=S,G=G)
        for surf in SURF:
            ha=float(ea[surf+'_tgs_onset_doy']);hb=float(eb[surf+'_tgs_onset_doy']);require(math.isfinite(ha+hb),'finite onset')
            require(close(float(A)-ha,float(cc[surf+'_origin_phase'])) and close(float(D)-hb,float(cc[surf+'_destination_phase'])),'phase identity')
            row['HA_'+surf]=ha;row['HD_'+surf]=hb
        rows.append(row)
    require(len(rows)==224 and len({r['bird'] for r in rows})==28,'population')
    return rows

def ref_year_equal(rows,names):
    years=sorted({r["year"] for r in rows})
    return {k:mean([mean([r[k] for r in rows if r["year"]==y]) for y in years]) for k in names}

def build(rows):
    out=[];first=0;held=0;checks=0
    names=['A','D','S','G']+['H'+a+'_'+s for a in ('A','D') for s in SURF]
    for r in rows:
        past=[p for p in rows if p['pair']==r['pair'] and p['year']<r['year']]
        if not past:first+=1;continue
        if len({p['bird'] for p in past})<3:held+=1;continue
        ref=ref_year_equal(past,names)
        # Explicit independent training filter: perturb every nontraining record.
        alt=[{**p,**{k:p[k]+10000 for k in names}} if p['year']>=r['year'] else p for p in rows]
        other=[p for p in alt if p['pair']==r['pair'] and p['year']<r['year']]
        require(ref==ref_year_equal(other,names),'future perturbation');checks+=1
        d={**r};d.update({k+'0':ref[k] for k in names});d['dA']=r['A']-ref['A'];d['dS']=r['S']-ref['S'];d['dG']=r['G']-ref['G'];d['dE']=d['dS']+d['dG'];d['dD']=r['D']-ref['D']
        require(d['dD']==d['dA']+d['dE'],'exact anomaly identity')
        pred=r['A']+ref['S']+ref['G'];d['fixed_calendar_loss']=(pred-ref['D'])**2;d['observed_calendar_loss']=(r['D']-ref['D'])**2
        d['calendar_gain']=d['fixed_calendar_loss']-d['observed_calendar_loss']
        for s in SURF:
            d['phase_'+s]=float(d['dA'])-(r['HA_'+s]-ref['HA_'+s]);h=r['HD_'+s]-ref['HD_'+s];target=float(ref['D'])+h
            d['fixed_'+s]=(float(pred)-target)**2;d['observed_'+s]=(float(r['D'])-target)**2
            d['phase_gain_'+s]=d['fixed_'+s]-d['observed_'+s];d['I_'+s]=d['phase_gain_'+s]-float(d['calendar_gain'])
            d['IS_'+s]=2*float(d['dS'])*h;d['IG_'+s]=2*float(d['dG'])*h
            require(close(d['I_'+s],d['IS_'+s]+d['IG_'+s]),'alignment identity')
        out.append(d)
    require(len(out)==90 and first==128 and held==6 and len({r['bird'] for r in out})==11 and len({r['pair'] for r in out})==12 and len({(r['pair'],r['year']) for r in out})==17 and Counter(r['year'] for r in out)=={2019:84,2020:6},'evaluation support')
    return out,dict(no_earlier_year=first,insufficient_training=held,training_future_perturbations=checks)

def wt(rows,kind):
    if kind=='bird':
        n=Counter(r['bird'] for r in rows);return [F(1,len(n)*n[r['bird']]) for r in rows]
    n=Counter((r['pair'],r['year']) for r in rows); y=defaultdict(set)
    for p,t in n:y[p].add(t)
    return [F(1,len(y)*len(y[r['pair']])*n[r['pair'],r['year']]) for r in rows]
def weighted(rows,w,key):return sum(float(z)*float(r[key]) for r,z in zip(rows,w))
def slopes(rows,w,xkey,center=False):
    # weighted intercept slopes; optional within-pair-year demeaning with same row weights.
    keys=[xkey,'dS','dG','dE','dD'];v={k:[float(r[k]) for r in rows] for k in keys}
    if center:
        groups=defaultdict(list)
        for i,r in enumerate(rows):groups[r['pair'],r['year']].append(i)
        for k in keys:
            for ii in groups.values():
                m=sum(float(w[i])*v[k][i] for i in ii)/sum(float(w[i]) for i in ii)
                for i in ii:v[k][i]-=m
    else:
        for k in keys:
            m=sum(float(z)*a for z,a in zip(w,v[k]));v[k]=[a-m for a in v[k]]
    x=v[xkey];den=sum(float(z)*a*a for z,a in zip(w,x));require(den>0,'nonzero x variance')
    b={k:sum(float(z)*a*c for z,a,c in zip(w,x,v[k]))/den for k in keys[1:]}
    require(close(b['dE'],b['dS']+b['dG']),'slope decomposition')
    if xkey=='dA':require(close(b['dD'],1+b['dE']),'arrival slope identity')
    return b

def score(rows,kind):
    w=wt(rows,kind);require(sum(w)==1,'weights');keys=['fixed_calendar_loss','observed_calendar_loss','calendar_gain']+[k+'_'+s for s in SURF for k in ('fixed','observed','phase_gain','I','IS','IG')]
    z={k:weighted(rows,w,k) for k in keys}
    require(close(z['fixed_calendar_loss']-z['observed_calendar_loss'],z['calendar_gain']),'calendar gain')
    for s in SURF:require(close(z['I_'+s],z['IS_'+s]+z['IG_'+s]) and close(z['phase_gain_'+s],z['fixed_'+s]-z['observed_'+s]),'summary identity')
    z['slopes']={x:{'pooled':slopes(rows,w,x),'within_pair_year':slopes(rows,w,x,True)} for x in ('dA','phase_power','phase_era5')}
    return z

def main(src,cal,conn,out):
    rows,gate=build(load((src,cal,conn)))
    result=dict(status='COMPLETE_DESCRIPTIVE_RECOURSE_PARTITION',design_commit=DESIGN,archive_sha256=PINS,gate=gate,support=dict(transitions=len(rows),birds=len({r['bird'] for r in rows}),pairs=len({r['pair'] for r in rows}),pair_years=len({(r['pair'],r['year']) for r in rows}),years=dict(Counter(r['year'] for r in rows))))
    result['pair_equal']=score(rows,'pair');result['bird_equal']=score(rows,'bird')
    # Published Macro36 rounded target results; do not accept a mismatched estimand.
    pins={'fixed_power':233.694,'observed_power':248.403,'fixed_era5':212.387,'observed_era5':230.269,'I_power':-6.658,'I_era5':-9.832,'calendar_gain':-8.050}
    result['macro36_replay_errors']={k:result['pair_equal'][k]-v for k,v in pins.items()};require(max(map(abs,result['macro36_replay_errors'].values()))<.002,'prior benchmark mismatch')
    # Independent grouped averaging (route pair, then year, then row).
    groups=defaultdict(list)
    for r in rows:groups[r['pair'],r['year']].append(r)
    result['group_average_checks']=0
    for k in pins:
        rr=defaultdict(list)
        for (p,y),v in groups.items():rr[p].append(mean([float(r[k]) for r in v]))
        val=mean([mean(v) for v in rr.values()]);require(close(val,result['pair_equal'][k]),'independent weights');result['group_average_checks']+=1
    def leaves(group,kind):
        v=[score([r for r in rows if r[group]!=g],kind) for g in sorted({r[group] for r in rows})]
        def ranges(ds):
            return {k:ranges([a[k] for a in ds]) if isinstance(ds[0][k],dict) else [min(a[k] for a in ds),max(a[k] for a in ds)] for k in ds[0]}
        return ranges(v)
    result['omission']={k:{g:leaves(g,k) for g in ('bird','pair')} for k in ('pair','bird')}
    result['pair_sign_counts']={k:dict(Counter('positive' if v>0 else 'negative' if v<0 else 'zero' for v in [weighted(rr,wt(rr,'pair'),k) for rr in [[r for r in rows if r['pair']==p] for p in sorted({r['pair'] for r in rows})]])) for k in ('I_power','IS_power','IG_power','I_era5','IS_era5','IG_era5')}
    Path(out).write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='omission'},indent=2))
if __name__=='__main__':main(*sys.argv[1:])
