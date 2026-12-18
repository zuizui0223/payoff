"""Digitized Fig 14A, Tanaka 2017, doi:10.3897/jor.26.20935."""
import csv,json,sys,hashlib
import numpy as np
# Embedded raster, pixels from top left. No individual coordinates assigned to low cluster.
P=np.array([(471,1309),(475,1206),(492,1133),(496,1149),(505,1283),(514,1308),
            (534,1256),(543,1320),(624,993),(675,1036),(735,890),(746,1005),
            (760,925),(812,806),(973,674),(973,893)])
if len(sys.argv)>1:
    import fitz
    assert hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest()=='72e9e3939f3531f9a0499323f1c507782213f8f657a48c3a5cda903a1aa0410d'
    doc=fitz.open(sys.argv[1])
    pix=fitz.Pixmap(fitz.csRGB,fitz.Pixmap(doc,52))
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(1644,2530,3).mean(2)<125
    angles=np.arange(360)*np.pi/180
    for i,j in P:
        trace=np.array([a[np.rint(j+r*np.sin(angles)).astype(int),np.rint(i+r*np.cos(angles)).astype(int)] for r in (9,10,11,12)])
        assert trace.any(0).mean()>.68 and not a[j,i],(i,j,trace.any(0).mean())
    # Outside crowded cluster, every dark pixel in plot interior must be near a scored center.
    v,u=np.where(a[575:1329,435:1082])
    assert min(u.size,v.size)>0
    assert np.all(((u[:,None]+435-P[:,0])**2+(v[:,None]+575-P[:,1])**2).min(1)<15**2)
x=(P[:,0]-229.5)/8.55
y=(1331.5-P[:,1])/7.705
assert sum(x>40)==8 and min(x)>24
with open('centers.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['u_px','v_px','control_difference_h','contact_mean_interval_h','interval_over_control'])
    for p,t,g in zip(P,x,y): w.writerow([*p,round(t,3),round(g,3),round(g/t,3)])
def corr(t,g): return float(np.corrcoef(t,g)[0,1])
def stats(t,g):
    loo=[corr(np.delete(t,i),np.delete(g,i)) for i in range(len(t))]
    return dict(centers=len(t),r=corr(t,g),drop_one_r=[min(loo),max(loo)],
        x_range=[min(t),max(t)],interval_range=[min(g),max(g)],median_interval=np.median(g),
        median_ratio=np.median(g/t),ratio_range=[min(g/t),max(g/t)],
        fractions={str(q):int(sum(g/t>=q)) for q in (.4,.5,.6,.75)},
        half_or_more_after_adverse_1h=[int(sum((g-1)/(t+1)>=.5)),int(sum((g+1)/(t-1)>=.5))])
out={label:stats(x[m],y[m]) for label,m in [('over24',x>24),('24_to_40',x<=40),('over40',x>40)]}
# Contiguous separation in plotted y, not an identified biological change point.
out['unsampled_x']=[max(x[x<=40]),min(x[x>40])]
out['vertical_clearance_h']=min(y[x>40])-max(y[x<=40])
out['clearance_after_1h']=out['vertical_clearance_h']-2
out['low_cluster']=dict(x_upper=24,y_upper=8,implied_count_if_no_hidden_high=38-len(x))
# Diagnostic only. Refit within each fold, keep similar x together in 5 h groups.
def check_cv(bins):
    errors={key:[] for key in ('linear','constant_gain','step','proportional','hinge')}
    for k in np.unique(bins):
        train=bins!=k
        u,v=x[train],y[train]
        t,g=x[~train],y[~train]
        b,a=np.polyfit(u,v,1)
        # Fixed additive compensation, or one estimated step in the mean residual interval.
        uniq=np.unique(u)
        cuts=(uniq[:-1]+uniq[1:])/2
        cuts=[z for z in cuts if min(sum(u<=z),sum(u>z))>=3]
        z=min(cuts,key=lambda z:sum((v-np.where(u<=z,v[u<=z].mean(),v[u>z].mean()))**2))
        h=np.arange(0,60.01,.1)
        h=h[np.argmin(((np.maximum(0,u[:,None]-h)-v[:,None])**2).sum(0))]
        pred=dict(linear=a+b*t,constant_gain=t-np.mean(u-v),
                  step=np.where(t<=z,v[u<=z].mean(),v[u>z].mean()),
                  proportional=t*(u@v)/(u@u),hinge=np.maximum(0,t-h))
        for key,val in pred.items(): errors[key].extend((val-g)**2)
    return {k:float(np.sqrt(np.mean(v))) for k,v in errors.items()}
out['descriptive_rmse_hours']={str(offset):check_cv(np.floor((x+offset)/5)) for offset in (0,2.5)}
# Nonparametric ranges under explicit coverage assumptions. The low region
# includes all residual marks and allows positions that were never drawn.
out['conditional_38']={'mean_interval_h_if_22_low':[sum(y)/38,(sum(y)+22*8)/38],
 'mean_interval_h_if_22_anywhere_on_visible_support':[sum(y)/38,(sum(y)+22*max(y))/38]}
# Independent low-region ink check above 8 hours, excluding axes and tick marks.
if len(sys.argv)>1:
    region=a[575:1269,244:435].copy()
    region[615-575:669-575,301-244:373-244]=False  # printed (A) label
    assert not region.any()
print(json.dumps(out,indent=2))
