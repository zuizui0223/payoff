"""Macro20: final fixed spatial holdout, annual labels from previously audited LC strips."""
import argparse,json,sys,zipfile,hashlib
from pathlib import Path
import numpy as np
import acquire_macro08_targets as m
import acquire_macro09_targets as a
import acquire_macro11_landcover as lc
D=Path('data/payoff_macro20_final_annual_design_20261206.json')
BASELINE=Path('data/payoff_macro11_landcover_boundary_amendment_20261205.json')
def need(ok,msg):a.need(ok,msg)
def sha(b):return hashlib.sha256(b).hexdigest()

def interior(w,g):
    """Choose fixed native center corresponding to original nominal index."""
    x,y=m.TO_NATIVE.transform(w['lon'],w['lat']);i,j=m.idx(g,np.asarray(x),np.asarray(y))
    i,j=int(i),int(j);xx=g[0]+(j+.5)*g[2];yy=g[1]+(g[3]-i-.5)*g[2]
    need(m.tile(xx,yy)==w['tile'],'native interior tile changed')
    lon,lat=m.LL.transform(xx,yy);u,v=m.TO_NATIVE.transform(round(lon,9),round(lat,9));ii,jj=m.idx(g,np.asarray(u),np.asarray(v))
    need(int(ii)==i and int(jj)==j,'native center round trip')
    return dict(tile=w['tile'],lon=lon,lat=lat),i,j

