#!/usr/bin/env python3
"""First-observed-fix passage, not published burst-end or release-time reconstruction."""
import csv,hashlib,io,itertools,json,math,sys,zipfile
from collections import defaultdict,Counter
from datetime import datetime,timezone,timedelta
from fractions import Fraction as F
from pathlib import Path
from statistics import mean,median
DAY=86400*10**9
REFSHA='0a1ea0caaa008c535bd9b4e782144d0bad3e0a9beb6e415a3f061e9e02514f14'
PINS={'control':(289189615,'23b8a2663975798173757aa41061e7d9'),'delayed1':(297340370,'fc729bac3f25dd67da12f3f38f54a2dc'),'delayed2':(340226821,'d5a8fe5483bae6e16d90337a5eb8c701'),'delayed3':(360446697,'0fceec316a2983142704b4102ba30934')}
REFP={'control':'3511591f8bcb58bb9e587603b867a64fb25a0f5ceb82ed8e778699dd5c745f68','delayed':'811da2fb5a2cc1d3b5067304ee041bfb83ace9a0f5735b649dd758c544adbc7e'}
CATS=('north','band','south','below30')
HEADER=['bird_ordinal','date','n','first_ns','last_ns','lat_min','lat_max',*[k+'_first_ns' for k in CATS]]
def sha(x):return hashlib.sha256(x).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def epoch(s):return int((datetime.fromisoformat(s).replace(tzinfo=timezone.utc)-datetime(1970,1,1,tzinfo=timezone.utc)).total_seconds())*10**9
def get(z,n):
    v=[x for x in z.namelist() if x==n or x.endswith('/'+n)]
    need(len(v)==1,'missing/ambiguous archive member '+n);return z.read(v[0])
def read_reference(p):
    raw=Path(p).read_bytes();need(sha(raw)==REFSHA,'reference zip hash')
    out={}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(z.testzip() is None,'reference CRC')
        for g,h in REFP.items():
            b=get(z,g+'_reference.csv');need(sha(b)==h,'reference member hash')
            r=[x for x in csv.DictReader(io.StringIO(b.decode('utf-8-sig'))) if any(x.values())]
            out[g]={i:int(x['deploy-on-date'][:4]) for i,x in enumerate(r)}
        need(Counter(out['control'].values())=={2019:9,2020:10} and Counter(out['delayed'].values())=={2019:20,2020:20},'roster year mismatch')
    return out
def read_shard(p,key,roster):
    raw=Path(p).read_bytes();g='control' if key=='control' else 'delayed'
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(z.testzip() is None,'shard artifact CRC');r=json.loads(get(z,'receipt.json'));b=get(z,'daily.csv')
    need(r['status']=='GPS_SHARD_VERIFIED_REDUCED_NO_SCORES' and r['shard']==key and r['group']==g and r['crc_full_member_read'] is True,'shard not verified')
    need((r['gps']['bytes'],r['gps']['md5'])==PINS[key] and r['reference']['sha256']==REFP[g] and sha(b)==r['daily_sha256'],'source/derived digest mismatch')
    rows=csv.DictReader(io.StringIO(b.decode()));need(rows.fieldnames==HEADER,'daily header');out={}
    for x in rows:
        i=int(x['bird_ordinal']);d=x['date'];n=int(x['n']);a=int(x['first_ns']);t=int(x['last_ns']);lo=float(x['lat_min']);hi=float(x['lat_max']);c=tuple(int(x[k+'_first_ns']) if x[k+'_first_ns'] else None for k in CATS)
        need(i in roster[g] and str(roster[g][i])+'-07-01'<=d<str(roster[g][i]+1)+'-07-01','roster/window');q=epoch(d)
        need(n>0 and q<=a<=t<q+DAY and -90<=lo<=hi<=90 and all(v is None or a<=v<=t for v in c),'daily support')
        need((c[0] is not None)==(hi>=47.5) and (c[2] is not None)==(lo<44) and (c[3] is not None)==(lo<30),'latitude/extrema inconsistency')
        need(c[1] is None or (lo<47.5 and hi>=44),'band inconsistency')
        need((i,d) not in out,'duplicate ordinal/date');out[i,d]=(n,a,t,lo,hi,*c)
    need(sum(v[0] for v in out.values())==r['accepted'] and len(out)==r['roster_coverage']['daily_rows'],'row count discrepancy')
    return out,dict(shard=key,artifact_sha256=sha(raw),gps_sha256=r['gps']['sha256'],daily_sha256=r['daily_sha256'],raw_rows=r['rows'],accepted_rows=r['accepted'],daily_rows=len(out),accepted_birds=len({k[0] for k in out}))
def mn(xs):return min((x for x in xs if x is not None),default=None)
def merge(parts):
    out={}
    for p in parts:
        for k,v in p.items():
            if k not in out:out[k]=v;continue
            u=out[k];out[k]=(u[0]+v[0],min(u[1],v[1]),max(u[2],v[2]),min(u[3],v[3]),max(u[4],v[4]),*(mn((a,b)) for a,b in zip(u[5:],v[5:])))
    return out
def passage(rows,y,last):
    a=[r for d,r in rows if d<=f'{y}-{last}'];t=[mn(r[j] for r in a) for j in (5,6,7)]
    if any(x is None for x in t):return dict(status='MISSING_CATEGORY',present=[x is not None for x in t])
    if not t[0]<t[1]<t[2]:return dict(status='NONORDERED_FIRST_FIXES',present=[True]*3)
    entry=F(t[1]-epoch(f'{y}-07-01'),DAY);exit=F(t[2]-epoch(f'{y}-07-01'),DAY);duration=F(t[2]-t[1],DAY);need(exit==entry+duration,'time identity')
    return dict(status='DOCUMENTED_PASSAGE',entry=entry,exit=exit,duration=duration)
