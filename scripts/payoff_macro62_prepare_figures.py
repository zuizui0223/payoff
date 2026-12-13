#!/usr/bin/env python3
"""Verified, aggregate-only figure input preparation for PAYOFF-B Dec13."""
import csv, hashlib, io, json, sys, zipfile
from collections import defaultdict
from datetime import datetime
from fractions import Fraction as F
from pathlib import Path
from statistics import mean, median

PINS = {
 'payoff_macro51_region_results.json':'3451babf6146efd9eb5a44af1dcb9dff5ac9b85868766ae867e57edc04c1b1e5',
 'payoff_macro53_results.json':'73f6daf3e7c36095a05c0b302787490f9332ded0ed9682f08034af5f28ddaf47',
 'payoff_macro56_results.json':'4a3771fd424cc5c893c9f1852a70e9380f3b22b0fa402cee238e4aecb851411d',
 'payoff_macro60_results.json':'305f1e5bd89b248774d4a990d9f372533f813324cdde88bbdee82431ee1b2e0d',
 'payoff_wigeon_original_reconstruction.zip':'d61afae4a4dcf62f0947c5ec49684aeb4cebad18fabde9b8eb74035fe4326388',
 'macro58_reference.zip':'0a1ea0caaa008c535bd9b4e782144d0bad3e0a9beb6e415a3f061e9e02514f14',
 'macro59-control-reduced.zip':'c6a1c08430da2fb42d9af5be2c7394b85016bc66a5598f1b74cf62f7b0823fa1',
 'macro59-delayed1-reduced.zip':'26c0ff6471b9f1f62d48f0ccbc22a5c8eaaff0793218dfd21e1aa9c2818f79c9',
 'macro59-delayed2.zip':'6f4a2575eaece8d87da3f81b823eb0eeb28748603cda6a6feec5070a3de2ec08',
 'macro59-delayed3-reduced.zip':'f4e73c44972215ee30b386b15503a5ee73aa88bfe41d396a039f1469ded875e1'}
DAY=86400*10**9

def need(b,s):
    if not b: raise ValueError(s)
