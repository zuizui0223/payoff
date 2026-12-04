"""Macro11: obtain and audit only the fixed 2001 land cover of unseen validation targets."""
import argparse,hashlib,json,re,sys,zipfile
from pathlib import Path
import numpy as np
import acquire_macro08_targets as m
DESIGN=Path('data/payoff_macro11_holdout_landcover_design_20261204.json')
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError('HOLD: '+msg)
def read_design():
    d=json.loads(DESIGN.read_text());ids=d['ids'];need(len(ids)==77 and len(set(ids))==77,'target census')
    cells=[];rows=[]
    for s in ids:
        q=re.fullmatch(r'x([+-][0-9]{3})_y([+-][0-9]{3})',s);need(q is not None,'cell key')
        x,y=map(int,q.groups());cells.append(dict(cell_id=s,ix=x,iy=y))
        rows.append(f"{s},{x//10},{y//10},"+sha((d['rank_salt']+'|'+s).encode())+'\n')
    raw=('target_id,block_x,block_y,rank_hash\n'+''.join(rows)).encode()
    need(sha(raw)==d['target_csv_sha256'],'prior target table hash')
    need([s for g in d['groups'] for s in g['targets']]==ids,'group partition')
    return d,{c['cell_id']:c for c in cells},raw
def plan(group):
    d,c,raw=read_design();g=d['groups'][group];need(g['group']==group,'group id')
    plans=[];n=0
    for s in g['targets']:
        _,_,parts=m.geometry(c[s]);p=dict(cell_id=s,parts=parts)
        n+=sum(1+len(x['witnesses']) for x in parts);plans.append(p)
    need(n==g['planned_requests'] and n<=65,'geometric request count')
    return d,c,raw,plans
def names(target,j,p):
    prefix=target+f'_p{j}'
    return prefix+'_lc',[(prefix+'_'+w['tile']+'_MCD12Q1',w) for w in p['witnesses']]
def collect(source,pl):
    for j,p in enumerate(pl['parts']):
        name,ws=names(pl['cell_id'],j,p)
        source.get(name,'MCD12Q1',2001,p['lat'],p['lon'],p['hh'],p['hw'],'LC_Type1')
        for name,w in ws:source.get(name,'MCD12Q1',2001,w['lat'],w['lon'],0,0,point=True)
def reconstruct(cell,pl,read):
    sx,sy,parts=m.geometry(cell)
    need(parts==pl['parts'],'native strip plan changed')
    shifts=[(0,0),(-.1,-.1),(-.1,.1),(.1,-.1),(.1,.1)]
    arrays=[np.empty((200,200),np.int64) for _ in shifts];filled=np.zeros((200,200),bool);nmatch=0;proof=[]
    for j,p in enumerate(parts):
        name,ws=names(cell['cell_id'],j,p);d=json.loads(read(name+'.json'))
        need(len(d['subset'])==1,'LC subset record count');r=d['subset'][0]
        need(r['band']=='LC_Type1' and r['modis_date']=='A2001001','LC date/band')
        need(abs(float(d['latitude'])-round(p['lat'],9))<1e-6 and abs(float(d['longitude'])-round(p['lon'],9))<1e-6,'response coordinate mismatch')
        g=(float(d['xllcorner']),float(d['yllcorner']),float(d['cellsize']),int(d['nrows']),int(d['ncols']))
        need(abs(g[2]-m.S)<1e-6 and min(g[3:])>0,'native grid size')
        a=np.asarray(r['data']);need(a.size==g[3]*g[4] and np.isfinite(a).all() and (a%1==0).all(),'native array census');a=a.reshape(g[3:]).astype(np.int64)
        seen=False
        for nm,w in ws:
            z=m.witness(read(nm+'.csv'),'MCD12Q1',2001,w['tile'])
            proc,v=z['LC_Type1'];px,py=m.TO_NATIVE.transform(w['lon'],w['lat']);ii,jj=m.idx(g,np.array(px),np.array(py))
            need(int(a[ii,jj])==v,'point/area LC mismatch')
            nmatch+=1
            if w['tile']==r['tile']:
                need(proc==r['proc_date'],'point/area production mismatch');seen=True
        need(seen,'center tile not witnessed')
        lo,hi=p['row0'],p['row1'];need(not filled[lo:hi].any(),'duplicate EASE samples')
        for b,(dx,dy) in zip(arrays,shifts):
            ii,jj=m.idx(g,sx[lo:hi],sy[lo:hi],dx,dy);b[lo:hi]=a[ii,jj]
        filled[lo:hi]=True
        proof.append(dict(part=j,row0=lo,row1=hi,geometry=g,witness_count=len(ws)))
    need(filled.all(),'incomplete fixed sample support')
    b=arrays[0];v,n=np.unique(b,return_counts=True)
    counts=[int(((a>=1)&(a<=11)).sum()) for a in arrays];natural=counts[0]
    return dict(cell_id=cell['cell_id'],status='RECONSTRUCTED',samples=40000,natural_samples=natural,natural_fraction=natural/40000,classified_samples=int(((b>=1)&(b<=17)).sum()),class_counts={str(int(k)):int(c) for k,c in zip(v,n)},baseline_eligible=natural>=20000,corner_natural_samples=counts,corner_eligibility_stable=all((n>=20000)==(natural>=20000) for n in counts),witness_checks=nmatch,parts=proof)
