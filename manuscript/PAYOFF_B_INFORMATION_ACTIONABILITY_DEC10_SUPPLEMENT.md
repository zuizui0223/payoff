# PAYOFF-B December 10 supplement (development)

Companion to PAYOFF_B_INFORMATION_ACTIONABILITY_DEC10_INTEGRATED.md. Full earlier conditional controller, continuous response and binary game limitations are retained unchanged in PAYOFF_B_INFORMATION_ACTIONABILITY_NOV29_SUPPLEMENT.md (S1). Numerical reports and exact source pins are in the December 10 evidence ledger. This supplement does not elevate a source HOLD or exploratory result to independent confirmation.

## S1. Reduced information deadline and compensated timing

For binary early/late states, set S=(1−π)C_F+π C_M and B=max((1−π)C_F,π C_M). The gross free value is [Sq−B]_+. With the declared mixture actionability r(t), direct wait cost C(t), N(t)=r(t)[Sq−B]_+−C(t); on the active differentiable branch the balance is rSq'=−r'(Sq−B)+C'. With threshold-normalized exponential learning and exponential loss of opportunity, zero direct cost, the interior peak is t*=log(1+α/β)/α. This is not an identity for the continuous-bound model. General initial-quality correction and inactive cases in the November manuscript remain applicable. With optimal later compensation c, effective wait cost is J(δ)+min_{c∈C(δ)}[K(c)+M(δ−c)]. Elapsed days are not loss. The dynamic retention λ=φ(1−hK) requires the passive dynamics and observation model; the descriptive calendar coefficient β cannot identify it. Old strategic barrier results and the smooth-response counterexample are preserved in the earlier S1.

Macro39 uses common differentiable convex posterior loss and deterministic lower bound; see theory/RESOURCE_INFORMATION_COMPLEMENTARITY.md for full proof, uptake thresholds, arbitrary-menu counterexample, and readiness plateau. The fixed-policy Wave31 sign identity does not follow from that constrained optimizer unless further assumptions about retained error are established. Arithmetic audits are not observations.

### S1.1 Restricted common-bound bridge: proof and unequal-bound counterexample

Use nested information I⊆J, m=E[H|I], n=E[H|J], E[n|I]=m and deterministic lower bound b. Set u_b=max(b,m), v_b=max(b,n), d_b=v_b−u_b. Since both u_b and v_b are J-measurable, the cross term E[(H−n)(v_b−u_b)] is zero. Hence individual risk gain

\[
G_b=E[(u_b-n)^2-(v_b-n)^2]=E[d_b^2+2d_b(n-v_b)].
\]

When n≥b the second term is zero. When n<b it is nonnegative because n−v_b≤0 and d_b≤0. With the old-informed partner initially choosing u_b, the baseline gap is zero and the new gap is E[d_b²], so 0≤ΔM_b≤G_b. For any two real numbers x≤y, max(b,y)−max(b,x) equals y−x for b≤x, y−b for x≤b≤y, and zero for b≥y. Applying this pointwise to m,n proves gap monotonicity under a common relaxation. Equality between gain and gap holds precisely when d_b(n−v_b)=0 almost surely. If both partners choose v_b after a shared refinement their gap is zero; if B already chose v_b before A's refinement, A's update changes the gap by −E[d_b²]. These claims use a shared realization of the initial (or refined) information, not merely equally accurate but independent signals.

For offset-adjusted Gaussian activity densities with common center-specific shifts and fixed variances w_A²,w_B², the product integral divided by its value at identical centers is exp(−d_b²/[2(w_A²+w_B²)]). Under unilateral refinement from a common schedule, the expected normalized integral is weakly smaller at a relaxed bound because |d_b| weakly increases pointwise. This result does not follow for arbitrary distributions from a change in mean squared gap alone. Nor does it establish a fitness effect. The fixed-profile illustration is not an empirical estimate.