def ranks(x):
    a=sorted(range(len(x)),key=lambda j:x[j]);r=[0.]*len(a);i=0
    while i<len(a):
        j=i+1
        while j<len(a) and x[a[j]]==x[a[i]]:j+=1
        for k in a[i:j]:r[k]=(i+j-1)/2
        i=j
    return r
def rho(rows):
    if len(rows)<5:return None
    a=ranks([r['duration'] for r in rows]);b=ranks([r['min_lat'] for r in rows]);a=[x-mean(a) for x in a];b=[x-mean(b) for x in b];den=math.sqrt(sum(x*x for x in a)*sum(x*x for x in b))
    return sum(x*y for x,y in zip(a,b))/den if den else None
def summarize(rows):
    out=dict(roster=len(rows),status_counts=dict(Counter(r['status'] for r in rows)),documented_below30=sum(r['below30'] for r in rows),monitored_to_jan31=sum(r['jan31'] for r in rows));a=[r for r in rows if r['status']=='DOCUMENTED_PASSAGE'];out['complete']=len(a)
    out['monitoring']={k:{'min':min(r[k] for r in rows),'median':median(r[k] for r in rows),'max':max(r[k] for r in rows)} for k in ('valid_days','track_span_days','min_lat')}
    if a:
        out['timing']={k:{'mean':mean(r[k] for r in a),'median':median(r[k] for r in a)} for k in ('entry','exit','duration')};need(out['timing']['exit']['mean']==out['timing']['entry']['mean']+out['timing']['duration']['mean'],'mean identity')
    else:out['timing']=None
    for label,b in [('all_complete',a),('jan31_complete',[r for r in a if r['jan31']])]:
        out[label]=dict(n=len(b),fast=sum(r['duration']<=2 for r in b),fast_documented_below30=sum(r['duration']<=2 and r['below30'] for r in b),fast_no_documented_below30=sum(r['duration']<=2 and not r['below30'] for r in b),rho_duration_min_lat=rho(b))
    return out
def contrast(a,b):
    if not a['timing'] or not b['timing']:return None
    z={k:b['timing'][k]['mean']-a['timing'][k]['mean'] for k in ('entry','exit','duration')};need(z['exit']==z['entry']+z['duration'],'contrast identity');return z
def run(ref,files,out):
    roster=read_reference(ref);parts=[];receipts=[]
    for key,p in zip(PINS,files):
        a,r=read_shard(p,key,roster);parts.append(a);receipts.append(r)
    c=parts[0];d=merge(parts[1:]);need(all(merge(p)==d for p in itertools.permutations(parts[1:])),'merge permutation')
    result=dict(status='COMPLETE_DESCRIPTIVE_FIRST_FIX_PASSAGE',inputs=receipts,windows={},source_definition='first-fix proxy, not GPS burst end; no release reconstruction')
    for last in ('10-31','12-31'):
        rows=[]
        for g,t in [('control',c),('delayed',d)]:
            need({i for i,day in t}==set(roster[g]),'HOLD_SUPPORT: incomplete roster first-year GPS')
            for i,y in roster[g].items():
                q=sorted((day,v) for (j,day),v in t.items() if i==j);r=passage(q,y,last)
                r.update(group=g,ordinal=i,year=y,valid_days=len(q),track_span_days=F(max(v[2] for day,v in q)-min(v[1] for day,v in q),DAY),min_lat=min(v[3] for day,v in q),below30=any(v[8] is not None for day,v in q),jan31=q[-1][0]>=f'{y+1}-01-31');rows.append(r)
        s={str(y):{g:summarize([r for r in rows if r['group']==g and (y=='all' or r['year']==y)]) for g in roster} for y in ('all',2019,2020)};z={y:contrast(v['control'],v['delayed']) for y,v in s.items()};v=[z[str(y)] for y in (2019,2020)];z['equal_year']=None if any(x is None for x in v) else {k:mean([x[k] for x in v]) for k in v[0]};result['windows'][last]=dict(groups=s,delayed_minus_control=z)
    Path(out).write_text(json.dumps(result,default=lambda x:float(x) if isinstance(x,F) else x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def tests():
    t=epoch('2019-07-01');r=(3,t,t+DAY//2,43.,48.,t,t+DAY//4,t+DAY//2,None);s=(1,t+DAY,t+DAY,42.,42.,None,None,t+DAY,None)
    need(passage([('2019-07-01',r)],2019,'10-31')['duration']==F(1,4),'duration test')
    need(passage([('2019-07-01',r[:6]+(None,)+r[7:])],2019,'10-31')['status']=='MISSING_CATEGORY','missing band test')
    need(passage([('2019-07-01',r[:5]+(t+DAY//2,t+DAY//4,t,None))],2019,'10-31')['status']=='NONORDERED_FIRST_FIXES','order test')
    need(passage([('2019-11-01',r)],2019,'10-31')['status']=='MISSING_CATEGORY','cutoff test')
    p={(0,'2019-07-01'):r};q={(0,'2019-07-01'):s};need(merge([p,q])==merge([q,p]) and merge([p,q])[(0,'2019-07-01')][0]==4,'merge test')
    a={'timing':{'entry':{'mean':F(2)},'exit':{'mean':F(5)},'duration':{'mean':F(3)}}};b={'timing':{'entry':{'mean':F(4)},'exit':{'mean':F(6)},'duration':{'mean':F(2)}}};need(contrast(a,b)=={'entry':2,'exit':1,'duration':-1},'contrast test');need(contrast(a,{'timing':None}) is None,'censoring test')
    print('PASS: 7 synthetic checks')
if __name__=='__main__':
    tests()
    if len(sys.argv)>1:run(sys.argv[1],sys.argv[2:6],sys.argv[6])
