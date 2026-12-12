# Macro56 — observed timing changes are concentrated in staging duration, not robust environmental alignment

2026-12-13. Parent Macro55 #492. Reuse the same wigeon HMM-derived staging chains and previously scored Macro36 seasonal onset comparisons. This is a descriptive decomposition on known data, not independent empirical validation. Macro54 plover access HOLD unchanged.

## Support and correction

Original, calibration and connectivity ZIP SHA256s matched their pins; CRC and exact 256-stage/224-transition identities checked. 28 source birds, 90 test transitions (11 birds, 12 stage-index pairs, 17 pair-years; 84 in 2019, six in 2020). 128 transitions have no earlier training year and six later transitions lack three distinct prior birds. Stage-index pairs do not ensure identical geographical routes. Origin staging dwell S is exact observed elapsed time from arrival to last location, subsequent interval G from last location to next admitted arrival. G is not a flight-duration measure. All elapsed decompositions exact in rational seconds. 
Initial row-equal historical training means failed the frozen Macro36 replay criterion (e.g. POWER alignment increment -7.92148 rather than -6.65822). Reopened the actual Macro36 B2 design and corrected to year-equal means, then row-equal within year, consistently for all references; correction committed 603d3539d5739b66750d2468678b67e4ff82f574. No support changed. The initial results were seen, so neither analysis is blinded. All seven rounded prior values reproduced within .00049 day²; exact old receipt agreement at floating-point precision for reported scores. Prior-year references unchanged by perturbing every current/future row in all 90 test records.

## Primary: partition the alignment-specific increment

Let A be origin arrival, D next admitted arrival, H next onset (modeled POWER or ERA5 TGS), S staging dwell, G interstage duration. B=A+mean_past(S+G), C=mean_past(D), target T=C+H-mean_past(H). The observed-versus-fixed reference environmental MSE gain minus the calendar MSE gain is I=2(D-B)(H-mean_past(H)). Since D-B=(S-mean_past(S))+(G-mean_past(G)), I=I_S+I_G exactly. These are contributions to the *extra environmental alignment increment relative to calendar alignment*, not a partition of total phase MSE gain, causal effects or counterfactual interventions. Positive means extra error reduction, negative extra error increase. Report both reconstruction products on identical birds.

| Weight | Product | Fixed phase MSE | Observed phase MSE | Calendar gain | Phase gain | I_S | I_G | I |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Pair/year/row equal | POWER |233.694257|248.402510|-8.050035|-14.708253|-6.381736|-0.276483|-6.658219|
| Pair/year/row equal | ERA5 |212.386511|230.268672|-8.050035|-17.882161|-11.221312|1.389185|-9.832127|
| Bird equal | POWER |246.390803|238.838971|-5.214554|7.551832|12.536234|0.230152|12.766386|
| Bird equal | ERA5 |267.846755|265.890263|-5.214554|1.956492|5.979748|1.191298|7.171046|

Pair-weighted dwell contribution has 5 positive/7 negative pairs for each surface; total increment same counts. Both dwell contributions reverse sign with bird weighting. Pair-weighted fixed-reference leave-pair-out ranges of I_S: POWER [-40.3915,10.0873], ERA5 [-31.4269,.5097]; leave-bird-out [-19.2472,31.0510], [-18.4968,14.0726]. No robust positive or negative environmental-alignment effect. The larger absolute component is dwell duration in both products and both main weighting schemes; this is descriptive of observed averages, not proof of an actuator.

## Secondary: calendar lateness and observed elapsed-time allocation

Regress historical-reference duration anomalies on origin arrival anomaly. Weighted intercept model; separate within-pair/year centering. Table entries days/day.

| Weight and centering | Staging S | Interstage G | Total S+G | Next arrival |
|---|---:|---:|---:|---:|
| Pair equal pooled |-.113981|.001422|-.112558|.887442|
| Pair equal within pair-year |-.218783|-.000567|-.219350|.780650|
| Bird equal pooled |-.144767|-.000058|-.144824|.855176|
| Bird equal within pair-year |-.178444|.000233|-.178212|.821788|

Within pair-year pair-equal S slopes retain negative signs under every fixed-reference bird omission [-.239033,-.180172] and pair omission [-.257929,-.177740]; total elapsed slopes also negative throughout. This is a conditional observational association, not response to a manipulated delay. Origin arrival time occurs in dwell duration algebraically, so endpoint measurement error may create negative covariance; shared individual histories, stage-index composition and limited years preclude a causal claim. 
Replacing calendar anomaly with origin environmental phase anomaly weakens/changes relation: pair-equal total elapsed slope POWER -.032005 pooled / +.015020 within pair-year, ERA5 -.015211 / +.029914. Bird-equal -.038019 / -.013362 and -.011265 / +.012242. All pooled ERA5 and within-year signs except pair-omission ERA5 within-year are sensitive to omission or weighting. No robust negative association for environmental lateness across both products and centering. Distinguish temporal carryover, calendar adjustment, and environmental alignment. Not evidence of observed sensing, true target optimum, fitness, or calibrated information costs.

## Verification

Exact committed scorer blob 1fd2d8dc04991f37765a7524e04b298bfd863313 matches executed SHA256 f76b58ba6f0957165688b9f5b993be7219bc7792303503f631cc014c795728fb. Result JSON SHA256 4a3771fd424cc5c893c9f1852a70e9380f3b22b0fa402cee238e4aecb851411d. Two local runs byte-identical. Exact timestamp identities, 180 surface-specific increment checks, 90 future-row perturbations, seven independent grouped averages and all slope identities passed. No CI run claimed. Run python scripts/payoff_macro56_recourse_components.py <original.zip> <calibration.zip> <connectivity.zip> macro56_results.json; input archives identified by SHA and prior artifact IDs in design. Only aggregate scores exported; no raw records/coordinates/individual IDs. No new provider requests. Macro45 negative/heterogeneous result, Macro52 negative transfer, Macro54 HOLD, submission HOLD and main unchanged. Next priority: independently measured arrival-date perturbation or minimum staging/energetic requirements; do not interpret within-stage observational negative slopes as causal compensation or expand the game grid to overcome absent empirical identification.