When B instead has fixed bound c and shares only the original information, write w_c=max(c,m). The exact gap change is E[d_b²]+2E[(u_b−w_c)d_b]. By convexity of max and conditional expectation, k_b=E[d_b|I]≥0. Thus, for c≤b the cross term is nonnegative (w_c≤u_b), not necessarily zero. For c>b the cross term is nonpositive; the total can reverse. For fixed b, ΔM_b(c) is nonincreasing as c increases because w_c increases pointwise and k_b≥0. Example: H=110/130 equiprobable, m=120, n=112/128 equiprobable (q=.9), b=125, d_b=0/3, c=130. Old gap=25, new gap=(25+4)/2=14.5, change=−10.5; individual risk improves by 4.5. At shared b=125 the unilateral gap=4.5; at shared b=110 gap=64. This restricted analytical bridge does not subsume the post-target fixed-residual model or a game with endogenous actions. Arithmetic checks accompany this revision; no new biological data or fitted coefficients.

## S2. Environmental panel and forecast estimands

The full historical November forest and radar analyses, 49 lead-delay cells and 582 forward-year radar predictions, remain available in the November draft. For the December panel use the Macro24 primary, not the more favorable maximum site or six-site speed sensitivity. Macro25 (same 6 sites,30 target-years) shows origin-only MSE 39.091 vs 38.425 trend and 26.750 historical median; projected origin 31.625 vs 26.750 median. Macro26 fixed 14-day wait yields +13.682 realized gain, +13.245 oracle cost, +26.927 excess-loss reduction. Macro27 linear wait gain 1.34734−.53257r, crossing 2.5299; quadratic +11.83327+1.84917r, no positive pooled crossing but four site crossings. These contrast fixed policy rankings, not adapted fitness.

Macro28 four-site and Macro29 ten-site estimates are nested intermediate results of Macro30. Do not count them as extra support. At r4/offset14 final origin loss 135.2722 vs equally cost-aware climatology 88.2462 and symmetric origin 207.9824. Final waiting gains at r=.25/1/4 +3.9634/+5.9731/−5.4044, positive site counts 12/18,10/18,9/18; r4 leave-one-out [−14.1353,+1.7107]. All twelve origin-vs-climatology cells negative in pooled means, eleven all-omission negative. Climate histories and hypothetical travel assumptions are not measured cues or decisions. 66 annual QA holds remain.

## S3. Annual-cycle support, scale and environmental phase

Macro32 v3 source tables 2,314/2,019/1,918/1,989 records. Dat4 excluded from paired-stage contrast because of a different estimand and conflicting species names. Six calendar-year inconsistent records held; 1,793 valid. Macro33 has 120 records (115 individuals,7 species,10 populations); local historic vs preceding-day MSE 171.443→168.269 (fall),109.947→110.471 (nonbreeding),91.326→71.373 (spring). Chronology projection of both yields spring gain +16.905; trend sensitivity weaker. Macro34 fixed penalty slopes share information across species/populations and use identical local historical means. 491 known-population tracks with at least one prior year (256 with one,113 with two,122 with ≥3); separate 237 tracks in 37 unseen populations/13 species are species-history transfer, not within-population inference. Transfer pooled gains 28.03%,20.50%,66.06% can reflect geographic timing differences. 1,065 valid tracks unsupported by either diagnostic. Original local comparison on common120 reproduced; do not pool across stages or transfer tiers. Mean of within-population relative gains gives different results from pooled ratio.

Macro35 exact weighted orthogonal moments by species / populations within species / years within populations / records within population-year:
| Level | Fall β | Nonbreeding β | Spring β |
|---|---:|---:|---:|
| Species | .408478 | .007255 | .697953 |
| Population | .642682 | .269346 | .640004 |
| Year | .311489 | .046252 | .226885 |
| Record | .401490 | −.012998 | .330454 |

Same 95 repeated-individual records: raw slopes .305902/.383334/.198468, peer-adjusted .237958/.133491/.238239. Reference means exclude focal individual; omission sensitivities leave peer references fixed. Neither is a randomized delay experiment. Macro36 peer-adjusted residual ratios 3.189261/1.467123/.207528; temporal-memory loss differs from convergence. Wigeon pair-year POWER/ERA5 variance ratios 1.202277/1.192133, calendar variance change +2.434 each, environment change +2.365/+6.598, alignment covariance contribution +22.983/+18.185. Fixed elapsed comparison 90 rows; route-equal actual vs fixed loss 248.403/233.694 and 230.269/212.387. Individual weights reverse. Earlier registered stopover slope was −.062863 (POWER), −.024182 ERA5 not replicated; prior measurement-error sensitivities remain in separate calibration receipt. Two reconstructions are not independent birds.

