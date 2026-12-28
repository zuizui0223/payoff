"""Run with Python 3 from the Macro75/76 tree. No external dependencies."""
import json
from pathlib import Path
from statistics import mean
from itertools import product
root = Path(__file__).resolve().parent
prior = root.parent/'macro75'/'results.json'
if not prior.exists():
    prior = root.parent/'m75'/'results.json'
water = json.loads(prior.read_text())
# Warkentin et al 2006 Fig 6, screenshot, vertical pixel coordinates.
ys = [1294.5,1255,1138.5,1087.5,1250.5,1301.5,1312]
daily = [(1315-y)*.2/(1315-1079) for y in ys]
assert abs(sum(daily)-.48)<.005
late = sum(daily[4:6])
def bounds(d, total, subset):
    k = 52/122
    return [k*d,k*d+total-k*subset]
field = dict(wasp_by_interval_from_0_1=daily, sum_check=sum(daily),
             attacked_initial_fraction_4_6=late,
             full_initial_bounds_if_nested=bounds(late,.235,.48),
             full_outer_if_nested=[bounds(late-4*.2/236,.2345,.485)[0],
                                   bounds(late+4*.2/236,.2355,.475)[1]],
             all_cause_4_6_given_alive=None,forced_wait_risk=None)
# Warkentin 2005 Fig 6, ten minutes, equal clutch weights.
def playback(offset=0):
    a,b = .3/(407-193.5),.3/(692-478)
    t = [(407-231.5+offset)*a,(692-517+offset)*b]
    f = [max(0,(407-y-offset)*a) for y in (401,407)]+[max(0,(692-y-offset)*b) for y in (676,690)]
    return dict(snake=t,rain=f,t=mean(t),f=mean(f),specificity=1-mean(f),
                balanced=(1+mean(t)-mean(f))/2)
cue = playback()
cue['rank_auc']=[1-u/100 for u in (0,1)]
def cut(e,l,t,f,h=1,w=0):
    B,C=h*e-w*l,l-e
    assert B>0 and C>0
    return f*C/(t*B+f*C),(1-f)*C/((1-t)*B+(1-f)*C)
out={}
for name,z in water.items():
    e,l=z['E'],z['L']
    q=1-e/l
    assert abs(q-z['preemptive_break_even_egg_death'])<1e-9
    t,f=cue['t'],cue['f']
    ps=[cut(e+i*z['se_early'],l+j*z['se_late'],playback(k)['t'],playback(k)['f'])
        for i,j,k in product((-1,1),(-1,1),(-2,2))]
    out[name]=dict(q_star=q,q_one_se=z['one_se_box_preemptive'],
                   p_interval=cut(e,l,t,f),p_interval_half_escape=cut(e,l,t,f,.5),
                   p_interval_10pct_wait_survival=cut(e,l,t,f,1,.1),
                   p_lower_range=[min(x[0] for x in ps),max(x[0] for x in ps)],
                   gain_cue_over_wait_p02=.02*t*e-.98*f*(l-e))
mix={}
for other in ('Aeshnidae','Belostomatidae'):
    a,b=[out[n]['gain_cue_over_wait_p02'] for n in ('Libellulidae',other)]
    assert a>0>b
    x=-b/(a-b)
    assert abs(x*a+(1-x)*b)<1e-10
    mix[other]=x
print(json.dumps(dict(libellulid_share_at_tie_p02=mix,field=field,playback=cue,balanced_pixel_range=[playback(i)['balanced'] for i in (-2,2)],water=out),indent=2))
