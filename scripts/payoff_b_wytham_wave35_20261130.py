"""Wave35: exploratory count prediction on original resource-matched Wytham broods."""
import argparse, hashlib, importlib.util, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.special import xlogy
SHA='62e18523effad32972992e01e74a56b0f3ace611d285eab796b7f075a71a4dc2'
CAL=['year','adult','Clutch_size','num_neighbors','lay','lay2','hatch','hatch2','H','H2']
THERM=CAL+['early','late','h0','h10']
MODELS={'calendar':CAL,'calendar_mismatch':CAL+['m2'],'thermal':THERM,'thermal_mismatch':THERM+['m2']}
OUTCOMES=['Num_fledglings','recr']

def load(path,prior):
    spec=importlib.util.spec_from_file_location('wave33',prior)
    w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
    a,h,audit=w.load(path)
    with zipfile.ZipFile(path) as z:
        j=pd.read_csv(z.open('join_data6.csv'),dtype={'Mother':str,'box':str})
        m=pd.read_csv(z.open('match.csv'),dtype={'Mother':str,'box':str})
        c=pd.read_csv(z.open('clim_data.csv'))
    keys=['year','box','Mother']
    d=j.merge(h,on=keys,validate='one_to_one',suffixes=('','_h'))
    assert len(d)==10421 and (d.Clutch_size==d.Clutch_size_h).all() and (d.ld==d.April_lay_date+90).all()
    d=d.merge(a,on='year',validate='many_to_one')
    assert len(d)==8801 and d.year.nunique()==45 and len(d.merge(m[keys],on=keys,validate='one_to_one'))==8801
    d=d.assign(lay=d.April_lay_date-1,hatch=d.April_hatch_date-1,H=d.raw_H-1,adult=(d.age_group=='ad').astype(int))
    assert set(d.age_group)=={'ad','juv'}
    d=d.assign(lay2=d.lay**2,hatch2=d.hatch**2,H2=d.H**2,m2=(d.hatch+10-d.H)**2)
    c['date']=pd.to_datetime(c.Date,format='%d/%m/%Y');c=c.set_index('date');temp=(c['min']+c['max'])/2
    dates=pd.to_datetime(d.year.astype(str)+'-04-01')+pd.to_timedelta(d.hatch,unit='D')
    for name,start in [('h0',0),('h10',10)]:
        vals=np.array([temp.reindex(dates+pd.to_timedelta(k,unit='D')).to_numpy() for k in range(start,start+10)])
        assert np.isfinite(vals).all();d[name]=vals.mean(axis=0)
    assert np.isfinite(d[THERM+['m2']+OUTCOMES]).all().all()
    assert (d[OUTCOMES]>=0).all().all() and (d[OUTCOMES]%1==0).all().all()
    assert (d.Num_fledglings<=d.Clutch_size).all() and (d.recr>d.Num_fledglings).sum()==9
    audit.update(fitness_matched_hatch=10421,fitness_matched_target=len(d),target_years=d.year.nunique(),inconsistent_recr=int((d.recr>d.Num_fledglings).sum()),fledgling_zeros=int((d.Num_fledglings==0).sum()),recruit_zeros=int((d.recr==0).sum()),mothers=d.Mother.nunique(),boxes=d.box.nunique(),matched_year_counts={str(k):int(v) for k,v in d.groupby('year').size().items()})
    return d.sort_values('year'),audit

def design(tr,te,cols,w):
    x=tr[cols].to_numpy(float);mu=np.average(x,axis=0,weights=w);sd=np.sqrt(np.average((x-mu)**2,axis=0,weights=w));assert (sd>1e-10).all()
    X=np.c_[np.ones(len(tr)),(x-mu)/sd];Z=np.c_[np.ones(len(te)),(te[cols].to_numpy(float)-mu)/sd]
    assert np.linalg.matrix_rank(X)==X.shape[1]
    return X,Z,sd

def scores(y,p):
    assert np.isfinite(p).all() and (p>0).all()
    return dict(deviance=float(np.mean(2*(xlogy(y,y/p)-y+p))),mse=float(np.mean((y-p)**2)),mean_prediction=float(p.mean()))

