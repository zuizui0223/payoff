# Macro47 — asymmetric recourse can make a private information gain raise combined loss

2026-12-11. Design 4f3df69f463c96643902b1e23b26c62609fff1b2. Exact synthetic extension of Macro46, no field data. Complete public late revelation of target and plans, unrestricted quadratic actions, no direct acquisition cost, common centered target, distinct c_i>0 and k_i>=0. Incomplete late observation explicitly deferred. Sum of two individual losses counts their specified separation penalties, not an independently measured community fitness.

## Analytic results
Let D_i=1+c_i+k_i and D=D_A D_B-k_A k_B>0. Write e_i=p_i-H. The unique late Nash is y_A-H=a e_A+b e_B, y_B-H=d e_A+e e_B, with (a,b,d,e)=(c_A D_B,k_A c_B,k_B c_A,c_B D_A)/D. Reduced losses are L_A=A e_A²+2B e_A e_B+C e_B², L_B=W e_A²+2V e_A e_B+U e_B², where the six coefficients are exactly computed by expanding the specified original losses (see scorer). A,U>0. B=-c_A k_A c_B[D-k_B(1+c_A)]/D²<=0; by symmetry V<=0. A+B=c_A[(D_B+k_A)D-k_A k_B(c_A-c_B)]/D²>0: if c_A<=c_B immediate; otherwise D>k_B(1+c_A) and D_B+k_A>k_A, or the product term vanishes. Analogous U+V>0. Thus r=-B/A,s=-V/U lie in [0,1); stage-1 best-response mapping contracts in sup norm, with unique finite-type Bayesian Nash. The early optimality conditions are p_A=(1-r)E[H|I_A]+rE[p_B|I_A] and the symmetric B counterpart. For unilateral A cue define t=1-r, G=(2q-1)^2; p_A=t E[H|I_A], p_B=0. For the same shared signal both choose its posterior mean; for conditionally independent equal marginal accuracy signals the posterior multipliers are (1-r+rG(1-s))/(1-rsG²) and (1-s+sG(1-r))/(1-rsG²).

The exact changes (unilateral minus no early information) are:
- own full loss ΔL_A=-A t²G<0; partner ΔL_B=Gt[Wt-2(W+V)].
- Δ(L_A+L_B)=Gt[(W-A)t-2(W+V)]. Positive total loss is possible and the sign is independent of q on (1/2,1). q scales magnitude only in this binary unilateral model.
- ΔMSE_A=Gt a[a t-2(a+b)]<0; ΔMSE_B=Gt d[d t-2(d+e)]<=0, strictly negative if k_B>0.
- Δgap=Gt(a-d)[(a-d)t-2(a+b-d-e)]. Since a-d=c_A(1+c_B)/D>0 and a+b-d-e=(c_A-c_B)/D, gap increases iff t c_A(1+c_B)>2(c_A-c_B). In particular c_A<=c_B implies strictly increased gap; c_A>c_B permits either sign. This is an exact boundary, not inferred from sign frequencies.
The model does not prove evolutionary invasion or real fitness effects; the gain is an exogenous information treatment at fixed costs.

## Grid
12,005 cells (5 q × 7 c_A × 7 c_B × 7 k_A × 7 k_B), 48,020 equilibria. Negative/zero/positive changes of loss or squared gap. All 245 symmetric cells reproduced Macro46's six shared metrics exactly. All 10,388 state-enumerated equilibria passed conditional first-order conditions, loss decomposition and moment checks; 96 independent finite-type gradient solves passed. All grid moment identities and contraction checks passed. Full local replay byte-identical.

| Comparison | MSE A | MSE B | Gap | L_A | L_B | Sum |
|---|---|---|---|---|---|---|
| Unilateral - none |12005/0/0|10290/1715/0|3700/70/8235|12005/0/0|3150/1775/7080|10455/10/1540|
| Shared - unilateral |10290/1715/0|12005/0/0|12005/0/0|10290/1715/0|12005/0/0|12005/0/0|
| Independent - shared |9634/1715/656|9634/1715/656|0/0/12005|0/1715/10290|0/1715/10290|0/245/11760|
| Independent - unilateral |10290/1715/0|12005/0/0|4982/3/7020|4435/1715/5855|12005/0/0|10961/0/1044|

All 1540 positive sum cases also improve both species' MSE (since k_B>0). Both k positive subset: 1190/8820 positive sum; same c 180/1715; same k 35/1715; fully symmetric 0/245. c_A<c_B: 1280/5145 positive sum and all 5145 positive gap; c_A>c_B: 80/5145 positive sum, 3700 negative gap, 70 tie, 1375 positive. Five q values repeat sign for any given cost tuple, not independent trials. Counts not estimated frequencies. B unilateral is represented by relabeling costs and players across the symmetric full grid, not an extra sample.

Preselected q=.85, k_A=k_B=1: (c_A,c_B)=(.2,5) changes gap +.018979 and sum -.014447; reversing costs changes gap -.052242 and sum -.564436. Preselected q=.85,c_A=c_B=1, k=(.1,5) or (5,.1) both decrease sum (-.075287,-.144246). Positive witnesses below are explicitly selected after full scoring, not preselected estimates:
- q=.85,c=(2,5),k=(.1,5), largest positive sum change within both-positive k<=5 and c<=5 at q=.85: MSE A .448422->.229158, MSE B .575973->.401307, gap .007972->.097972, L_A .667490->.350316, L_B .906409->1.731411, sum 1.573900->2.081727 (+.507827, exact 99718017731/196362316800).
- Same-k witness q=.85,c=(1,20),k=(5,5), largest positive sum within same k at q=.85: sum 1.799343->1.801068 (exact increase 106777239513/61881586255225); both MSE decline. Correction asymmetry alone suffices, but this illustrative effect is much smaller.
- Unrestricted grid maximum q=.95,c=(20,20),k=(0,20): sum 1.904762->8.659466. Boundary case, not representative.

## Reproduction and admission
Scorer and independent audit committed and matched exact executed Git blobs cdf016bc4a029aac4d35b7cf4b88f2a45c3d0348 and 33505569d7c3ae806aa7e1f858b4606fe3293b8f. Scorer SHA256 410e654ded2be0db4dd05db50639d369001559a8bf9687059a927320c2d8e6dd; audit SHA256 b7b7981cb0ff7b483edfd9ede853f325e10fad0457530b401b8c8816e64fc0f3. Full JSON SHA256 af0142ea1dd4209c53f5ad29f2880ca455f47cd0188009363f361215526e9aaf, locally regenerated byte-identically. Reproduce with python scripts/payoff_macro47_asymmetric_recourse.py results.json; then python scripts/payoff_macro47_audit.py results.json macro46_results.json (regenerate previous JSON using committed Macro46 scorer). Full output not mirrored because regenerated from no external inputs. No CI run claimed.
Admit as a conditional mathematical extension, not a field confirmation or novelty-priority claim. Prior Macro45 heterogeneous/negative empirical evidence and Macro44 source HOLD unchanged. No arbitrary loss/cost/game generalization, no evolved strategy claim. Next: distinguish partial common late observation from private residual signals and whether plans reveal private information; explicitly identify information sets before equilibrium. Direct joint biological test remains open. No main merge, no submission.