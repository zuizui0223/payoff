# Macro49 — hidden commitments and private late observations

2026-12-11. Design 7c3d210fd2b6c01bef26b74f5b88dbff120eac5e; parent Macro48 #485. Exact synthetic game, not fitted natural data. H=±1 equiprobable; S(q), Z_A(ell_A), Z_B(ell_B) conditionally independent given H. N: S absent; D: only A receives S at late stage; E: only A receives S at early stage and retains it. A also sees Z_A late, B sees only Z_B. Neither plan nor realized action is observed by the opponent before simultaneous final actions. D/E final information sets identical. Information treatment is common knowledge; hidden plan deviations do not trigger a change in opponent policy. Same asymmetric quadratic individual losses as Macro47. No physical time bounds, observed signaling, direct acquisition cost, or migration-time optimization.

## Exact equilibrium

For each i, I_i is its early information and F_i its final information, I_i subset F_i. Because deviations of p_i are not observed and the late action is optimized, the early first-order condition is p_i=E[y_i|I_i]. At the late stage (1+c_i+k_i)y_i=E[H+k_i y_j|F_i]+c_i p_i. Substituting the first condition gives a contraction on the finite pair of final-type strategies, with modulus at most max_i (k_i+c_i)/(1+k_i+c_i)<1. Each player's joint loss in its own early and late actions is strictly convex, so these conditions characterize the unique equilibrium on supported types. This proof does not assume the opponent knows or observes realized plans.

Let D_i=1+c_i+k_i, m_A=E[H|F_A], m_B=E[H|F_B], m_S=E[H|S] (zero when absent), v_i=E[m_i²], G=(2q-1)² for D/E. Sign symmetry and conditional independence imply E[y_j|F_i]=T_j m_i, where T_j=E[H y_j]. In E, p_A=t m_S with t=(1+k_A T_B)/(1+k_A), p_B=0; in N/D t=0. Define R_A=(v_A+1_E c_A G/(1+k_A))/D_A, R_B=v_B/D_B. Then T_A=R_A(1+k_A R_B)/(1-k_A k_B R_A R_B), T_B=R_B(1+k_B R_A)/(1-k_A k_B R_A R_B). The denominator is positive by the contraction. Write a=(1+k_A T_B)/D_A, b=c_A t/D_A, d=(1+k_B T_A)/D_B. Final actions y_A=a m_A+b m_S, y_B=d m_B. Thus X_A=E[y_A²]=a²v_A+(2ab+b²)G, X_B=d²v_B, E[y_A y_B]=T_A T_B. MSE_i=1-2T_i+X_i, squared gap=X_A+X_B-2T_A T_B. Correction losses c_A(X_A-t²G), c_B X_B by orthogonality of the early projection. All quantities are rational on the frozen grid. E-D isolates early access with identical final private signals, not timing of departure.

## Full grid

3 q × 3 ell_A × 3 ell_B × 7^4 cost tuples = 64,827 scenarios, 194,481 regime evaluations. All signs computed exactly; negative/zero/positive changes.

| Contrast | MSE_A | MSE_B | gap | L_A | L_B | sum |
|---|---|---|---|---|---|---|
| E-D |64827/0/0|37044/27783/0|2790/18/62019|64750/0/77|3302/9261/52264|42314/0/22513|
| D-N |43218/21609/0|24696/40131/0|12337/21627/30863|43108/21609/110|12913/27784/24130|36537/21735/6555|
| E-N |64827/0/0|37044/27783/0|7388/48/57391|64734/0/93|8590/9268/46969|46259/294/18274|

E-D: 13,630 strict improvements of both MSE with summed loss increase; 22,439 private A loss improvements with summed loss increase. Sum increases 22,513 total, including B-MSE ties. A's loss increases in 77 cases despite improving its MSE; 74 of those also raise summed loss. This is an equilibrium comparison with publicly known access regime and endogenous opponent policy, not a violation of gross information value against fixed opponent strategies. The grid does not establish an evolved acquisition choice.

