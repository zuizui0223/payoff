"""Wave36: nested historical stage predictions and conditional residual alignment."""
import argparse, hashlib, importlib.util, json
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
SHA='62e18523effad32972992e01e74a56b0f3ace611d285eab796b7f075a71a4dc2'
DESIGN='8fa36ed398142e5571923dc4153cd777177b1c81'
KEY=['year','box','Mother']
F0=['year','adult','Clutch_size','num_neighbors','lay','lay2','H','H2','early','late','h0','h10','P','P2','PH']
F1=F0+['d','d2','Pd']; F2=F1+['K']
MODELS={'F0':F0,'F1':F1,'F2':F2}

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def stage_predictions(w34,h,post):
    rows=[];audit=[]
    cols=w34.BASE+['pre']+(['post'] if post else [])
    for y in sorted(h.year.unique()):
        tr=h[h.year<y];te=h[h.year==y].copy()
        if tr.year.nunique()<10:continue
        assert tr.year.max()<y
        te['P']=te.lay+te.C+w34.fit_predict(tr,te,cols)
        rows.append(te[KEY+['lay','hatch','C','P']]);audit.append(dict(year=int(y),n=len(te),train_years=int(tr.year.nunique()),last_train_year=int(tr.year.max())))
    p=pd.concat(rows,ignore_index=True);assert not p.duplicated(KEY).any();assert np.isfinite(p.P).all()
    return p,audit

def terms(d):
    d=d.copy();d['d']=d.hatch-d.P;d['E']=d.P+10-d.H
    d['K']=d.E**2-(d.E+d.d)**2
    d=d.assign(P2=d.P**2,PH=d.P*d.H,d2=d.d**2,Pd=d.P*d.d)
    assert np.max(abs(d.K-(-2*d.E*d.d-d.d2)))<1e-9
    assert np.max(abs(d.K-(2*d.H*d.d-2*d.Pd-20*d.d-d.d2)))<1e-9
    return d

def align_year(te):
    E=te.E.to_numpy();d=te.d.to_numpy();K=te.K.to_numpy();cross=-2*np.mean(E*d)
    between=-2*E.mean()*d.mean();within=-2*np.mean((E-E.mean())*(d-d.mean()))
    assert abs(cross-between-within)<1e-9
    out=dict(n=len(te),K=float(K.mean()),expected_mse=float(np.mean(E**2)),actual_mse=float(np.mean((E+d)**2)),positive=float(np.mean(K>1e-9)),negative=float(np.mean(K< -1e-9)),mean_abs_d=float(np.mean(abs(d))),cross=float(cross),between=float(between),within=float(within),residual_square=float(-np.mean(d*d)))
    assert abs(out['K']-cross-out['residual_square'])<1e-9
    for name,mask in [('early',E< -5),('near',(E>=-5)&(E<=5)),('late',E>5)]:
        out[name]=dict(n=int(mask.sum()),K=float(K[mask].mean()),mean_d=float(d[mask].mean()),positive=float(np.mean(K[mask]>1e-9))) if mask.any() else None
    return out

def block(x):
    v=np.asarray(x,float);n=len(v);rng=np.random.default_rng(20261130)
    starts=rng.integers(0,n,(10000,int(np.ceil(n/5))));ix=((starts[...,None]+np.arange(5))%n).reshape(10000,-1)[:,:n]
    return dict(estimate=float(v.mean()),block95=np.quantile(v[ix].mean(axis=1),[.025,.975]).tolist(),positive_years=int((v>0).sum()),negative_years=int((v<0).sum()))

def alignment(d):
    rows=[dict(year=int(y),**align_year(t)) for y,t in d[d.year>=1994].groupby('year')];assert len(rows)==30
    out={k:block([r[k] for r in rows]) for k in ('K','expected_mse','actual_mse','positive','negative','mean_abs_d','cross','between','within','residual_square')}
    out.update(n_years=len(rows),n_broods=sum(r['n'] for r in rows),bins={})
    for name in ('early','near','late'):
        rr=[r[name] for r in rows if r[name] is not None];out['bins'][name]=dict(n_years=len(rr),n_broods=sum(x['n'] for x in rr),K=float(np.mean([x['K'] for x in rr])),mean_d=float(np.mean([x['mean_d'] for x in rr])),positive=float(np.mean([x['positive'] for x in rr])))
    return dict(summary=out,rows=rows)

