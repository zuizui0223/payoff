"""Post-publication aggregate audit; no original flower-level data.
McCabe & Caruso 2026, doi:10.1002/ajb2.70163, Methods and Results.
"""
import json
from math import sqrt
from pathlib import Path
from statistics import NormalDist
from scipy.stats import fisher_exact

SOURCE = {'paper_doi':'10.1002/ajb2.70163','archive_doi':'10.5683/SP3/OJYP9A',
          'drought':{'plants':38,'any_replacement':9},
          'well_watered':{'plants':37,'any_replacement':4},
          'scheduled_flowers_per_plant':2,'reported_delay_seed_per_fruit_ratio_approx':.76}

def wilson(x,n):
    p=x/n;z=NormalDist().inv_cdf(.975);den=1+z*z/n
    mid=(p+z*z/(2*n))/den;half=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return mid-half,mid+half

def calculate():
    x,n=SOURCE['drought']['any_replacement'],SOURCE['drought']['plants']
    y,m=SOURCE['well_watered']['any_replacement'],SOURCE['well_watered']['plants']
    p,q=x/n,y/m;diff=p-q
    l1,u1=wilson(x,n);l2,u2=wilson(y,m)
    ci=[diff-sqrt((p-l1)**2+(u2-q)**2),diff+sqrt((u1-p)**2+(q-l2)**2)]
    fisher=fisher_exact([[x,n-x],[y,m-y]])
    # If every affected plant had >=1 and <=2 ORIGINAL flower slots replaced,
    # the originally assigned slot rate is bounded, but assignment-day allocation is unknown.
    bounds1=[x/(2*n),x/n];bounds0=[y/(2*m),y/m]
    slot_diff=[bounds1[0]-bounds0[1],bounds1[1]-bounds0[0]]
    day5_diff=[-q,p]
    # Enumerate all possible original-slot assignments consistent with the published plant-level counts.
    totals=[(a/(2*n)-b/(2*m)) for a in range(x,2*x+1) for b in range(y,2*y+1)]
    day5=[a/n-b/m for a in range(x+1) for b in range(y+1)]
    assert abs(min(totals)-slot_diff[0])<1e-12 and abs(max(totals)-slot_diff[1])<1e-12
    assert abs(min(day5)-day5_diff[0])<1e-12 and abs(max(day5)-day5_diff[1])<1e-12
    rho=SOURCE['reported_delay_seed_per_fruit_ratio_approx']
    # Conditional illustrative threshold only; published selected/replaced fruits need not transport to original flowers.
    threshold={'assumed_conditional_seed_yield_ratio':rho,'required_fruit_probability_ratio':1/rho,'maximum_early_fruit_probability_for_full_compensation':rho,
               'examples':[{'early_probability':a,'required_late_probability':a/rho,'feasible':a<=rho} for a in (.25,.5,.75,.8,1.)]}
    return {'status':'PUBLISHED_AGGREGATE_ONLY_POST_HOC','source':SOURCE,
      'plant_any_replacement':{'drought':p,'well_watered':q,'risk_difference':diff,'risk_ratio':p/q,'newcombe95':ci,'fisher_two_sided_p':float(fisher.pvalue)},
      'conditional_original_slot_bounds':{'drought':bounds1,'well_watered':bounds0,'difference':slot_diff,'day5_specific_difference':day5_diff,'assumption':'two initially assigned original flower slots per retained plant; one or both affected on plants with replacement, neither otherwise; multiple replacements within a slot count once'},
      'illustrative_compensation':threshold,'original_data_rows_read':0,'full_original_assigned_flower_seed_yield':'NOT_IDENTIFIED','primary_factorial_effect':'HOLD','wave31':'NOT_IDENTIFIED',
      'limits':'Counts conditioned on retained flowering plants. Fisher/Newcombe treat plant units as independent and do not model family or treatment allocation; exploratory. No replacement day or original seed outcomes; no causal claim; slot bounds are logical bounds for observed sample, not confidence intervals.'}

if __name__=='__main__':
    out=calculate()
    print(json.dumps(out,indent=2))