def audit_local(out,rec,plans,cells):
    for q in rec['requests']:
        if q['status']=='RECEIVED':
            p=out/(q['name']+('.csv' if q['accept']=='text/csv' else '.json'))
            need(p.stat().st_size==q['bytes'] and sha(p.read_bytes())==q['sha256'],'source response digest')
    for row,p in zip(rec['targets'],plans):
        need(row['cell_id']==p['cell_id'],'target order')
        if row['status']=='RECONSTRUCTED':
            a=reconstruct(cells[row['cell_id']],p,lambda x:(out/x).read_bytes())
            need(json.dumps(a,sort_keys=True)==json.dumps(row,sort_keys=True),'disk replay differs')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--group',type=int,choices=range(7),required=True);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
    d,c,raw,plans=plan(args.group);args.out.mkdir(exist_ok=False)
    (args.out/'validation_targets.csv').write_bytes(raw)
    (args.out/'plans.json').write_text(json.dumps(plans,indent=2)+'\n')
    source=m.Source(args.out);rows=[];stop=False;failures=0
    for pl in plans:
        cell=pl['cell_id']
        if stop:
            row=dict(cell_id=cell,status='HOLD_NOT_ATTEMPTED_AFTER_SOURCE_STOP')
        else:
            try:
                collect(source,pl);row=reconstruct(c[cell],pl,lambda x:(args.out/x).read_bytes());failures=0
            except Exception as e:
                row=dict(cell_id=cell,status='HOLD_SOURCE_OR_VALIDATION',reason=str(e)[:500]);failures+=1
                stop=source.refused or failures>=3
        rows.append(row)
        print('MACRO11_TARGET='+json.dumps({k:v for k,v in row.items() if k!='parts'},allow_nan=False),flush=True)
    rec=dict(status='BASELINE_LANDCOVER_ONLY',group=args.group,design_sha256=sha(DESIGN.read_bytes()),target_csv_sha256=sha(raw),planned_requests=d['groups'][args.group]['planned_requests'],targets=rows,requests=source.entries,request_bytes=source.nbytes,source_refused=source.refused,stopped=stop)
    (args.out/'receipt.json').write_text(json.dumps(rec,indent=2,allow_nan=False)+'\n')
    audit_local(args.out,rec,plans,c)
    print('MACRO11_GROUP='+json.dumps(dict(group=args.group,reconstructed=sum(x['status']=='RECONSTRUCTED' for x in rows),eligible=sum(x.get('baseline_eligible',False) for x in rows),hold=sum(x['status']!='RECONSTRUCTED' for x in rows),requests=len(source.entries),bytes=source.nbytes,disk_replay='PASS',source_refused=source.refused)),flush=True)
    if stop:sys.exit(2)
if __name__=='__main__':main()
