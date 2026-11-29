"""Wave 33: pinned Wytham archive, past-only prediction and descriptive paired stages."""
import argparse, hashlib, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

SHA='62e18523effad32972992e01e74a56b0f3ace611d285eab796b7f075a71a4dc2'

def load(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==SHA, 'HOLD: archive hash mismatch'
    with zipfile.ZipFile(path) as z:
        assert len(z.namelist())==11 and z.testzip() is None
        hashes={n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()}
        read=lambda n:pd.read_csv(z.open(n),dtype={'Mother':str,'box':str,'year_ring':str})
        c,h,l,f,m,j=[read(n) for n in ['clim_data.csv','gtdata_hd.csv','gtdata_ld.csv','Half_fall_data.csv','match.csv','join_data6.csv']]
    assert list(map(len,(c,h,l,f,m,j)))==[21549,11643,12315,45,9711,11033]
    keys=['year','box','Mother']; brood=['year','Mother']
    for d in (h,l,m,j):assert not d.duplicated(keys).any()
    for d in (h,l):assert not d.duplicated(brood).any() and d.year_ring.is_unique
    assert not f.Year.duplicated().any() and np.isfinite(f.Half_fall_date).all()
    assert (h.April_hatch_date>h.April_lay_date).all()
    assert h[['year','April_lay_date','April_hatch_date']].notna().all().all()
    s=h.merge(l,on=keys,how='left',validate='one_to_one',suffixes=('','_lay'),indicator=True)
    assert (s._merge=='both').all() and (s.April_lay_date==s.April_lay_date_lay).all() and (s.Clutch_size==s.Clutch_size_lay).all()
    mm=m.merge(h,on=keys,how='left',validate='one_to_one',indicator=True).merge(f,left_on='year',right_on='Year',validate='many_to_one')
    assert len(mm)==len(m) and (mm._merge=='both').all()
    assert np.allclose(mm.Hf2_r,np.rint(mm.Half_fall_date+90))
    assert (mm.peak_food==mm.April_hatch_date+100).all()
    assert (mm.mismatch==mm.Hf2_r-mm.peak_food).all()
    lj=j.merge(l,on=keys,how='left',validate='one_to_one',suffixes=('','_lay'),indicator=True)
    assert (lj._merge=='both').all() and (lj.ld==lj.April_lay_date+90).all()
    c['date']=pd.to_datetime(c.Date,format='%d/%m/%Y',errors='raise')
    assert c.date.is_unique and (c.date.dt.year==c.year).all() and (c.date.dt.month==c.month).all() and (c.date.dt.day==c.day).all()
    assert np.isfinite(c[['min','max']]).all().all() and (c['min']<=c['max']).all()
    c['temp']=(c['min']+c['max'])/2
    c=c.set_index('date').sort_index(); weather=[]; incomplete=[]
    for y in range(1965,2024):
        dates=[pd.date_range(f'{y}-02-01',f'{y}-03-15'),pd.date_range(f'{y}-03-16',f'{y}-04-15')]
        v=[c.temp.reindex(d) for d in dates]
        if any(x.isna().any() for x in v):incomplete.append(y);continue
        weather.append({'year':y,'early':float(v[0].mean()),'late':float(v[1].mean())})
    annual=f.rename(columns={'Year':'year','Half_fall_date':'raw_H'}).merge(pd.DataFrame(weather),on='year',validate='one_to_one').sort_values('year')
    audit=dict(archive_sha256=SHA,member_sha256=hashes,counts=dict(climate=len(c),lay=len(l),paired=len(h),half_fall=len(f),match=len(m),fitness_join=len(j)),unique_female_year=True,match_rows_verified=len(mm),join_laying_rows_verified=len(lj),fractional_targets=int((f.Half_fall_date%1!=0).sum()),source_mismatch_sign='H minus demand (paper uses opposite)',missing_weather_years=incomplete,missing_target_years=sorted(set(range(1965,2024))-set(f.Year)),strict_brood_eligibility='HOLD_NO_FIRST_CLUTCH_OR_MANIPULATION_FLAGS')
    return annual,h,audit

def predict(tr,te,cols):
    X=tr[cols].to_numpy(float);mu=X.mean(axis=0);sd=X.std(axis=0)
    assert (sd>1e-10).all()
    Z=np.column_stack((np.ones(len(X)),(X-mu)/sd));y=tr.H.to_numpy(float)
    b,_,rank,_=np.linalg.lstsq(Z,y,rcond=None)
    assert rank==Z.shape[1], 'HOLD rank-deficient training'
    return float(np.r_[1.,(te[cols].to_numpy(float)-mu)/sd]@b)

def stage(d,H,lag):
    if d.empty:return None
    initial=d.lay.to_numpy()+lag+10-H;final=d.hatch.to_numpy()+10-H
    return dict(n=len(d),initialMSE=float(np.mean(initial**2)),finalMSE=float(np.mean(final**2)),deltaMSE=float(np.mean(final**2-initial**2)),meanInitialError=float(np.mean(initial)),meanFinalError=float(np.mean(final)),meanAdjustment=float(np.mean(d.hatch-d.lay-lag)))

def summarize(rows,key=None):
    if key is None:
        H=np.array([r['H'] for r in rows]);m0=np.array([r['m0'] for r in rows]);m1=np.array([r['m1'] for r in rows]);delta=m1-m0
        v0=(H-m0)**2;v1=(H-m1)**2;G=float(np.mean(delta**2));C=float(np.mean((H-m0)*delta));gain=float(np.mean(v0-v1))
        assert abs(gain-(2*C-G))<1e-9
        return dict(n=len(rows),MSE0=float(v0.mean()),MSE1=float(v1.mean()),RMSE0=float(np.sqrt(v0.mean())),RMSE1=float(np.sqrt(v1.mean())),signedGain=gain,relative_gain=gain/float(v0.mean()),meanSquaredInnovation=G,meanResidualInnovationProduct=C,positive_gain_years=int((v0>v1).sum()),status='DESCRIPTIVE_ONLY' if len(rows)>=20 else 'HOLD_LT20')
    rr=[r for r in rows if r[key] is not None];s=[r[key] for r in rr]
    if not s:return dict(nYears=0,status='HOLD_LT20')
    out={k:float(np.mean([x[k] for x in s])) for k in ('initialMSE','finalMSE','deltaMSE','meanInitialError','meanFinalError','meanAdjustment')}
    x=np.array([r['delta'] for r in rr]);y=np.array([r[key]['meanAdjustment'] for r in rr]);corr=float(np.corrcoef(x,y)[0,1]) if len(rr)>=20 and x.std()>1e-12 and y.std()>1e-12 else None
    out.update(nYears=len(rr),nBroods=sum(x['n'] for x in s),improved_years=sum(x['deltaMSE']<0 for x in s),innovationAdjustmentCorrelation=corr,status='EXPLORATORY_UNVERIFIED_ELIGIBILITY' if len(rr)>=20 else 'HOLD_LT20')
    return out

def analyze(annual,h,origin):
    a=annual.assign(H=annual.raw_H-origin);h=h.assign(lay=h.April_lay_date-origin,hatch=h.April_hatch_date-origin);h=h.assign(duration=h.hatch-h.lay)
    rows=[]
    for _,te in a.iterrows():
        y=int(te.year);tr=a[a.year<y]
        if len(tr)<15:continue
        m0=predict(tr,te,['year','early']);m1=predict(tr,te,['year','early','late']);assert int(tr.year.max())<y
        past=h[h.year<y].groupby('year').duration.median();lag=float(past.median()) if len(past)>=10 else None
        cutoff0=(pd.Timestamp(y,3,15)-pd.Timestamp(y,4,1)).days;cutoff1=14
        hh=h[h.year==y];subset=hh[(hh.lay>cutoff0)&(hh.lay<=cutoff1)&(hh.hatch>cutoff1)];later=bool(te.H>cutoff1)
        rows.append(dict(year=y,H=float(te.H),early=float(te.early),late=float(te.late),m0=m0,m1=m1,delta=m1-m0,nTrain=len(tr),lastTrainYear=int(tr.year.max()),nPriorBroodYears=len(past),lag=lag,targetLater=later,nPaired=len(hh),nAtRisk=len(subset),stage=stage(subset,te.H,lag) if later and lag is not None else None,allPairedStage=stage(hh,te.H,lag) if lag is not None else None))
    pp=[r for r in rows if r['targetLater']]
    return dict(origin=origin,rows=rows,forecastPrimary=summarize(pp),forecastAll=summarize(rows),stageRestrictedExploratory=summarize(pp,'stage'),stageAllExploratory=summarize(rows,'allPairedStage'),strictStage='HOLD_NO_VERIFIED_FLAGS',directWave31='NOT_IDENTIFIED')

def main():
    p=argparse.ArgumentParser();p.add_argument('zip',type=Path);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    a,h,audit=load(args.zip);main=analyze(a,h,1);sens=analyze(a,h,0)
    assert len(main['rows'])==len(sens['rows'])==30 and all(r['targetLater'] for r in main['rows'])
    assert abs(main['forecastPrimary']['signedGain']-sens['forecastPrimary']['signedGain'])<1e-9
    out=dict(status='ORIGINAL_DATA_SECONDARY_OBSERVATIONAL_DIAGNOSTIC',design_commit='acdf72403ffa35715a24cecee686fa5d7a834288',audit=audit,main=main,origin0_sensitivity=sens)
    args.out.write_text(json.dumps(out,indent=2)+'\n')
    for k,v in out.items():
        if k in ('main','origin0_sensitivity'):print(k,json.dumps({x:y for x,y in v.items() if x!='rows'},indent=2))
        elif k=='audit':print('audit',json.dumps({x:y for x,y in v.items() if x!='member_sha256'}))
if __name__=='__main__':main()