Nemes four species, 92 receiver pairs, none repeated across years. Matched63 first leaf/NDVI annual anomaly coefficients −.159472/−.076464, partial R² .057191/.007652; coordinate sensitivity −.145047/+.136013; full102 leaf −.290417. Prior-year M0 vs oracle M1: common40 leaf 104.695→107.601, NDVI 115.691→104.728; full67 leaf 35.485→31.676. Common test only 2019 (38 SWTH,2 NOWA), not repeated-year validation; oracle Q includes later destination. Relative-to-phase-preservation target alignment increments −62.785/+139.933 (common), −124.283 (full leaf); full-leaf record-equal phase gain changes sign. Target not established optimum. Published spring catch-up already known.

## S4. Resource and missing outcomes

Lameris Figshare v2 archive differs from paper's roster (102 combined vs 97 experimental birds); 88 rows 2022–23, 60 release-date records, 59 dual-tagged releases, two earlier assignment discrepancies, 12 aviary-years. No verified intention-to-treat. Day14 confirmed/bounds in percent: 6h 15.625 [15.625,41.25]; 12h 21.25 [21.25,37.5]; 24h 38.75 [38.75,70.417]. 24 vs12 day7 difference +23.75, day14 +17.5, day21 0, day35 −9.167, day46 −15.417; strict-Julian day14 bounds [−5,+49.167]. Full-roster bounds [−34.821,+66.071]. Unknown is not nondeparture; these are identification bounds, not confidence intervals. Mass data 74/88 observed, supplied 14 not independently reproduced. No causal mediation. Macro40 Godwit 20 annual rows; primary coefficient contrast −.846085, LOO [−1.282187,+.256365], southern +.599381, LOO [−.171860,+1.017397], excluding Wadden predictor −.852162; non-directional interaction .041116 (partial R² .002621). Both proxies high correlation but classification differs 3 years. No search for better snowmelt proxies. Macro41 90 native duration rows; 93 daily-table IDs and discrepancies in IDs/dates/event counts; do not merge for survival. Interaction −.218259, equal-site-year −.341140, supplied elapsed −.210922, leave-year −.212164/+.249933/+.472248. Capture fuel not readiness, capture day not environmental phase. 17 joined downstream records HOLD.

Macro42 four-arm coefficient vector (−1,+1,+1,−1) for tight poor/tight rich/relaxed poor/relaxed rich. If known 0≤loss≤C, each missing positive-contrast outcome contributes zero to lower bound, each negative-contrast outcome C, with all assigned units retained. Under equal independent deletion p, expected lower (1−p)I−2pC. Noiseless scenarios I=55.5 or15.5, C=400 give expected-lower thresholds .064874/.019007. In SD2 strong case, full rejection at 32/64/128 blocks .8715/.98575/1; worst-case lower test with 5% missing .23275/.334/.46425; with10% .00375/0/0. Modest case at128 full .51625, worst-case5% 0. All 45×4,000 full cases and 90 missingness conditions retained. No biologically fitted power or sample-size advice. Tighter arm/state-specific bounds require independently validated limits; mortality may need distinct outcome.

## S5. Evidence and archive integrity

Source reports, support and exact hashes in the ledger and manifest. Synthesis rechecked existing archive CRC and SHA256, not all original model execution or permission. Raw source redistribution depends on rights. Prior manuscript, all frozen results and main retained; new version not a submission.

## S6. Numeric tables moved from the main article

**Table S1.** Eighteen-destination environmental policy loss at assumed late/early ratio 4 and offset 14; equal-destination squared-day loss, not field fitness.

| Policy | Loss |
|---|---:|
| Historical cost-aware climatology | 88.2462 |
| Cost-aware trend | 123.0873 |
| Fixed historical median | 129.6656 |
| Cost-aware origin temperature | 135.2722 |
| Symmetric origin temperature | 207.9824 |

**Table S2.** Paired calendar-stage moments, within population-year, full valid annual-cycle archive. Different moment components, not fitted controller gains.

| Stage | Retention | Output/input variance | Inherited ratio | Residual ratio |
|---|---:|---:|---:|---:|
| Fall | .401490 | 1.715347 | .161194 | 1.554153 |
| Nonbreeding | −.012998 | .713616 | .000169 | .713447 |
| Spring | .330454 | .500694 | .109200 | .391494 |

