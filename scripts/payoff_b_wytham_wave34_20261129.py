"""Wave34: clutch-associated accounting and strictly past-only stage prediction."""
import argparse, hashlib, importlib.util, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
SHA='62e18523effad32972992e01e74a56b0f3ace611d285eab796b7f075a71a4dc2'
MODELS=['constant','clutch_offset','context','prelay','postlay','observed']
BASE=['year','lay','adult','C']

def load(path,prior):
    spec=importlib.util.spec_from_file_location('wave33',prior)
    w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
    a,h,audit=w.load(path)
    with zipfile.ZipFile(path) as z:c=pd.read_csv(z.open('clim_data.csv'))
    c['date']=pd.to_datetime(c.Date,format='%d/%m/%Y');c=c.set_index('date');temp=(c['min']+c['max'])/2
    h=h.assign(lay=h.April_lay_date-1,hatch=h.April_hatch_date-1,C=h.Clutch_size-1,adult=(h.age_group=='ad').astype(int))
    h['D']=h.hatch-h.lay;h['U']=h.D-h.C
    assert h.D.min()>=9 and np.isfinite(h[['D','C','U']]).all().all()
    dates=pd.to_datetime(h.year.astype(str)+'-04-01')+pd.to_timedelta(h.lay,unit='D')
    for name,offsets in [('pre',range(-7,0)),('post',range(0,7))]:
        vals=np.array([temp.reindex(dates+pd.to_timedelta(d,unit='D')).to_numpy() for d in offsets])
        assert np.isfinite(vals).all(),'HOLD missing temperature coverage'
        h[name]=vals.mean(axis=0)
    return a,h,audit

def fit_predict(tr,te,cols):
    # Equal training weight per year, with normalization estimated exclusively on training rows.
    w=1/tr.groupby('year').year.transform('size').to_numpy(float);w/=w.sum()
    X=tr[cols].to_numpy(float);mu=np.sum(w[:,None]*X,axis=0);sd=np.sqrt(np.sum(w[:,None]*(X-mu)**2,axis=0));assert np.all(sd>1e-10)
    Z=np.c_[np.ones(len(X)),(X-mu)/sd];sw=np.sqrt(w);b,_,rank,_=np.linalg.lstsq(Z*sw[:,None],tr.U.to_numpy()*sw,rcond=None);assert rank==len(b)
    return np.c_[np.ones(len(te)),(te[cols].to_numpy(float)-mu)/sd]@b

def one(te,H,L,Cref,pred):
    if not len(te):return None
    C=te.C.to_numpy();D=te.D.to_numpy();e=te.lay.to_numpy()+L+10-H
    c=C-Cref;u=te.U.to_numpy()-(L-Cref);e1=e+c+u
    a=2*e*c+c*c+c*u;b=2*e*u+u*u+c*u;change=e1*e1-e*e
    assert np.max(abs(a+b-change))<1e-8 and np.max(abs(c+u-(D-L)))<1e-10
    out={'n':len(te),'account':dict(clutch=float(a.mean()),residual=float(b.mean()),total=float(change.mean()),mean_c=float(c.mean()),mean_u=float(u.mean()),mean_cu=float((c*u).mean())), 'models':{}}
    for k,v in zip(MODELS,pred):
        v=np.broadcast_to(v,D.shape);err=te.lay.to_numpy()+v+10-H
        out['models'][k]=dict(duration_mse=float(np.mean((D-v)**2)),mismatch_mse=float(np.mean(err**2)),mean_duration=float(v.mean()),mean_adjustment=float(np.mean(v-L)))
    return out

def run(a,h,w33):
    rows=[]
    for row in w33['main']['rows']:
        y=row['year'];H=row['H'];tr=h[h.year<y];te=h[h.year==y];L=float(tr.groupby('year').D.median().median());Cref=float(tr.groupby('year').C.median().median());assert L==row['lag']
        D=te.D.to_numpy();C=te.C.to_numpy();pred=[np.full(len(te),L),C+L-Cref]
        for cols in (BASE,BASE+['pre'],BASE+['pre','post']):pred.append(C+fit_predict(tr,te,cols))
        pred.append(D)
        sub=(te.lay>-17)&(te.lay<=14)&(te.hatch>14)&(H>14) # March15 relative April1 = -17
        allr=one(te,H,L,Cref,pred);rr=one(te[sub],H,L,Cref,[x[sub] for x in pred]);
        assert len(te)==row['nPaired'] and int(sub.sum())==row['nAtRisk']
        assert abs(allr['account']['total']-row['allPairedStage']['deltaMSE'])<1e-9
        if rr:assert abs(rr['account']['total']-row['stage']['deltaMSE'])<1e-9
        rows.append(dict(year=y,H=H,lag=L,clutch_reference=Cref,nTrain=len(tr),lastTrainYear=int(tr.year.max()),all=allr,restricted=rr))
    return rows

def summarize(rows,subset,draws):
    rr=[r[subset] for r in rows];valid=[r for r in rr if r is not None]
    def est(v):
        v=np.array(v,float);mean=float(np.nanmean(v));bs=np.nanmean(v[draws],axis=1);return dict(estimate=mean,block95=np.nanquantile(bs,[.025,.975]).tolist(),positive_years=int(np.sum(v>0)),negative_years=int(np.sum(v<0)))
    vec=lambda fn:[fn(r) if r is not None else np.nan for r in rr]
    ac={k:est(vec(lambda r:r['account'][k])) for k in valid[0]['account']}
    ms={k:{m:est(vec(lambda r:r['models'][k][m])) for m in ('duration_mse','mismatch_mse','mean_adjustment')} for k in MODELS}
    contrasts={}
    for old,new in zip(MODELS[:-1],MODELS[1:]):
        contrasts[old+'->'+new]={m:est(vec(lambda r:r['models'][new][m]-r['models'][old][m])) for m in ('duration_mse','mismatch_mse')}
    return dict(n_years=len(valid),n_broods=sum(r['n'] for r in valid),account=ac,models=ms,contrasts=contrasts)

def main():
    p=argparse.ArgumentParser();p.add_argument('zip',type=Path);p.add_argument('--prior-script',type=Path,required=True);p.add_argument('--prior-result',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    annual,h,audit=load(a.zip,a.prior_script);w33=json.loads(a.prior_result.read_text());assert w33['audit']['archive_sha256']==SHA
    rows=run(annual,h,w33);assert len(rows)==30
    rng=np.random.default_rng(20261129);starts=rng.integers(0,30,(10000,6));draws=((starts[...,None]+np.arange(5))%30).reshape(10000,30)
    out=dict(status='ORIGINAL_DATA_EXPLORATORY',source_sha256=SHA,design_commit='3ba061ca3dc85769d28c0234e2e244161dfea5d3',strict_eligibility='HOLD',direct_wave31='NOT_IDENTIFIED',prior_result_sha256=hashlib.sha256(a.prior_result.read_bytes()).hexdigest(),rows=rows,all=summarize(rows,'all',draws),restricted=summarize(rows,'restricted',draws))
    a.out.write_text(json.dumps(out,indent=2)+'\n');
    for s in ['all','restricted']:
        z=out[s];print(s,z['n_years'],z['n_broods']);print('account',json.dumps(z['account']));print('model scores',[(k,round(v['duration_mse']['estimate'],6),round(v['mismatch_mse']['estimate'],6)) for k,v in z['models'].items()]);print('contrasts',json.dumps(z['contrasts']))
if __name__=='__main__':main()
