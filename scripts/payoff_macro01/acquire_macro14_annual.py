"""Macro14: fixed fourth spatial holdout, annual labels from previously audited LC strips."""
import argparse,json,sys,zipfile,hashlib
from pathlib import Path
import numpy as np
import acquire_macro08_targets as m
import acquire_macro09_targets as a
import acquire_macro11_landcover as lc
D=Path('data/payoff_macro14_fourth_annual_design_20261205.json')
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

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--target',type=int,required=True);ap.add_argument('--batch',type=int,choices=range(3),required=True);ap.add_argument('--baseline',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--boundary',type=Path);ap.add_argument('--baseline-only',action='store_true');args=ap.parse_args()
    d=json.loads(D.read_text());r=json.loads(BASELINE.read_text())
    need(d['baseline_eligible_ids']==r['eligible_ids'] and d['tranche']==r['eligible_ids'][14:26] and d['offset']==14,'fixed tranche')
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
    print('MACRO14_FOURTH_BATCH='+json.dumps({k:v for k,v in result.items() if k!='requests'}),flush=True)
    if source.refused:sys.exit(2)
if __name__=='__main__':main()