Each late-accuracy pair has 7,203 scenarios. E-D sum increases / both MSE improve and sum increases:
| ell_A | ell_B=.5 | ell_B=.8 | ell_B=1 |
|---|---:|---:|---:|
| .5 |2961/0|2747/2747|2170/2170|
| .8 |2961/0|2719/2719|2034/2034|
| 1 |2961/0|2629/2629|1331/1331|

B with ell_B=.5 has MSE=1 in all regimes; no strict improvement. Equal c controls: 3,187/9,261 sum increases, 1,918 joint strict. Equal k controls: 2,475/9,261 sum increases, 1,278 joint strict. Both k positive: 17,949/47,628, 10,830 joint strict. Both costs symmetric: 341/1,323, 170 joint strict. At matched ell_A=ell_B=.8 and both costs symmetric, 43/147 joint strict; at matched perfect observation and symmetric costs, 0/147. Thus cost asymmetry is not necessary under private late signals/hidden plans. This is a grid-supported existence claim, not a general necessary condition. The two late information sets remain asymmetric in D/E because S is only available to A.

## Plan-observability control

At ell_A=ell_B=1 both players know H, and D/N baseline agrees exactly with Macro47. On the same 7,203 scenarios, public plan E-D has 924 positive total-loss contrasts; hidden plan 1,331. Of these paired comparisons, 428 switch negative to positive, 27 positive to negative, 6 change from a zero to nonzero sign. This comparison isolates observability at perfect H (private S adds no late target knowledge), not a general comparison of the full Macro48 and Macro49 grids. A's loss is positive in one hidden-plan condition at perfect H but never in matched public-plan conditions. Do not conflate information observability and plan observability.

## Illustrative cases

Preselected prior Macro47 case q=.85, ell_A=ell_B=.8, c_A=2,c_B=5,k_A=.1,k_B=5. D to E: MSE_A .671634→.451113; MSE_B .882064→.810144; gap .049898→.351674; loss_A .803895→.510477; loss_B 1.189875→2.744323; sum 1.993770→3.254801 (+63.25%). Final information unchanged. Post-score largest positive reversal in restricted ell_A=ell_B=.8, both k positive, all cost coefficients <=5: q=.95,c_A=c_B=5,k_A=.1,k_B=5, sum 1.883417→3.959016. Post-score maximum own-loss increase: q=.85,ell_A=.5,ell_B=1,c_A=20,c_B=.05,k_A=20,k_B=5, A loss 1.608894→1.659120 while MSE .880138→.727499. These are synthetic witnesses, not effect-size estimates. 

## Reproducibility and admission

Local full scorer ran twice, JSON and gzip CSV byte-identical. 648 independent finite-type linear-system solves (8 cost tuples × 3 q × 9 ell pairs × 3 regimes) and statewise outcome equality passed. All moment identities, zero-coupling/no-information checks and 7,203 complete-observation baseline comparisons passed. GitHub scorer blob ff8f06bb67500b92a61d14320c8cf4469361330f matches final local file (only a descriptive comment was added to the executed local source to match the committed source). SHA256 adc9d3a543b3b6fcc20c3b570c6a320c7567ea5544a905d50a8281d37ccf678a. Results JSON SHA256 52ae93d5ce0a6f733293fa1611fc012a70d43ef1b64723d084aaae7f5847352c; CSV.gz SHA256 46ba8dfa78706e760bbd586dd722c7f10d2c950963287c4ff2a9b127ef74c1a6. Reproduce with python scripts/payoff_macro49_private_recourse.py macro49_results (requires already committed Macro47 model, stdlib only). Full outputs locally available and regenerated by scorer. No CI claim. Earlier biological evidence and submission HOLD unchanged. Next: explicit commitment/wait/movement choice with physical feasibility and observation opportunity. Do not treat these restricted synthetic losses as measured fitness or claim literature priority. No main merge or submission.