def rolling(d):
    rows=[]
    for year in sorted(d.year.unique()):
        tr=d[d.year<year];te=d[d.year==year]
        if tr.year.nunique()<15:continue
        w=1/tr.groupby('year').year.transform('size').to_numpy(float);w=w/w.mean()
        row=dict(year=int(year),n=len(te),n_train=len(tr),train_years=int(tr.year.nunique()),last_train_year=int(tr.year.max()),outcomes={})
        for yname in OUTCOMES:
            y=te[yname].to_numpy(float);yy=tr[yname].to_numpy(float);out={'observed_mean':float(y.mean()),'models':{}}
            for name,cols in MODELS.items():
                X,Z,sd=design(tr,te,cols,w)
                fit=sm.GLM(yy,X,family=sm.families.Poisson(),freq_weights=w).fit(maxiter=100,tol=1e-9)
                assert fit.converged and np.isfinite(fit.params).all()
                p=fit.predict(Z);s=scores(y,p)
                if cols[-1]=='m2':s['beta_per100_days2']=float(fit.params[-1]*100/sd[-1])
                out['models'][name]=s
            row['outcomes'][yname]=out
        rows.append(row)
    return rows

def fe(d,yname):
    cols=[x for x in THERM if x not in ('year','H','H2','early','late')]+['m2']
    x=d[cols].to_numpy(float);mu=x.mean(axis=0);sd=x.std(axis=0)
    yr=pd.get_dummies(d.year,drop_first=True,dtype=float).to_numpy()
    X=np.c_[np.ones(len(x)),(x-mu)/sd,yr];assert np.linalg.matrix_rank(X)==X.shape[1]
    fit=sm.GLM(d[yname].to_numpy(float),X,family=sm.families.Poisson()).fit(maxiter=100,tol=1e-9,cov_type='cluster',cov_kwds={'groups':d.year.to_numpy()})
    assert fit.converged and np.isfinite(fit.params).all()
    i=len(cols);b=float(fit.params[i]*100/sd[-1]);se=float(fit.bse[i]*100/sd[-1]);ci=[b-1.96*se,b+1.96*se]
    return dict(n=len(d),clusters=int(d.year.nunique()),beta_per100_days2=b,se=se,ci=ci,rate_ratio=float(np.exp(b)),rr_ci=np.exp(ci).tolist())

def summary(rows,yname,last):
    r=[x for x in rows if x['year']<=last];n=len(r);rng=np.random.default_rng(20261130)
    starts=rng.integers(0,n,(10000,int(np.ceil(n/5))));ix=((starts[...,None]+np.arange(5))%n).reshape(10000,-1)[:,:n]
    out=dict(years=[r[0]['year'],r[-1]['year']],n_years=n,n_broods=sum(x['n'] for x in r),models={},contrasts={})
    for name in MODELS:
        out['models'][name]={k:float(np.mean([x['outcomes'][yname]['models'][name][k] for x in r])) for k in ('deviance','mse')}
    for base,extra in [('calendar','calendar_mismatch'),('thermal','thermal_mismatch')]:
        rr={}
        for metric in ('deviance','mse'):
            v=np.array([x['outcomes'][yname]['models'][base][metric]-x['outcomes'][yname]['models'][extra][metric] for x in r]);gain=float(v.mean());rr[metric]=dict(gain=gain,relative_gain=gain/out['models'][base][metric],block95=np.quantile(v[ix].mean(axis=1),[.025,.975]).tolist(),improved_years=int((v>0).sum()))
        b=np.array([x['outcomes'][yname]['models'][extra]['beta_per100_days2'] for x in r]);rr['fold_beta']=dict(min=float(b.min()),max=float(b.max()),median=float(np.median(b)),negative_years=int((b<0).sum()))
        out['contrasts'][base]=rr
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('zip',type=Path);p.add_argument('--prior-script',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    d,audit=load(a.zip,a.prior_script);out=dict(status='ORIGINAL_DATA_EXPLORATORY',design_commit='b1b07991405e0114e1d2b5ce72fa049e12626b5c',audit=audit,direct_wave31='NOT_IDENTIFIED',strict_eligibility='HOLD',analyses={})
    for label,dd in [('reported',d),('exclude_recr_gt_fledglings',d[d.recr<=d.Num_fledglings])]:
        rows=rolling(dd);assert len(rows)==30 and all(x['last_train_year']<x['year'] for x in rows)
        summ={y:{str(last):summary(rows,y,last) for last in (2020,2023)} for y in OUTCOMES}
        assoc={y:{str(last):fe(dd[dd.year<=last],y) for last in (2020,2023)} for y in OUTCOMES}
        out['analyses'][label]=dict(rows=rows,summary=summ,year_FE=assoc)
        print(label,json.dumps({'summary':summ,'year_FE':assoc}),flush=True)
    a.out.write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