def rows(z,name):return list(csv.DictReader(io.StringIO(z.read(name).decode('utf-8-sig'))))
def ns(s):return int(datetime.fromisoformat(s+'T00:00:00+00:00').timestamp())*10**9
def main(root,out):
    root=Path(root);out=Path(out)
    for name,h in PINS.items():
        b=(root/name).read_bytes();need(hashlib.sha256(b).hexdigest()==h,name+' digest')
        if name.endswith('.zip'):
            with zipfile.ZipFile(io.BytesIO(b)) as z:need(z.testzip() is None,name+' CRC')
    j=lambda m:json.loads((root/f'payoff_macro{m}_results.json').read_text())
    a=json.loads((root/'payoff_macro51_region_results.json').read_text());b=j(53);c=j(56);d=j(60)
    x=list(map(F,a['center']));rad=F(a['radius']);slacks=[]
    for z in a['certificates']:
        coeff=z['coefficients'];g=(F(coeff[0])+sum(F(k)*v for k,v in zip(coeff[1:],x)))/3200;norm=F(sum(abs(k) for k in coeff[1:]),3200)
        need(g==F(z['center_slack']) and norm==F(z['l1_slope']),'certificate center/norm');sl=g-rad*norm;need(sl==F(z['box_min_slack']) and sl>0,'strict box');slacks.append(sl)
    need(len(slacks)==721 and min(slacks)==F(1,200),'certificate total')
    w={k:{m:[float(F(t)) for t in v[m]] if m in ('mse','loss') else float(F(v[m])) for m in ('mse','loss','total','opt','mode_regret','schedule_regret')} for k,v in a['center_metrics'].items()}
    need(F(-11,10)+F(18,100)*(x[4]+x[5])+F(1,2)*(x[0]+x[1])==F(206,100),'movement loss contrast')
    fee=[]
    for tag,z in sorted(b['summary'].items()):
        need(z['n']==729 and z['zero']==0 and z['any']==z['eventual']==6 and z['any_no_fee']==6,'fee census')
        qd,qw=map(int,tag.split('-'));t=[F(r[1],b['fee_unit']) for r in z['original']];center=next(r for r in b['primary'] if r['costs']==[26,300,25,400,50,800] and r['q2']==[qd,qw]);need(center['good']==center['good_no_fee'],'center sensitivity');v=F(center['eventual'],b['fee_unit']);fee.append(dict(qd=qd/20,qw=qw/20,low=float(min(t)),high=float(max(t)),center=float(v)))
        if qw<20:need(v==F(9,4)*F(qd,20)-F(353,200),'fee threshold')
    # Repeat the exact observed staging-envelope calculation independently.
    with zipfile.ZipFile(root/'payoff_wigeon_original_reconstruction.zip') as z:
        stages=rows(z,'stage3_wigeon_staging_sites.csv')
    g=defaultdict(list)
    for r in stages:
        u=datetime.fromisoformat(r['arrival']);v=datetime.fromisoformat(r['last_loc']);need(u.utcoffset().total_seconds()==v.utcoffset().total_seconds()==0,'UTC');g[r['individual_id'],int(r['year'])].append((int(r['segment']),int(u.timestamp()),int(v.timestamp())))
    need(len(stages)==256 and len(g)==32 and len({k[0] for k in g})==28,'staging support')
    budgets=[]
    for f in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
        vals=[]
        for r in g.values():
            r=sorted(r);need(all(j==i+1 and b<=cc for (i,aa,b),(j,cc,dd) in zip(r,r[1:])),'stage order')
            t=r[0][1]+f*(r[-1][1]-r[0][1]);rem=[max(F(0),b-max(aa,t)) for _,aa,b in r[:-1]]
            vals.append([sum(rem)/86400,sum(max(F(0),v-86400) for v in rem)/86400,sum(rem)/172800])
        budgets.append(dict(f=float(f),median=[float(median(v)) for v in zip(*vals)],ge7=[sum(v[i]>=7 for v in vals) for i in range(3)]))
    need(budgets[3]['ge7']==[19,15,4],'75% staging budget')
    alignment=[]
    for weight in ('pair_equal','bird_equal'):
        for surf in ('power','era5'):
            v=c[weight];S,G,I=[v[k+'_'+surf] for k in ('IS','IG','I')];need(abs(S+G-I)<1e-9,'alignment partition');alignment.append(dict(weight=weight,surface=surf,staging=S,interstage=G,total=I))
    # Independent first-fix aggregation directly from previously reduced tables.
    roster={};gps=defaultdict(list)
    with zipfile.ZipFile(root/'macro58_reference.zip') as z:
        for group in ('control','delayed'):
            for i,r in enumerate(x for x in rows(z,group+'_reference.csv') if any(x.values())):roster[group,i]=int(r['deploy-on-date'][:4])
    for name in PINS:
        if not name.startswith('macro59-'):continue
        group='control' if 'control' in name else 'delayed'
        with zipfile.ZipFile(root/name) as z:
            for r in rows(z,'daily.csv'):gps[group,int(r['bird_ordinal'])].append(r)
    need(set(roster)==set(gps) and len(roster)==59,'roster coverage')
    passage={};reach=[];thresholds=(47.5,44,40,35,30)
    for group in ('control','delayed'):
        v=[]
        for k,y in roster.items():
            if k[0]!=group:continue
            rr=[r for r in gps[k] if r['date']<=f'{y}-10-31'];tt=[min((int(r[f'{h}_first_ns']) for r in rr if r[f'{h}_first_ns']),default=None) for h in ('north','band','south')]
            if None not in tt and tt[0]<tt[1]<tt[2]:v.append((F(tt[1]-ns(f'{y}-07-01'),DAY),F(tt[2]-ns(f'{y}-07-01'),DAY),F(tt[2]-tt[1],DAY)))
        passage[group]={'n':len(v),'entry':float(mean(r[0] for r in v)),'exit':float(mean(r[1] for r in v)),'duration':float(mean(r[2] for r in v))};need(mean(r[1] for r in v)==mean(r[0] for r in v)+mean(r[2] for r in v),'passage identity')
    need([passage[g]['n'] for g in ('control','delayed')]==[17,15],'passage counts')
    for cell in d['cells']:
        month,day=map(int,cell['deadline'].split('-'));h=cell['threshold'];counts={}
        for group in ('control','delayed'):
            counts[group]=sum(any(r['date']<=f'{y+(month==1)}-{month:02}-{day:02}' and float(r['lat_min'])<h for r in gps[k]) for k,y in roster.items() if k[0]==group)
            need(counts[group]==cell['groups']['all'][group]['hit'],'reach replay')
        if h==44:reach.append(dict(deadline=cell['deadline'],**counts))
    primary=next(v for v in d['cells'] if v['deadline']=='10-31' and v['threshold']==44)['contrasts']['all']
    need(abs(primary['observed']-float(F(15,40)-F(17,19)))<1e-14,'observed contrast');need(primary['additional_delayed_hits_to_erase']==21,'tipping count')
    out_data=dict(witness=w,fee=fee,budgets=budgets,alignment=alignment,passage=passage,reach=reach,bounds=dict(observed=primary['observed'],unrestricted=primary['bounds']['unrestricted'],conditional=primary['bounds']['1']),verification=dict(input_hashes=PINS,affine_inequalities=len(slacks),minimum_slack=str(min(slacks)),fee_mappings=len(fee),staging_chains=32,staging_checkpoints=160,independent_reach_counts=60))
    out.write_text(json.dumps(out_data,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print('PASS',json.dumps(out_data['verification'],sort_keys=True));print('passage',passage);print('fee',fee)
if __name__=='__main__':main(*sys.argv[1:])
