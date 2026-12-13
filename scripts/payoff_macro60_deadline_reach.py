#!/usr/bin/env python3
"""Fixed-calendar documented GPS reach, with explicitly conditional missingness bounds."""
import csv, hashlib, io, itertools, json, sys, zipfile
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
DESIGN='b1d0cef73f9750f96c185be3a315d01705ce811e'
REF='0a1ea0caaa008c535bd9b4e782144d0bad3e0a9beb6e415a3f061e9e02514f14'
REFP={'control':'3511591f8bcb58bb9e587603b867a64fb25a0f5ceb82ed8e778699dd5c745f68','delayed':'811da2fb5a2cc1d3b5067304ee041bfb83ace9a0f5735b649dd758c544adbc7e'}
PINS={'control':(289189615,'23b8a2663975798173757aa41061e7d9','c6a1c08430da2fb42d9af5be2c7394b85016bc66a5598f1b74cf62f7b0823fa1'),
'delayed1':(297340370,'fc729bac3f25dd67da12f3f38f54a2dc','26c0ff6471b9f1f62d48f0ccbc22a5c8eaaff0793218dfd21e1aa9c2818f79c9'),
'delayed2':(340226821,'d5a8fe5483bae6e16d90337a5eb8c701','6f4a2575eaece8d87da3f81b823eb0eeb28748603cda6a6feec5070a3de2ec08'),
'delayed3':(360446697,'0fceec316a2983142704b4102ba30934','f4e73c44972215ee30b386b15503a5ee73aa88bfe41d396a039f1469ded875e1')}
DAY=86400*10**9; CATS=('north','band','south','below30'); TH=(47.5,44,40,35,30); DATES=((8,31),(9,30),(10,31),(11,30),(12,31),(1,31)); GAPS=(1,7,14)
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def epoch(d):return (d-date(1970,1,1)).days*DAY
def archive(p,h):
    b=Path(p).read_bytes();need(sha(b)==h,'outer archive hash');z=zipfile.ZipFile(io.BytesIO(b));need(z.testzip() is None,'CRC');return z
def reference(p):
    out={}
    with archive(p,REF) as z:
        for g,h in REFP.items():
            b=z.read(g+'_reference.csv');need(sha(b)==h,'reference member');r=[x for x in csv.DictReader(io.StringIO(b.decode('utf-8-sig'))) if any(x.values())];out[g]={i:int(x['deploy-on-date'][:4]) for i,x in enumerate(r)}
    need(Counter(out['control'].values())=={2019:9,2020:10} and Counter(out['delayed'].values())=={2019:20,2020:20},'reference years');return out
def shard(p,k,roster):
    size,md5,h=PINS[k];g='control' if k=='control' else 'delayed'
    with archive(p,h) as z:r=json.loads(z.read('receipt.json'));b=z.read('daily.csv')
    need(r['status']=='GPS_SHARD_VERIFIED_REDUCED_NO_SCORES' and r['shard']==k and r['group']==g and r['crc_full_member_read'] is True,'receipt status')
    need((r['gps']['bytes'],r['gps']['md5'])==(size,md5) and r['reference']['sha256']==REFP[g] and sha(b)==r['daily_sha256'],'source pins')
    rr=csv.DictReader(io.StringIO(b.decode()));need(rr.fieldnames==['bird_ordinal','date','n','first_ns','last_ns','lat_min','lat_max',*[c+'_first_ns' for c in CATS]],'header');out={}
    for x in rr:
        i=int(x['bird_ordinal']);d=date.fromisoformat(x['date']);n=int(x['n']);a,t=int(x['first_ns']),int(x['last_ns']);lo,hi=float(x['lat_min']),float(x['lat_max']);c=tuple(int(x[v+'_first_ns']) if x[v+'_first_ns'] else None for v in CATS)
        need(i in roster[g] and date(roster[g][i],7,1)<=d<date(roster[g][i]+1,7,1),'ordinal/window');q=epoch(d)
        need(n>0 and q<=a<=t<q+DAY and -90<=lo<=hi<=90 and all(v is None or a<=v<=t for v in c),'daily support')
        need((c[0] is not None)==(hi>=47.5) and (c[2] is not None)==(lo<44) and (c[3] is not None)==(lo<30) and (c[1] is None or (lo<47.5 and hi>=44)),'category support')
        need((i,d) not in out,'duplicate ordinal/date');out[i,d]=(n,a,t,lo,hi,*c)
    need(sum(v[0] for v in out.values())==r['accepted'] and len(out)==r['roster_coverage']['daily_rows'],'reduced count');return out

