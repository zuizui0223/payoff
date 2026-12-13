# PAYOFF-B December 13 reviewed supplement — exact scope and evidence tables

Companion to PAYOFF_B_INFORMATION_ACTIONABILITY_DEC13_REVIEWED.md. Original Dec13 supplement retained. Internal development material, not a submission. Preserve the full December 10 and November 29 supplements; their earlier identities, source panels, negative tests, and limitations are not replaced by this document.

## S1. Fixed response and constrained optimal information

In the notation of main §2.1, E[m_A delta]=0 and E[H delta]=G by nested conditional means. Expanding the squared errors gives the individual and pair identities directly; the sign when C=0 and when C=G follows algebraically. For nonnested B information, C need not lie between zero and G. These fixed residual fractions do not represent an estimated controller. Under a one-sided feasible bound b and convex differentiable posterior loss, dR_S/db=E[(g'_S(b))_+]; the richer-to-garbled relation and Jensen's inequality give the optimal-risk complementarity after integration. Strictness requires a positive Jensen gap over a nonzero interval; a common-bound relaxation does not necessarily alter an already-unclipped policy. The exact common-bound proof and unequal-bound counterexample are in the December 10 supplement S1.1. Under fixed Gaussian activity widths w_A,w_B, normalized overlap is exp(-d_b²/[2(w_A²+w_B²)]); pointwise increasing |d_b| lowers this proxy, not necessarily realized interaction rates or fitness. The earlier compensated-deadline model is a separate reduced model: D_eff=J(delta)+min_c[K(c)+M(delta-c)] on its specified compensation set. Elapsed time is not loss. The common-bound and fixed-residual models cannot be conflated with the strategic model below.

## S1.2. Primary factorial contrast and observation error

Let the two possible common lower bounds be b_r<=b_t; both are fixed independently of the state and cues. Under the same nested common prior and private refinement realization, define u_b=max(b,m), v_b=max(b,n). Under no refinement N, dates are (u_b,u_b); under unilateral U, (v_b,u_b); under identical shared S, (v_b,v_b). These are independent squared-error optimizers, not a Nash equilibrium with interaction penalties. Thus M(b,N)=M(b,S)=0 and M(b,U)=E[(v_b-u_b)^2]. Define J_M=[M(b_r,U)-M(b_r,S)]-[M(b_t,U)-M(b_t,S)]. Since |max(b_r,n)-max(b_r,m)|>=|max(b_t,n)-max(b_t,m)| pointwise, J_M>=0. Strictness is equivalent to positive probability of strict inequality in those absolute differences. This contrast is an explicit repackaging of the existing common-bound theorem into a falsifiable experimental estimand, not a new general probability or equilibrium theorem. The no-refinement control is necessary for estimating A's individual loss gain; U and S give A exactly the same date and risk under the assumed independent optimizers. In the binary witness, m=120 and n=112 or128 with equal probability; at b_r=110 the squared difference is64, at b_t=125 its mean is4.5; J_M=59.5 days². This does not describe the strategic movement game.

If measured date Y_i=a_i+epsilon_i, let eta=epsilon_A-epsilon_B. Conditional mean-zero eta given the latent dates and treatment implies E[(Y_A-Y_B)^2|arm]=M(arm)+E[eta²|arm]. The observed J_M equals latent J_M plus the same factorial contrast of E[eta²|arm]. It is unbiased under a common expected squared pairwise error across arms (or cancellation of that contrast); otherwise observed shared gaps need not be zero and treatment-dependent execution/measurement error can reverse the sign. A's individual target-risk comparison additionally requires error orthogonality to a_A-H and arm-comparable error second moments. Record repeated measurement/calibration, do not assume independent measurement error or use the zero-gap prediction directly on noisy dates. In an actual ecological experiment target dates, lags, cue likelihoods, feasible bounds and relevant interaction must be independently established; interventions changing the cue distribution or target together with b do not test this theorem.

The primary pair-level contrast should be estimated on all assigned experimental units, not selected responders. If squared observed gap is independently known to lie in [0,C] and some outcomes are missing, define the four mean coefficients (+1,-1,-1,+1) for relaxed-U, relaxed-S, tight-U, tight-S. An assumption-free lower contrast fills missing observations with 0 in positive-coefficient arms and C in negative-coefficient arms; upper contrast reverses these fills, retaining assigned denominators. Bounds are conditional on the outcome range, not confidence intervals. Do not assume C from a favorable fitted sample; justify it in advance, and handle death/undefined date as a separate outcome or explicitly defined composite. The prior Macro42 bounded-loss simulation illustrates the identification issue but is not a power analysis for this exact biological experiment.

## S2. Endogenous recourse and disclosure protocols (Macro46–49)

For H=±1 equiprobable, c_i>0, k_i>=0, define D_i=1+c_i+k_i, D=D_A D_B-k_A k_B>0. Conditional on publicly revealed H and plans, y_A-H=a e_A+b e_B and y_B-H=d e_A+e e_B, with (a,b,d,e)=(c_A D_B,k_A c_B,k_B c_A,c_B D_A)/D. Expand the given original losses to get A,B,C_0,W,V,U. A,U>0, B,V<=0, A+B>0, U+V>0, so r=-B/A and s=-V/U lie in [0,1). The early best responses p_A=(1-r)E[H|I_A]+r E[p_B|I_A] and symmetric B counterpart contract in sup norm. In the unilateral case t=1-r, p_A=t m_A, p_B=0, G=(2q-1)². The exact changes are

- ΔL_A=-A t²G; ΔL_B=Gt[Wt-2(W+V)]; Δsum=Gt[(W-A)t-2(W+V)].
- ΔMSE_A=Gt a[a t-2(a+b)]<0; ΔMSE_B=Gt d[d t-2(d+e)]<=0, strict for k_B>0.
- Δgap=Gt(a-d)[(a-d)t-2(a+b-d-e)], positive iff t c_A(1+c_B)>2(c_A-c_B).

The symmetric costs special case has u=c/(1+c), v=c/(1+c+2k), a=(u+v)/2, b=(u-v)/2, and reduced loss u(p_i-H)²+e_0(p_i-p_j)² with e_0=c²k(c+k+1)/[(1+c)(1+c+2k)²]. Hence unilateral early information increases gap and B's full loss for k>0 but reduces sum by u t²G. Identical shared versus independent early cues at the same marginal accuracy is not a matched-joint-information contrast; independent cues may contain more joint information.

For common incomplete public late observation with exogenous disclosure of all supplied early cues, the public posterior m replaces H in the late action and E[m|I_i]=E[H|I_i]. The early best responses are unchanged. A metric with perfect-observation value Z has imperfect-observation value Z+(1-v_m)f, v_m=E[m²]. For MSEs f=1-(a+b)² and 1-(d+e)²; for gap f=-[(a+b)-(d+e)]²; for individual losses f=1-(A+2B+C_0) and 1-(W+2V+U). Same terminal information gives the same correction in early versus delayed disclosure, so it cancels. The added-information comparison to no early cue is different.

For permanently private late cues and hidden plans, F_i includes I_i. An unobserved initial deviation cannot alter the opponent's late policy via a signal. Eliminating the initial plan by p_i=E[y_i|I_i] from D_i y_i=E[H+k_i y_j|F_i]+c_i p_i gives a contraction with maximum modulus (k_i+c_i)/D_i<1. With binary sign symmetry and conditional independence, T_j=E[Hy_j] and E[y_j|F_i]=T_j E[H|F_i]; the two-dimensional linear solution and all moments are given in Macro49's result report. These results do not apply to a signaling game with observed private-plan deviations.

| Model/contrast | Joint improvement of both MSEs with increased sum | Controls and bounds |
|---|---:|---|
| M46 symmetric unilateral vs none |0/245|sum decreases in all; B loss increases in 210, ties 35|
| M47 asymmetric unilateral vs none |1540/12005|1190/8820 both k positive; 35/1715 equal k; 0/245 symmetric|
| M48 early vs delayed common disclosure |1540/12005 at each late accuracy|exact cancellation; compared to no S instead, 795–1540|
| M49 early vs delayed permanently private |13630/64827|10830/47628 both k positive; 43/147 symmetric at late .8/.8, 0/147 at 1/1|

M49 summed loss increases in 22513 cells including B-MSE ties; A's own loss increases in 77 despite its MSE improvement. This is an equilibrium comparison with access regime common knowledge, not violation of the individual gross value of information against fixed opponent policy. At complete late observation, matched public-plan versus hidden-plan positive-sum counts are 924 and 1331 out of 7203; observability matters. M47–49 counts are not a common sampled parameter distribution or independent ecological data.

## S3. Movement, late observations and robustness (Macro50–53)

The finite game in main §2.3 has 18 deterministic policies per player initially and 26 after adding single day-2 observation. In each regime a pure profile is a best response for both players against all alternative policies, including a mode/date change and both signal-contingent dates. Potential existence holds for positive k; if one k is zero, solve its independent best response then the other's. No mixed equilibria enumerated. Sum-minimizing comparator is ex ante feasible deterministic joint policies, not a clairvoyant planner. Define L*(m) minimum at fixed mode pair m, L* global minimum: excess loss=(L*(m)-L*)+(L-L*(m)). This is not a literal path-cost decomposition.

Table S1. Fixed day-1 accuracy .75→.90 at indicated locations (M50); each treatment has 1296 tuples, of which 729 reciprocal. Any/all means any/all Cartesian pairs of baseline and treated pure equilibria satisfy the strict joint reversal.

| Improved cue | Any / all, full grid | All, reciprocal |
|---|---:|---:|
| A moving |297 / 0|0|
| A waiting |262 / 0|0|
| Both moving |621 / 150|6|
| Both waiting |905 / 248|0|
| A moving, B waiting |657 / 165|6|

Most full-grid robust cases have one zero k; equal-k and both-zero controls have no robust joint reversal. M51 exact local certificate verifies 34 strict alternative losses at the target profile and one strictly profitable deviation at each of 323 other profiles, per regime; plus one loss-sign and six domain inequalities. For affine g, positivity follows from g(x0)-r||grad g||_1>0. All 721 constraints certified at r=.005 and all 64 vertices independently checked. This is a local existence proof around a known witness, not general uniqueness or a largest region.

Table S2. Expanded day-2 observation and exact fee boundaries (M52–53). Each setting includes 729 reciprocal cost tuples; all-equilibrium joint reversal count is zero at fee zero. Only six previously known cost tuples regain the strict conjunction for any nonnegative fee in each setting. At each threshold equality is excluded.

| q_D2/q_W2 | Any reciprocal reversal, phi=0 | Fee threshold range, original six | Center threshold |
|---|---:|---:|---:|
| .90/.90 |514|.275|.260|
| .90/.95 |550|.275|.260|
| .90/1 |544|.275–.375|.375|
| .95/.90 |490|.3875|.3725|
| .95/.95 |490|.3875|.3725|
| .95/1 |520|.3875|.3725|
| 1/.90 |487|.500|.485|
| 1/.95 |493|.500|.485|
| 1/1 |477|.500|.485|

For a fixed pure profile, L_i(phi)=l_i+phi d_i (d_i=1 for late observation). Same-date deviations require nonnegative loss differences independent of fee; early actions require phi>=l_i-min_late(l_i alternative), late require phi<=min_early(l_i alternative)-l_i. All profiles' intervals are intersected with phi>=0. For each baseline/treatment equilibrium pair, failure occurs wherever either MSE does not decrease or the affine total-loss difference is <=0. Union all such intervals; complement gives the exact all-pure-equilibrium sign region with endpoints/ties included in failure. At the known center the obstruction for q_W2=.90 or .95 is a baseline late-moving policy A:(3,4) against B early-wait:(3,4). Its comparison against switching A to constant day 3 gives phi*=2q_D2-1.25+k_A(.5q_D2-.25)-1.5s_A. For q_W2=1 the robust boundary can precede elimination of all late equilibria. Fee-included and fee-excluded sign regions agree on the scored grid, not in general. Equal day-1/day-2 accuracy within each mode yields equivalent equilibrium outcomes: late moving is duplicated, late waiting weakly dominated by matching early dates, verified in 1458 reciprocal games. No actual information cost, optimal stopping time, or resource effect estimated.

### S3.1. Aggregate loss weighting and scope of the robustness claim

At the certified Macro51 center, baseline individual losses=(1.25,1.25), treated=(.92,3.64). The difference in L_A+omega L_B is -33/100+(239/100)omega, positive iff omega>33/239, zero at equality. Positive scaling of an entire individual loss leaves its own preference order, best responses and pure equilibrium set unchanged. It does not preserve a fixed equal-weight aggregate ranking. With both MSEs .7 versus1, the conjunction with aggregate loss increase is thus specific to the declared weights. There is no Pareto improvement or Pareto worsening of one profile relative to the other; A's specified loss decreases and B's increases. Across the certified radius .005 box the individual loss changes remain of opposite signs because Delta L_i=-.55+.18k_i+.5s_i and the maximum deviation from the center in either change is .0034. In particular this is not an ecosystem-fitness theorem or an empirical comparison of species fitness scales.

The free-late control is defined by the *negation* of the universal conjunction: there exists a baseline–treatment pure-equilibrium pair for which at least one MSE does not strictly decrease or the equally weighted sum does not strictly increase. An example in the previous Macro52 report has additional baseline MSEs (.7,1), total5.015, compared with treated (.7,.7), total4.56. This blocks robustness even though the old WW baseline (1,1;2.50) remains and reverses. The result need not imply a Pareto superior or globally optimal equilibrium. No frequency of natural failures, equilibrium-selection distribution, or mixed-equilibrium result is supplied.

## S4. Earlier data and interaction-level boundary (Macro43–45)

The full December 10 and November 29 supplements and evidence ledgers retain their earlier 18-site, radar, forest, 78-species calendar, wigeon, Nemes, resource and factorial-design results. In particular, negative origin-versus-climatology means in all twelve cost/offset cells, incomplete annual QA support, weak fuel/capture and godwit moderation, alternative weighting and source holds must not be omitted. The proposed four-arm missingness sensitivity with bounded loss C gives expected lower bound (1-p)I-2pC under equal independent deletion, not a natural recruitment result.

M43 uses the same 19 years,40 site-years for mean/trend references and two co-consumers; only two years have all three sites. Great/Blue Tit local mean-reference gains +2.192937/-1.272761, trend +2.354424/-2.625994. Paired contrast +3.465698/+4.980418 with positive fixed-reference year-omission ranges; separate primary signs can cross zero. Local squared variance cost and covariance credit are separate; full historical-phase gain percentages are smaller than local-component percentages. M45 reuses the same aggregate: 17/19 annual pair gaps point identified, remaining two bounded by unknown residual directions. For A's unilateral observed-local-schedule restoration, equal-year mean [-2.281332,.182454], trend [-1.656963,-1.236902] days². Trend omission envelope [-1.921866,-.246825]. No information intervention, no direct positive sign. M44 Loughnan archive 1803 phenology rows, missing locality/interaction keys and model output; external pair transfer HOLD. Separate snow90 data: 18 plant series,1304 site-year-taxon rows,12 sites,47 years; 17 positive covariance,12 negative mean gains under year weighting, 12 negative across all four weighting/reference schemes; primary complete snow disappearance HOLD, bird taxonomy join HOLD. Not a prey/cue measure or an independent replicate of the paired-consumer result.

## S5. Wigeon staging budget and calendar/environment separation (Macro54–56)

M54 exact published plover data manifest pinned, raw CSV request HTTP401, no analyzed rows. One caption-derived non-flight accounting example is not population evidence; leave out of main results. M55 use 32 first-to-final admitted staging chains in 28 birds, exclude terminal dwell; if interstage durations fixed and observed dwell is the only adjustable component, remaining dwell C is an optimistic upper bound on compressible time and residual delay >=max(0,delta-C). No estimate of physiological minimum. For elapsed fractions 0/.25/.5/.75/1, median C0 days=34.78/26.12/16.30/7.89/0; C1 retaining up to 24h of every remaining staging interval=30.13/22.06/13.51/6.64/0; half-removable C50=17.39/13.06/8.15/3.95/0. Seven-day sufficient counted budgets at .75: 19/15/4 of32. Mean retained C0 ratio .7368/.4744/.2093 at fractions .25/.5/.75 vs .75/.50/.25 reference. No abrupt-collapse proof.

M56 90 later transitions (11 birds,12 stage pairs,17 pair-years; 84 in2019,6 in2020); 128 first-year and six insufficient prior-bird cases unscored. Past references equal year then row; initial row-equal implementation failed M36 replay and was corrected before admission. All support unchanged. Within-pair-year slope of staging on calendar anomaly -.218783, interstage -.000567, total -.219350; bird-equal total -.178212. Pooled pair-equal total -.112558. Environmental phase slopes do not robustly retain negative sign across weights and omissions. Part-whole timestamp error is unresolved.

| Weight/surface | Fixed phase loss | Actual phase loss | Calendar gain | Staging I | Interstage I | Total I |
|---|---:|---:|---:|---:|---:|---:|
| Pair POWER |233.694|248.403|-8.050|-6.382|-.276|-6.658|
| Pair ERA5 |212.387|230.269|-8.050|-11.221|1.389|-9.832|
| Bird POWER |246.391|238.839|-5.215|12.536|.230|12.766|
| Bird ERA5 |267.847|265.890|-5.215|5.980|1.191|7.171|

All losses and increments days²; I is extra gain relative to calendar gain, not total phase gain or causal actuator effect.

## S6. White stork source and distinct geographic outcomes (Macro57–60)

Original published counts (natural/control/delayed) are tagged N=40/19/40; classified distance n=23/12/32; >200km 23/12/15; >3000km 7/2/0; common-segment completers 36/17/15; published conditional median duration 3.0/3.1/1.2d; first-year survivors 13/6/23. No linking of these sample margins. Published classification bounds [x/N,(x+N-n)/N] give delayed-control >200km [-62.5,-5.66] pp, >3000km [-47.37,+9.47] pp. Not confidence intervals. M58 enumerates all admissible joint margin tables, with documented <=2d fast counts 8–14 delayed; fast+classified nonfar 0–14 unrestricted or 7–14 if the seven source-described shared exclusions apply to both samples. Contrast with control remains sign-unidentified even under shared exclusion. These are conditional logical bounds, not raw linkage. 2019–2020 delayed migration difference [40,80]pp on full denominators, not causal year effect.

M59 raw-GPS acquisition verifies four original archives plus exact reference tables. Natural group contains later cohorts and is excluded from raw scoring. First-fix passage is not source GPS-burst-end passage. Roster counts match but individual membership equivalence not established. Group mean timing gap shrinks by 1.533358d from25.000821 to23.467463; equal-year duration difference -.273288. Conditional medians 3.097870/1.971169. 10 delayed fast completers and 5 other completers all lack observed <40N through Jan31, so the pattern is not specific to fast birds. Median valid observed days 64/365 (control/delayed), last observation on/after Jan31 6/19 vs25/40; these do not measure survival.

Table S3. M60 all-roster documented reach count (control/delayed), fixed calendar cutoffs, same daily reductions. Strictly below latitude.

| Deadline | 47.5N | 44N | 40N | 35N | 30N |
|---|---:|---:|---:|---:|---:|
| Aug31 |19/0|15/0|4/0|1/0|0/0|
| Sep30 |19/27|17/15|9/0|6/0|2/0|
| Oct31 |19/27|17/15|10/0|7/0|2/0|
| Nov30 |19/28|17/15|10/0|7/0|2/0|
| Dec31 |19/29|17/15|10/0|7/0|2/0|
| Jan31 |19/29|17/15|10/0|7/0|2/0|

Actual geographic reach bounds with every unobserved hit unknown [x/N,1]. Conditional bounds replace upper endpoint by (N-v)/N when v nonhits satisfy assumed reliable observation coverage (first by Aug31, observed at/after deadline, maximum successive observed-date gap <=1/7/14 days), and no unobserved visits before/between fixes is additionally assumed. At primary Oct31 <44N, v_control=0, v_delayed=15 for each gap rule; unconditional difference [-.625,+.105263], conditional [-.625,-.269737]; equal-year conditional [-.625,-.275]. Jan31 conditional [-.625,-.169737]. Across 30 dependent cells, zero strictly negative upper bounds without assumptions, 23 under each coverage assumption. Erasing observed Oct31 gap requires >=21 extra delayed successes even if no extra control hits; at least11 of15 coverage-supported negatives must be missed if all10 other unknowns hit. No proof of true nonreach, goal failure, winter site, survival or ecological optimality. No separate independent replication among M57–60.

## S7. Reproducibility and figure material

All new source reports and exact Git blobs indexed in the companion evidence ledger. Source-derived statements retain their sample units and status. Prior tests and raw inputs remain untouched. All numerical anchors in this draft come from prior admitted results; no new raw-to-result replay or formal meta-analysis is implied. The proof certificate and complete synthetic grids regenerate from committed scorers. Empirical archive IDs may expire; durable review-accessible source retrieval/rights and locally delivered scorers must be packaged and independently tested. Figure plan uses four items, not rendered publication graphics. Independent author review and journal policy clearance remain prerequisites.
