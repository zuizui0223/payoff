"""Python 3 and NumPy. Run from the directory containing points.csv."""
import hashlib,json,sys
import numpy as np
x,a,s,c=np.genfromtxt('points.csv',delimiter=',',skip_header=1).T
assert len(x)==38 and np.isnan(c).sum()==8
if len(sys.argv)>1:
    import fitz
    assert hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest()=='72e9e3939f3531f9a0499323f1c507782213f8f657a48c3a5cda903a1aa0410d'
    doc=fitz.open(sys.argv[1])
    pix=fitz.Pixmap(fitz.csRGB,fitz.Pixmap(doc,36))
    ink=np.frombuffer(pix.samples,dtype=np.uint8).reshape(1394,1062,3).mean(2)<120
    for lead,pa,ps,pc in zip(x,a,s,c):
        u=round(256+lead*9.45)
        v=round(250+lead*9.5)
        assert ink[int(pa),u] and (np.isnan(pc) or ink[int(pc),v]),lead
        ang=np.arange(360)*np.pi/180
        trace=np.array([ink[np.rint(ps+r*np.sin(ang)).astype(int),np.rint(v+r*np.cos(ang)).astype(int)] for r in (7,8,9,10)])
        assert trace.any(0).mean()>.57,(lead,trace.any(0).mean())
advance=(a-102)/20.45
sep=(1253-s)/19.55
contact=(1253-c)/19.55
# Deliberately wider than visible filled centers at crowded x positions.
lo=np.where(np.isnan(c),0,contact)
hi=np.where(np.isnan(c),2.1,contact)
def avg(z):return float(np.mean(z))
def band(m):
    return dict(n=int(sum(m)),lead=[min(x[m]),max(x[m])],advance=avg(advance[m]),separate=avg(sep[m]),
        contact=[avg(lo[m]),avg(hi[m])],
        reduction=[avg(sep[m]-hi[m]),avg(sep[m]-lo[m])],
        reduction_adverse_025_each=avg(sep[m]-hi[m])-.5,
        min_after_one_omission=min(avg(np.delete((sep-hi)[m],i)) for i in range(sum(m))))
    
out={}
for cut in [10,15,20,24]:
    m=x<=cut
    late,early=band(m),band(~m)
    out[str(cut)]=dict(late=late,early=early,extra_advance_early=early['advance']-late['advance'],
        extra_interval_reduction_early=[early['reduction'][0]-late['reduction'][1],early['reduction'][1]-late['reduction'][0]])
for name,m in [('within24',x<=24),('over24',x>24),('all',x>0)]:
    out[name]=dict(n=int(sum(m)),slope_intercept=np.polyfit(x[m],-advance[m],1).tolist(),r=np.corrcoef(x[m],-advance[m])[0,1])
out["wider_cap_3h"]={}
hi=np.where(np.isnan(c),3.0,contact)
for cut in (10,15,20,24):
    out["wider_cap_3h"][str(cut)]=[band(t)["reduction_adverse_025_each"] for t in (x<=cut,x>cut)]
print(json.dumps(out,indent=2))