def mn(v):return min((x for x in v if x is not None),default=None)
def merge(parts):
    out={}
    for part in parts:
        for k,v in part.items():
            if k not in out:out[k]=v;continue
            u=out[k];out[k]=(u[0]+v[0],min(u[1],v[1]),max(u[2],v[2]),min(u[3],v[3]),max(u[4],v[4]),*(mn((a,b)) for a,b in zip(u[5:],v[5:])))
    return out

def eval_bird(days,y,end,h):
    dates=sorted(days);prior=[d for d in dates if d<=end];hits=sum(days[d][3]<h for d in prior);after=[d for d in dates if d>=end];span=None
    if dates[0]<=date(y,8,31) and after and dates[0]<=end:
        p=[d for d in dates if d<=after[0]];span=max(((b-a).days for a,b in zip(p,p[1:])),default=0)
    return dict(hit=hits>0,two=hits>=2,tail7=any(d>end-timedelta(days=7) for d in prior),tail30=any(d>end-timedelta(days=30) for d in prior),through=bool(after),days=len(prior),fraction=F(len(prior),(end-date(y,7,1)).days+1),dense={str(g):span is not None and span<=g for g in GAPS})
def passage_class(days,y):
    cut=date(y,10,31);p=[v for d,v in days.items() if d<=cut];t=[mn(v[j] for v in p) for j in (5,6,7)]
    if any(x is None for x in t) or not t[0]<t[1]<t[2]:return 'no_documented_passage'
    return 'fast' if t[2]-t[1]<=2*DAY else 'other_complete'
def summarize(rr):
    n=len(rr);x=sum(r['hit'] for r in rr);two=sum(r['two'] for r in rr);bounds={'unrestricted':[F(x,n),F(1)]};negative={}
    for g in GAPS:
        k=str(g);v=sum(not r['hit'] and r['dense'][k] for r in rr);negative[k]=v;bounds[k]=[F(x,n),F(n-v,n)]
    return dict(n=n,hit=x,two=two,rate=F(x,n),two_rate=F(two,n),bounds=bounds,conditional_negative=negative,coverage={**{k:sum(r[k] for r in rr) for k in ('tail7','tail30','through')},'mean_observed_day_fraction':mean(r['fraction'] for r in rr),'dense':{str(g):sum(r['dense'][str(g)] for r in rr) for g in GAPS}})
def contrasts(a,b):
    return dict(observed=b['rate']-a['rate'],two_day=b['two_rate']-a['two_rate'],bounds={k:[b['bounds'][k][0]-a['bounds'][k][1],b['bounds'][k][1]-a['bounds'][k][0]] for k in a['bounds']},additional_delayed_hits_to_erase=max(0,next(i for i in range(b['n']-b['hit']+1) if F(b['hit']+i,b['n'])>=a['rate'])),conditional_negative_control=a['conditional_negative'],conditional_negative_delayed=b['conditional_negative'])
