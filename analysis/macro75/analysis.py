"""Day-seven survival calculations. Python 3. Optional publisher-layout PDF audit."""
import sys,hashlib,json
from math import isclose
# Willink et al. 2014, Fig 5. Page 112. Error bar path indices and y limits.
panels={
 'Libellulidae':[(19,269.716,274.953),(44,261.326,265.094),.090],
 'Belostomatidae':[(159,310.913,322.950),(184,261.150,264.269),.535],
 'Aeshnidae':[(90,321.917,331.217),(115,295.728,309.764),.235]}
top,bottom=255.617,336.691
if len(sys.argv)>1:
    import fitz
    assert hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest()=='6697e59f5fd37b58d4802ca78e09c06a3a8f4e1f9fcffbd489accb90328fff0f'
    doc=fitz.open(sys.argv[1])
    paths=doc[9].get_drawings()
    for i,v in [(212,top),(208,bottom)]:
        assert abs(paths[i]['rect'].y0-v)<.001
    for early,late,_ in panels.values():
        for i,a,b in [early,late]:
            r=paths[i]['rect']
            assert abs(r.y0-a)<.001 and abs(r.y1-b)<.001 and r.width<.001
        assert abs(paths[early[0]]['rect'].x0-paths[late[0]]['rect'].x0)<.01
def read(bar):
    _,a,b=bar
    raw=1-.8*((a+b)/2-top)/(bottom-top)
    # Ten equally sized tanks with 20 animals each.
    estimate=round(200*raw)/200
    assert abs(raw-estimate)<.0005
    return estimate,.4*(b-a)/(bottom-top)
# Warkentin 2000, Results pp. 507-508. Conditional on a direct attack.
h=15/17
w=2/26
def score(E,L,p,t,f):
    return p*(t*h*E+(1-t)*w*L)+(1-p)*(f*E+(1-f)*L)
def evaluate(E,L):
    cost=L-E
    benefit=h*E-w*L
    # Chance of a direct attack in one binary decision scenario.
    threshold=cost/(cost+benefit)
    assert isclose(score(E,L,threshold,1,1),score(E,L,threshold,0,0))
    assert benefit>0
    # Accuracy sensitivity under a single attack or a benign disturbance.
    policy={}
    for t,f in [(1,0),(.8,.1),(.6,.2)]:
        low=f*cost/(t*benefit+f*cost)
        high=(1-f)*cost/((1-t)*benefit+(1-f)*cost)
        assert isclose(score(E,L,low,t,f),score(E,L,low,0,0))
        assert isclose(score(E,L,high,t,f),score(E,L,high,1,1))
        policy[f't={t}, f={f}']=[low,high]
    return dict(preemptive_break_even_egg_death=cost/L,conditional_attack_early=h*E,
        conditional_attack_wait=w*L,attack_advantage=benefit,
        attack_escape_break_even=w*L/E,immediate_vs_wait_attack_probability=threshold,
        cue_beats_both_fixed_actions_probability_range=policy)
out={}
for name,(early,late,gap) in panels.items():
    E,se=read(early)
    L,sl=read(late)
    assert isclose(L-E,gap)
    assert isclose(E,(1-gap/L)*L)
    out[name]=dict(E=E,L=L,se_early=se,se_late=sl,**evaluate(E,L),
        one_se_box_preemptive=[1-(E+se)/(L-sl),1-(E-se)/(L+sl)],
        adverse_one_se_attack_advantage=h*(E-se)-w*(L+sl))
print(json.dumps(out,indent=2))
