import hashlib,json,sys,datetime
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output';OUT.mkdir(exist_ok=True)
PINS={'Lugworms.csv':'be9f325d6bc03bbf95616cd5bde7d771d53580c9','Arrivals_Khat.csv':'343bd49d7af65e474143bc0e135b57ac8698d585','Snow_remote.csv':'ddd8c0f8369419265f17ff95ce045d2fc50a00da','Arrivals_migration_model.csv':'b03620ea7854e393d977d613b989fa3312da3db0','Snow_ground.csv':'5a414c4e48420bf9dd323a14b434bbd8cc73da55','lugworm_densities_two_sites.csv':'6fa2fb00bafe5874f837ccdc8e59e4613db29a38'}
def save(name,x):
 (OUT/name).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def load():
 audit={}; tables={}
 for name,pin in PINS.items():
  b=(ROOT/'source'/name).read_bytes(); assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==pin,name
  d=pd.read_csv(ROOT/'source'/name); assert d.Yr.is_unique
  audit[name]={'blob':pin,'sha256':hashlib.sha256(b).hexdigest(),'rows':len(d)};tables[name]=d
 d=tables['Lugworms.csv'].merge(tables['Arrivals_Khat.csv'],on='Yr',validate='one_to_one').merge(tables['Snow_remote.csv'],on='Yr',validate='one_to_one').merge(tables['Arrivals_migration_model.csv'],on='Yr',validate='one_to_one')
 d=d[d.Yr.between(1996,2016)].sort_values('Yr').reset_index(drop=True)
 assert np.isfinite(d[['Yr','lugworms_ad','yday','arrival','jdate50','jdate50_south']]).all().all() and (d.lugworms_ad>0).all()
 dates=pd.to_datetime(d.Date); assert (dates.dt.year==d.Yr).all()
 date_audit=[{'year':int(y),'source_minus_calendar_doy':int(v)} for y,v in zip(d.Yr,d.yday-dates.dt.dayofyear) if v!=0]
 return d,audit,date_audit

def design(d,snow='jdate50',wadden=True,linear=False):
 y=d.yday.to_numpy(float); t=d.Yr.to_numpy(float); t=t-t.mean(); z=np.log(d.lugworms_ad.to_numpy(float)); x=(z-z.mean())/z.std(); H=d[snow].to_numpy(float);h=H-np.column_stack([np.ones(len(t)),t])@np.linalg.lstsq(np.column_stack([np.ones(len(t)),t]),H,rcond=None)[0]
 e=np.minimum(h,0); l=np.maximum(h,0)
 names=['intercept','year']; cols=[np.ones(len(t)),t]
 if wadden: names+=['wadden']; cols+=[d.arrival.to_numpy(float)-d.arrival.mean()]
 names+=['resource'];cols+=[x]
 if linear: names+=['anomaly','anomaly_resource'];cols +=[h,h*x]; interactions=1
 else: names+=['early','late','early_resource','late_resource']; cols +=[e,l,e*x,l*x]; interactions=2
 X=np.column_stack(cols); rank=int(np.linalg.matrix_rank(X)); counts={s:{'n':int(mask.sum()),'resource_positive':int((mask&(x>0)).sum()),'resource_negative':int((mask&(x<0)).sum())} for s,mask in [('early',h<0),('late',h>0)]}
 supported=len(d)>=15 and rank==X.shape[1] and len(d)-rank>=7 and all(v['n']>=5 and min(v['resource_positive'],v['resource_negative'])>=2 for v in counts.values())
 return X,y,names,interactions,dict(n=len(d),rank=rank,df=len(d)-rank,counts=counts,supported=supported),h,x

def fit(d,snow='jdate50',wadden=True,linear=False):
 X,y,n,k,s,h,x=design(d,snow,wadden,linear)
 if not s['supported']:return {'status':'HOLD','support':s}
 b=np.linalg.lstsq(X,y,rcond=None)[0]; r=y-X@b; sse=float(r@r); X0=X[:,:-k]; r0=y-X0@np.linalg.lstsq(X0,y,rcond=None)[0];sse0=float(r0@r0); coeff=dict(zip(n,map(float,b)))
 # Condition number after unit-normalizing nonconstant columns; raw matrix too.
 Z=X.copy(); Z[:,1:]=(Z[:,1:]-Z[:,1:].mean(0))/Z[:,1:].std(0)
 o={'status':'PASS','support':s,'coefficients':coeff,'sse':sse,'sse_reduced':sse0,'partial_r2':(sse0-sse)/sse0,'condition_number_raw':float(np.linalg.cond(X)),'condition_number_scaled':float(np.linalg.cond(Z)),'normal_residual_max':float(np.max(np.abs(X.T@r)))}
 if not linear:
  o['contrast']=coeff['early_resource']-coeff['late_resource'];o['slopes']=[{'resource_sd':v,'early':coeff['early']+v*coeff['early_resource'],'late':coeff['late']+v*coeff['late_resource']} for v in [-1,0,1]]
 return o

def main():
 d,a,dates=load(); spec=[('primary','jdate50',True,False),('south','jdate50_south',True,False),('no_wadden','jdate50',False,False),('linear','jdate50',True,True)]
 support={'audit':a,'years':list(map(int,d.Yr)),'missing_years':sorted(set(range(1996,2017))-set(d.Yr)),'date_discrepancies':dates,'models':{key:design(d,snow,w,lin)[4] for key,snow,w,lin in spec}}
 save('support.json',support)
 if sys.argv[1:] == ['--support']:print(json.dumps(support,indent=2));return
 results={}
 for key,snow,w,lin in spec:
  o=fit(d,snow,w,lin);o['leave_one_year_out']=[{'omitted_year':int(y),**fit(d[d.Yr!=y],snow,w,lin)} for y in d.Yr];results[key]=o
 save('results.json',results)
 print(json.dumps({k:{x:v for x,v in o.items() if x!='leave_one_year_out'} for k,o in results.items()},indent=2))
if __name__=='__main__':main()