def rolling(w35,d):
    rows=[]
    for y in sorted(d.year.unique()):
        tr=d[d.year<y];te=d[d.year==y]
        if tr.year.nunique()<15:continue
        assert tr.year.max()<y
        w=1/tr.groupby('year').year.transform('size').to_numpy(float);w=w/w.mean()
        row=dict(year=int(y),n=len(te),train_years=int(tr.year.nunique()),last_train_year=int(tr.year.max()),outcomes={})
        for outcome in w35.OUTCOMES:
            yy=tr[outcome].to_numpy(float);truth=te[outcome].to_numpy(float);out={}
            for name,cols in MODELS.items():
                X,Z,sd=w35.design(tr,te,cols,w);fit=sm.GLM(yy,X,family=sm.families.Poisson(),freq_weights=w).fit(maxiter=100,tol=1e-9)
                assert fit.converged and np.isfinite(fit.params).all()
                out[name]=w35.scores(truth,fit.predict(Z))
                if name=='F2':out[name]['beta_per100_K']=float(fit.params[-1]*100/sd[-1])
            row['outcomes'][outcome]=out
        rows.append(row)
    assert [r['year'] for r in rows]==list(range(2001,2024))
    return rows

def summarize(rows,outcome,last):
    r=[x for x in rows if x['year']<=last];out=dict(n_years=len(r),years=[r[0]['year'],r[-1]['year']],n_broods=sum(x['n'] for x in r),models={},contrasts={})
    for name in MODELS:
        out['models'][name]={metric:float(np.mean([x['outcomes'][outcome][name][metric] for x in r])) for metric in ('deviance','mse')}
    for old,new in [('F0','F1'),('F1','F2'),('F0','F2')]:
        out['contrasts'][old+'->'+new]={}
        for metric in ('deviance','mse'):
            s=block([x['outcomes'][outcome][old][metric]-x['outcomes'][outcome][new][metric] for x in r]);s['relative_gain']=s['estimate']/out['models'][old][metric];out['contrasts'][old+'->'+new][metric]=s
    b=np.array([x['outcomes'][outcome]['F2']['beta_per100_K'] for x in r]);out['fold_beta']=dict(min=float(b.min()),median=float(np.median(b)),max=float(b.max()),positive_years=int((b>0).sum()))
    return out

def fe(d,outcome):
    cols=[x for x in F2 if x not in ('year','H','H2','early','late')]
    x=d[cols].to_numpy(float);mu=x.mean(axis=0);sd=x.std(axis=0);yr=pd.get_dummies(d.year,drop_first=True,dtype=float).to_numpy()
    X=np.c_[np.ones(len(d)),(x-mu)/sd,yr];assert np.linalg.matrix_rank(X)==X.shape[1]
    fit=sm.GLM(d[outcome].to_numpy(float),X,family=sm.families.Poisson()).fit(maxiter=100,tol=1e-9,cov_type='cluster',cov_kwds={'groups':d.year.to_numpy()});assert fit.converged
    i=len(cols);b=float(fit.params[i]*100/sd[-1]);se=float(fit.bse[i]*100/sd[-1]);return dict(n=len(d),clusters=int(d.year.nunique()),beta_per100_K=b,se=se,ci=[b-1.96*se,b+1.96*se])

def main():
    p=argparse.ArgumentParser();p.add_argument('zip',type=Path);p.add_argument('--wave33',type=Path,required=True);p.add_argument('--wave34',type=Path,required=True);p.add_argument('--wave35',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    w34=module('w34',a.wave34);w35=module('w35',a.wave35);annual,h,_=w34.load(a.zip,a.wave33);d,audit=w35.load(a.zip,a.wave33);assert audit['archive_sha256']==SHA
    out=dict(status='ORIGINAL_DATA_EXPLORATORY',design_commit=DESIGN,source_sha256=SHA,strict_eligibility='HOLD',direct_wave31='NOT_IDENTIFIED',prior_scripts={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (a.wave33,a.wave34,a.wave35)},stage={},analyses={})
    for post in (True,False):
        name='postlay' if post else 'prelay';pp,pa=stage_predictions(w34,h,post)
        phen=terms(pp.merge(annual[['year','raw_H']],on='year',validate='many_to_one').assign(H=lambda x:x.raw_H-1))
        out['stage'][name]=dict(audit=pa,all_phenology=alignment(phen))
        matched=d.merge(pp,on=KEY,validate='one_to_one',suffixes=('','_stage'));assert len(matched)==len(d[d.year>=1975]);assert (matched.hatch==matched.hatch_stage).all() and (matched.lay==matched.lay_stage).all() and (matched.Clutch_size-1==matched.C).all()
        matched=terms(matched)
        for label,dd in [(name,matched)]+([('postlay_exclude9',matched[matched.recr<=matched.Num_fledglings])] if post else []):
            rows=rolling(w35,dd);summ={y:{str(last):summarize(rows,y,last) for last in (2020,2023)} for y in w35.OUTCOMES};assoc={y:{str(last):fe(dd[dd.year<=last],y) for last in (2020,2023)} for y in w35.OUTCOMES}
            out['analyses'][label]=dict(alignment=alignment(dd),rows=rows,summary=summ,year_FE=assoc)
            print(label,'completed',flush=True)
    a.out.write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