def amended_lc(c,plan,files,amend,d,boundary_path):
    """Exact original baseline replay with independently authenticated adjacent witnesses."""
    need(boundary_path is not None and sha(boundary_path.read_bytes())==d['boundary_sha256'],'boundary ZIP hash')
    with zipfile.ZipFile(boundary_path) as z:
        need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'boundary archive CRC');bf={n:z.read(n) for n in z.namelist()}
    br=json.loads(bf['receipt.json']);need(br['match_count']==4,'boundary receipt')
    for rr in br['requests']:
        raw=bf[rr['name']+'.csv'];need(rr['status']=='RECEIVED' and rr['http_status']==200 and len(raw)==rr['bytes'] and sha(raw)==rr['sha256'],'boundary member digest')
    bp=json.loads(Path('data/payoff_macro12_boundary_probe_design_20261205.json').read_text())['points']
    sx,sy,parts=m.geometry(c);need(parts==plan['parts'],'original strip geometry')
    shifts=[(0,0),(-.1,-.1),(-.1,.1),(.1,-.1),(.1,.1)]
    masks=[np.empty((200,200),np.int64) for _ in shifts];filled=np.zeros(200,bool);replacement_count=0
    for j,p in enumerate(parts):
        pre=c['cell_id']+f'_p{j}';raw=json.loads(files[pre+'_lc.json']);rr=raw['subset'][0];g=a.geom(raw);ar=a.array(rr,g);need(rr['band']=='LC_Type1' and rr['modis_date']=='A2001001','baseline identity')
        need(abs(float(raw['latitude'])-p['lat'])<1e-6 and abs(float(raw['longitude'])-p['lon'])<1e-6,'baseline coordinate')
        seen=False
        for w in p['witnesses']:
            ww,i,k=interior(w,g);proc,v=m.witness(files[pre+'_'+w['tile']+'_MCD12Q1.csv'],'MCD12Q1',2001,w['tile'])['LC_Type1']
            if int(ar[i,k])!=v:
                need(j==0 and int(i)==62 and int(k)==179 and c['cell_id']==d['amended_boundary_target'] and w['tile']=='h23v02' and replacement_count==0,'unexpected baseline point failure')
                need(int(ar[i,k])==amend['original_area_class'] and v==amend['original_point_class'] and int(ar[i,k+1])==v,'original boundary pattern')
                for bi in [2,3]:
                    x=bp[bi];need(x['cell']==c['cell_id'] and x['part']==j and x['tile']==w['tile'],'boundary plan identity')
                    pp,pv=m.witness(bf[f'point_{bi}.csv'],'MCD12Q1',2001,w['tile'])['LC_Type1']
                    xx,yy=m.TO_NATIVE.transform(x['lon'],x['lat']);ii,jj=m.idx(g,np.asarray(xx),np.asarray(yy));need(int(ii)==i and int(jj)==k+(bi-2) and int(ar[ii,jj])==pv==x['class'] and pp==proc==x['proc'],'adjacent interior witness')
                replacement_count+=1
            if rr['tile']==w['tile']:
                need(proc==rr['proc_date'],'baseline production');seen=True
        need(seen,'baseline center witness')
        lo,hi=p['row0'],p['row1'];need(not filled[lo:hi].any(),'duplicate sample row')
        for z,(dx,dy) in zip(masks,shifts):
            ii,jj=m.idx(g,sx[lo:hi],sy[lo:hi],dx,dy);z[lo:hi]=ar[ii,jj]
        filled[lo:hi]=True
    need(filled.all() and replacement_count==1,'amendment scope')
    counts=[int(((z>=1)&(z<=11)).sum()) for z in masks]
    need(counts==amend['corner_natural_samples'] and int(((masks[0]>=1)&(masks[0]<=17)).sum())==amend['classified_samples'],'amended baseline mask differs')
    return dict(natural_samples=counts[0],baseline_eligible=counts[0]>=20000)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--target',type=int,required=True);ap.add_argument('--batch',type=int,choices=range(3),required=True);ap.add_argument('--baseline',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--boundary',type=Path);ap.add_argument('--baseline-only',action='store_true');args=ap.parse_args()
    d=json.loads(D.read_text());r=json.loads(BASELINE.read_text())
    need(d['baseline_eligible_ids']==r['eligible_ids'] and d['tranche']==r['eligible_ids'][38:50] and d['offset']==38,'fixed tranche')
    cid=d['tranche'][args.target];target=d['targets'][args.target];need(target['cell_id']==cid and target['index']==args.target,'fixed target index');y0,y1=d['year_batches'][args.batch]
    need(sha(args.baseline.read_bytes())==target['archive_sha256'],'baseline archive hash')
    with zipfile.ZipFile(args.baseline) as z:
        need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'baseline CRC');files={n:z.read(n) for n in z.namelist()}
    rec=json.loads(files['receipt.json'])
    for e in rec['requests']:
        if e['status']=='RECEIVED':
            key=e['name']+('.csv' if e['accept']=='text/csv' else '.json');need(sha(files[key])==e['sha256'],'baseline member hash')
    prior=next(x for x in rec['targets'] if x['cell_id']==cid)
    _,cells,_=lc.read_design();c=cells[cid];plan=next(p for p in json.loads(files['plans.json']) if p['cell_id']==cid)
    if cid==d['amended_boundary_target']:
        amend=next(x for x in r['amended_rows'] if x['cell_id']==cid)
        replay=amended_lc(c,plan,files,amend,d,args.boundary);prior=amend
    else:
        replay=lc.reconstruct(c,plan,lambda k:files[k]);need(json.dumps(replay,sort_keys=True)==json.dumps(prior,sort_keys=True),'baseline replay')
    need(replay['baseline_eligible'] and replay['natural_samples']==target['natural_samples'],'frozen baseline count')
    sx,sy,parts=m.geometry(c);need(parts==plan['parts'],'fixed native plan')
    if args.baseline_only:
        for j,p in enumerate(parts):
            g=a.geom(json.loads(files[cid+f'_p{j}_lc.json']))
            for w in p['witnesses']:interior(w,g)
        print('BASELINE_ONLY_PASS',cid,replay['natural_samples']);return
    args.out.mkdir(exist_ok=False);source=a.Source(args.out);lca=np.empty((200,200),np.int64)
    years=range(y0,y1+1);vals={y:{k:np.empty((200,200),np.int64) for k in a.BANDS} for y in years};filled={y:np.zeros(200,bool) for y in years};fail={};checks=0
    for j,p in enumerate(parts):
        pre=cid+f'_p{j}';old=json.loads(files[pre+'_lc.json']);g=a.geom(old);l=a.array(old['subset'][0],g);lo,hi=p['row0'],p['row1'];i,k=m.idx(g,sx[lo:hi],sy[lo:hi]);lca[lo:hi]=l[i,k]
        try:
            out={}
            for key,band in a.BANDS.items():
                z=json.loads(source.get(pre+f'_{key}_{y0}_{y1}',y0,y1,p['lat'],p['lon'],p['hh'],p['hw'],band))
                need(a.geom(z)==g and abs(float(z['latitude'])-round(p['lat'],9))<1e-6 and abs(float(z['longitude'])-round(p['lon'],9))<1e-6,'native geometry changed')
                rows={}
                for rr in z['subset']:
                    yy=int(rr['modis_date'][1:5]);need(y0<=yy<=y1 and rr['modis_date']==f'A{yy}001' and rr['band']==band and yy not in rows,'annual record identity');rows[yy]=(rr,a.array(rr,g))
                out[key]=rows
            ws=[]
            for original_w in p['witnesses']:
                w,_,_=interior(original_w,g)
                z=a.yearly_witness(source.get(pre+f"_{w['tile']}_point_{y0}_{y1}",y0,y1,w['lat'],w['lon'],0,0,point=True),w['tile'],y0,y1);xx,yy=m.TO_NATIVE.transform(w['lon'],w['lat']);pi,pj=m.idx(g,np.array(xx),np.array(yy));ws.append((w['tile'],z,pi,pj))
            for y in years:
                try:
                    arr={}
                    for key,band in a.BANDS.items():
                        rr,aa=out[key][y];seen=False
                        for tile,z,pi,pj in ws:
                            proc,v=z[y][band];need(int(aa[pi,pj])==v,'point/area mismatch');checks+=1
                            if tile==rr['tile']:
                                need(proc==rr['proc_date'],'point production mismatch');seen=True
                        need(seen,'center tile witness missing');arr[key]=aa
                    for key,aa in arr.items():vals[y][key][lo:hi]=aa[i,k]
                    filled[y][lo:hi]=True
                except Exception as ex:fail.setdefault(y,[]).append(str(ex)[:200])
        except Exception as ex:
            for y in years:fail.setdefault(y,[]).append(str(ex)[:200])
            if source.refused:break
    rows=[]
    for y in years:
        if filled[y].all():
            z=a.summary(lca,vals[y],y);need(z['natural_samples']==prior['natural_samples'],'baseline LC count')
            rows.append(dict(cell_id=cid,year=y,status='RECONSTRUCTED',**z))
        else:rows.append(dict(cell_id=cid,year=y,status='HOLD_SOURCE_OR_VALIDATION',reason='; '.join(fail.get(y,['incomplete strips']))[:500],target_eligible=False,H_doy=None))
    result=dict(status='HOLDOUT_ANNUAL_LABELS_ONLY',target=cid,batch=args.batch,design_sha256=sha(D.read_bytes()),baseline_sha256=target['archive_sha256'],rows=rows,witness_checks=checks,requests=source.entries,request_bytes=source.total,source_refused=source.refused)
    (args.out/'receipt.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print('MACRO20_FINAL_BATCH='+json.dumps({k:v for k,v in result.items() if k!='requests'}),flush=True)
    if source.refused:sys.exit(2)
if __name__=='__main__':main()