def encode(x):
    if isinstance(x,F):return float(x)
    if isinstance(x,dict):return {k:encode(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [encode(v) for v in x]
    return x

def tests():
    y=2019;t=date(y,8,31);v=lambda a:(1,0,0,a,a,None,None,None,None)
    r=eval_bird({t:v(44)},y,t,44);need(not r['hit'],'strict boundary')
    r=eval_bird({t:v(43),t+timedelta(days=1):v(42)},y,t,44);need(r['hit'] and not r['two'],'cutoff')
    r=eval_bird({t-timedelta(days=1):v(43),t:v(43)},y,t,44);need(r['two'] and r['dense']['1'],'two-day/dense')
    r=eval_bird({t-timedelta(days=8):v(45),t:v(45)},y,t,44);need(not r['dense']['7'] and r['dense']['14'],'gap sensitivity')
    r=eval_bird({t+timedelta(days=1):v(43)},y,t,44);need(not r['hit'] and not r['dense']['14'],'late start')
    a=summarize([eval_bird({t:v(43)},y,t,44)]);b=summarize([eval_bird({t:v(45)},y,t,44)]*2);z=contrasts(a,b);need(z['additional_delayed_hits_to_erase']==2 and z['bounds']['unrestricted']==[-1,0] and z['bounds']['1']==[-1,-1],'bounds/tipping')
    need(eval_bird({t:v(43)},y,t,45)['hit'] and not eval_bird({t:v(43)},y,t,40)['hit'],'threshold nesting')

def main(ref,files,out):
    tests();roster=reference(ref);parts=[shard(p,k,roster) for p,k in zip(files,PINS)];control=parts[0];delayed=merge(parts[1:]);need(all(merge(p)==delayed for p in itertools.permutations(parts[1:])),'merge permutation');birds={}
    for g,a in [('control',control),('delayed',delayed)]:
        birds[g]=defaultdict(dict)
        for (i,d),v in a.items():birds[g][i][d]=v
        need(set(birds[g])==set(roster[g]),'full roster')
    classes={g:{i:passage_class(d,roster[g][i]) for i,d in bd.items()} for g,bd in birds.items()}
    need(Counter(classes['control'].values())=={'other_complete':17,'no_documented_passage':2} and Counter(classes['delayed'].values())=={'fast':10,'other_complete':5,'no_documented_passage':25},'Macro59 passage classification replay')
    checks=0;cells=[];previous={};lastth={}
    for month,day in DATES:
        tag=f'{month:02d}-{day:02d}'
        for h in TH:
            groups={};diff={}
            for yfilter in ('all',2019,2020):
                s={}
                for g,bd in birds.items():
                    rows=[];direct=0
                    for i,days in bd.items():
                        y=roster[g][i]
                        if yfilter!='all' and y!=yfilter:continue
                        end=date(y+(month==1),month,day);r=eval_bird(days,y,end,h);rows.append(r)
                        direct+=int(any(d<=end and v[3]<h for d,v in days.items()))
                    z=summarize(rows);need(z['hit']==direct and z['two']<=z['hit'],'count check');checks+=1
                    key=(g,yfilter,h);need(z['hit']>=previous.get(key,0),'calendar monotonicity');previous[key]=z['hit'];key=(g,yfilter,tag);need(z['hit']<=lastth.get(key,z['n']),'threshold nesting');lastth[key]=z['hit'];s[g]=z
                groups[str(yfilter)]=s;diff[str(yfilter)]=contrasts(s['control'],s['delayed'])
            a,b=diff['2019'],diff['2020'];diff['equal_year']={'observed':mean([a['observed'],b['observed']]),'two_day':mean([a['two_day'],b['two_day']]),'bounds':{k:[mean([a['bounds'][k][j],b['bounds'][k][j]]) for j in (0,1)] for k in a['bounds']}}
            secondary={}
            for g,bd in birds.items():
                secondary[g]={}
                for cat in sorted(set(classes[g].values())):
                    r=[eval_bird(d,roster[g][i],date(roster[g][i]+(month==1),month,day),h) for i,d in bd.items() if classes[g][i]==cat]
                    secondary[g][cat]={'n':len(r),'documented_hit':sum(x['hit'] for x in r),'two_day_hit':sum(x['two'] for x in r)}
            cells.append(dict(deadline=tag,threshold=h,groups=groups,contrasts=diff,retrospective_passage_classes=secondary))
    result=dict(status='COMPLETE_DOCUMENTED_REACH_AND_CONDITIONAL_BOUNDS',design_commit=DESIGN,counts=dict(roster=59,daily_rows=sum(len(p) for p in parts),accepted_fixes=sum(v[0] for p in parts for v in p.values())),independent_group_count_checks=checks,synthetic_checks=7,merge_permutations=6,primary={'deadline':'10-31','threshold':44},cells=cells,limits='Documented GPS reach only, not actual nonreach or true geographic goal. Conditional bounds assume no missed crossings on coverage-supported tracks including before first fix. No causal or fitness inference.')
    Path(out).write_text(json.dumps(encode(result),sort_keys=True,indent=2,allow_nan=False)+'\n')
    for c in cells:
        if c['threshold'] in (44,30):
            g=c['groups']['all'];z=c['contrasts']['all'];print(c['deadline'],c['threshold'],g['control']['hit'],g['delayed']['hit'],float(z['observed']),z['additional_delayed_hits_to_erase'],{k:[float(v) for v in b] for k,b in z['bounds'].items()})
    print('PASS',checks)
if __name__=='__main__':main(sys.argv[1],sys.argv[2:6],sys.argv[6])
