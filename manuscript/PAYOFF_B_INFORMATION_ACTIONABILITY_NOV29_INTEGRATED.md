# When better information worsens seasonal synchrony: forecast asymmetry and ecological recourse

**Paper 2 — integrated theory-led candidate, 29 November 2026.** Revision of the November 25 working candidate (#425), incorporating Wave 31 and executed forest/radar sensitivity analyses (#428–429). The American Naturalist remains a proposed venue, not a submission decision. Earlier candidates, frozen primary estimands and source branches remain intact. Exact conditional theory, synthetic audits, environmental prediction diagnostics, behavioral associations and published anchors are distinguished throughout.

## Abstract

Better environmental forecasts need not improve synchrony among interacting organisms. We separate the timing of information acquisition from its usability and subsequent corrective opportunity. Under a common seasonal target, nested refinement of one partner's conditional-mean forecast and fixed residual fractions after correction, we derive an exact contrast: the same innovation that reduces individual timing error can increase squared interpartner mismatch, unless the other partner shares the innovation or retains sufficiently little error. This is a conditional fixed-policy result, not an equilibrium or demographic effect. Exploratory reanalysis of 104 North American forest green-up links shows that apparent out-year forecast savings depend on observation latency and the timing of the hypothetical decision. Across 49 lead-delay scenarios, the contribution from decisions before realized target onset changed sign, with a positive region at short assumed latency and intermediate lead times. In an independent radar source, green-up added no held-out prediction gain in four forward-year passage-deadline scenarios, even when every deadline preceded median passage. Within 38 mule deer, later departure phase was associated with shorter stopovers, but calendar and phase effects could not be separated. These results delimit, rather than establish, a natural information-by-recourse mechanism. The theory predicts that reducing shared forecast error asymmetrically can disrupt synchrony and specifies the independent measurements and experimental contrasts needed to test this prediction.

**Keywords:** phenological mismatch; ecological interactions; migration; information; actionability; seasonal timing.

## 1. Introduction

Seasonal matching requires both an appropriate target and an ability to reach it. A migrant that reaches a resource peak may have departed at the appropriate time, or it may have departed early or late and subsequently altered its movement. A plant that correctly detects early spring may nevertheless flower before a partner becomes active. These examples illustrate why the timing of the final event does not alone diagnose the mechanism of adaptation.

Remote environmental information, optimal migration timing and changes in the value of cues along migratory routes are established problems (Bauer et al. 2008; Kölzsch et al. 2015; Torstenson and Shaw 2025). Migration speed and stopovers can compensate for initial phenological error (Ortega et al. 2023; Dossman et al. 2023). We do not claim discovery of these phenomena. Instead, we ask when information that could guide a seasonal response becomes useful relative to the time at which the available actions are constrained, and how differences between interacting actors convert this individual problem into an ecological mismatch.

This distinction changes the simplest climate-change prediction. A geographical correlation may increase without increasing the marginal forecast value of a cue, or the cue may be observable only after the focal event. Conversely, an organism that initiates movement under uncertainty may retain opportunities to adjust later. The two situations cannot be ordered by initial cue quality alone.

Our theory links three distinct questions: whether information can be used before commitment, whether an asymmetric improvement in usable forecasts changes pairwise timing, and whether subsequent correction attenuates or reverses that effect. Standard value-of-information, cue reliability, phenological mismatch, reaction norms and optimal-stopping results are prior art. Our narrow contribution is an explicitly conditioned sign reversal for an individual forecast improvement as a function of the other partner's information overlap and retained timing error, alongside a separate reduced actionability model. A binary strategic barrier is not required for this result and is examined only as a restricted supplementary model. The environmental and animal reanalyses evaluate separate observables; no single ecological causal sequence is identified.

## 2. Theory

### 2.1 Information has value only while a response is possible

Let the future state be early or late, with prior probability \(\pi\) of early. False-early and missed-early action losses are \(C_F,C_M>0\). For a binary symmetric signal of accuracy \(q\geq1/2\), define \(S=(1-\pi)C_F+\pi C_M\) and \(B=\max((1-\pi)C_F,\pi C_M)\). With a free option to ignore a signal, the gross gain of the state-contingent policy relative to the best prior-only action is

\[
V_A(q)=[Sq-B]_+.
\]

The reduced waiting model assumes that a fraction \(r(t)\in[0,1]\) of that gain can still be realized at time \(t\), and that acquiring or waiting for the cue costs \(C(t)\). The net benefit relative to an unchanged outside option is \(N(t)=r(t)V_A(q(t))-C(t)\). This multiplicative factorization is a model assumption, not an identity for arbitrary biological response spaces. Free optional information has nonnegative gross decision value at fixed actions; the cost or loss of actions, rather than information itself, can make waiting unattractive.

On the branch \(Sq>B\), any differentiable interior stationary point satisfies

\[
rSq'=-r'(Sq-B)+C'.
\]

With no direct waiting cost and \(q(t)=q_{\rm init}+\Delta q(1-e^{-\alpha t})\), \(r(t)=e^{-\beta t}\), \(\alpha,\beta>0\), define \(A=S(q_{\rm init}+\Delta q)-B\), \(D=S\Delta q\), and constrain the cue trajectory to \([1/2,1]\). If \(A\leq0\), no finite action has positive net benefit relative to the outside option. If \(A>0,D=0\), immediate use is optimal. Otherwise a maximizing time with positive value is

\[
t^*=\max\{0,\alpha^{-1}\log[(\alpha+\beta)D/(\beta A)]\}.
\]

Only when \(Sq_{\rm init}=B\) and \(\Delta q>0\) does this reduce to \(t^*=\alpha^{-1}\log(1+\alpha/\beta)\). In that threshold-normalized case the value is zero initially, strictly positive at intermediate times and tends to zero as opportunities vanish. A fixed positive cost below its maximum therefore yields a finite profitable-use window. Faster loss of actionability moves the optimum earlier even at the same learning rate. This is a conditional consequence of the exponential model, not an assertion that all biological deadlines have this form. The general optimum correction follows the October S4 mathematical note (#335).

A raw departure delay also need not measure its effective cost. The single-commitment formulation \(D_{\rm eff}(\delta)=J(\delta)+\min_{c\in\mathcal{C}(\delta)}[K(c)+M(\delta-c)]\) distinguishes irreversible waiting loss \(J\), compensation cost \(K\), and residual delay loss \(M\), subject to a feasible correction set. Two individuals with different correction budgets can rank differently in elapsed delay and effective cost.

### 2.2 Improving one forecast can increase mismatch without a strategic barrier

Let \(H\) be a square-integrable common seasonal target in days, with independently established fixed species-specific optimal lags subtracted. Let \(I_A\subset I_A^+\) be nested precommitment information sets for A and \(I_B\) the fixed information set for B. The model forecasts \(m_A=E[H\mid I_A]\), \(m_A^+=E[H\mid I_A^+]\) and \(m_B=E[H\mid I_B]\) are calibrated conditional means, not assumed animal beliefs. Write \(\delta=m_A^+-m_A\), \(G=E[\delta^2]\), and \(C=E[m_B\delta]\). Orthogonality gives \(E[m_A\delta]=0\), \(E[H\delta]=G\), and \(G=E[(H-m_A)^2]-E[(H-m_A^+)^2]\geq0\). Thus \(G\) is incremental forecast skill in squared days, not correlation or binary signal accuracy.

For the special case of subsequent ideal common-target correction, set \(Y_i=H+\alpha_i(m_i-H)\), where fixed \(0\leq\alpha_i\leq1\) is the residual error fraction. A fraction of one means no correction; zero means perfect correction. The intervention changes only A's precommitment forecast, not the target, B's forecast, gains, correction costs or information timing. Let \(M=E[(Y_A-Y_B)^2]\). Since \(Y_A^+-Y_A=\alpha_A\delta\),

\[
\begin{aligned}
\Delta M&=2\alpha_A E[\delta(Y_A-Y_B)]+\alpha_A^2 G\\
&=\alpha_A(2\alpha_B-\alpha_A)G-2\alpha_A\alpha_B C,\\
\Delta E[(Y_A-H)^2]&=-\alpha_A^2G.
\end{aligned}
\]

When \(I_B\subseteq I_A\), \(C=0\). For \(G>0,\alpha_A>0\), mismatch increases if \(\alpha_A<2\alpha_B\), decreases if \(\alpha_A>2\alpha_B\), and is unchanged at equality. With equal positive residual fractions, the increase in mismatch is exactly the reduction in A's own squared error. If \(I_A^+\subseteq I_B\), then \(C=G\) and \(\Delta M=-\alpha_A^2G\), regardless of B's residual fraction. Outside these nested cases no general bound \(0\le C\le G\) is assumed; the full covariance term determines the sign. If \(G=0\) or \(\alpha_A=0\), the contrast vanishes. Removing shared forecast error can thus remove synchrony, even without a discrete strategy switch.

For an illustrative fixed-policy payoff \(U_i=-E[(Y_i-H)^2]-k_iM\), with common units, fixed costs and nonnegative mismatch weights, \(\Delta U_A=\alpha_A^2G-k_A\Delta M\) and \(\Delta U_B=-k_B\Delta M\). In the equal-retention, \(C=0\), common-\(k\) case, \(1/2<k<1\) yields A's improvement but negative summed payoff. This is neither a Nash-equilibrium comparative static nor observed fitness. Free optional information at fixed action sets remains nonnegative in gross individual decision value.

Figure 1 illustrates the two nested-information cases. An exact finite-state arithmetic audit over 65 strict A refinements, 16 B information masks and 25 residual-fraction pairs (26,000 contrasts) agreed with the identity to maximum discrepancy \(2.13\times10^{-14}\) squared days (Wave 31). In a synthetic witness with \(G=9\), \(\alpha_A=0.8\), and \(C=0\), changing \(\alpha_B\) from 0.8 to 0.4 to 0.2 changes \(\Delta M\) from +5.76 to 0 to -2.88 days squared; if B already knows the innovation, the change is -5.76 at \(\alpha_B=0.8\). These are model illustrations, not prevalence or ecological shifts.

### 2.3 Recourse links commitment to realized timing

The ideal correction signal \(H\) is a limiting case. With unchanged additive correction noise \(\nu_i\), the mismatch contrast gains \(2\alpha_A E[\delta(\nu_A-\nu_B)]\); changed gains, targets or costs require different contrasts. The dynamic conditional-mean phase retention \(\lambda=\phi(1-hK)\) of the earlier controller is not automatically \(\alpha_i\); nor is the reduced actionability factor \(r(t)\) a fitted residual fraction. We preserve the dynamic controller and binary coordination game in Supplement S1. Wave 26 shows that the historical anchored negative-joint-payoff witness is not robust to smooth partial responses; centered models can still exhibit partner losses and fixed acquisition fees can restore local barriers. The main sign result here requires neither a strategic barrier nor an evolutionary trajectory.

## 3. Evidence design and scope

We distinguish (i) exact conditional results, (ii) synthetic demonstrations, (iii) exploratory original-data analyses, and (iv) published anchors. Our evidence units differ among modules; no omnibus effect, shared latent parameter or cross-module causal path is estimated.

The primary environmental module uses the satellite-only forest file of Amaral et al. (2025), excluding species-conditioned range masks linked to eBird. It pairs each target with the nearest strictly southern valid cell within 800 km, yielding 104 links from 106 forest cells and 88 source-cell blocks over 2002–2017. Signed within-window detrended correlations, rolled-forward target-year error and hypothetical observation availability are distinct estimands. The availability analysis sets the decision date to the training-only target prediction minus lead L, with completed source green-up usable only if its date plus assumed reporting delay D is no later than that decision. The original 7+7 scenario is reproduced; the extension fixes L = 0, 3, 7, 10, 14, 21, 28 and D = 0, 1, 3, 7, 10, 14, 21 days before the new evaluation. The same 624 rolling forward predictions (312 per period) and M0/M1 fits are reused. Gate eligibility depends on L+D, but whether the hypothetical deadline precedes realized target onset depends on L separately. We decompose realized error saving into pretarget and post/on-target contributions divided by full-period baseline squared error; target truth enters only this post-scoring audit. The pretarget contribution is not a deployable forecast policy or an estimate of G in Section 2.2. Paired resampling of 88 source-cell blocks (10,000 draws, common across scenarios) yields pointwise intervals, not multiplicity-adjusted simultaneous inference. All 49 conditions are reported. MODIS reconstructed phenology and assumed reporting delays are not measured real-time access.

The independent radar source (Adams et al. 2025) contains 828 complete station-years from 53 stations, 2003–2018. The earlier leave-entire-year-out model used retrospective temperature and green-up; its negative result is retained along with descriptive q10/q50 chronology. The new forward-only audit trains on years 2003 through the year before each held-out year (2008–2018; 582 station-years). A primary hypothetical deadline is predicted q10 from past site and year data; the baseline median passage q50 prediction uses site and year. A distinct retrospective landmark uses actual q10 in both baseline and augmented models. The augmented model additionally uses green-up only if it passes the corresponding deadline with assumed report delay 7 days (primary) or 0 days (sensitivity); otherwise baseline is retained. Actual q10 is a whole-season quantile, not an operational real-time landmark. The unresolved green-up day -27 remains unknown and receives baseline fallback when held out; it is excluded from matched model training. We report equal-year MSE savings and pointwise paired year-bootstrap intervals (10,000 draws). Post-scoring comparison of deadline with actual q50 is a validity audit, not a fitting variable. All analyses within a source are post-open explorations; no individual bird choice, cue access, or recourse is measured.

The animal module uses original Ortega et al. (2023) source data, with individual and year fixed effects on stopover days and signed departure phase for 100 complete animal-years of 38 repeatedly observed deer. Missing stops are missing, observed zero stops are retained, and uncertainty is conditional on observed years, via 10,000 whole-animal bootstrap draws. The amended fixed-effect design allows component-specific intercept normalizations after a structural support failure but before coefficient estimation; the analysis remains exploratory. The same-source departure calendar versus phase model was screened before a new coefficient was opened.

An additional Usui et al. (2017) meta-analysis robustness result is eligible as a *provisional* supplementary comparator only: the known eBird-derived and one unverified source have been excluded from the 13-study within-study subset. Full remaining source-policy review is required before promotion to the main submission. Previously frozen eBird-conditioned V8 and pooled E6 values remain in historical provenance, not active evidence.

## 4. Results

### 4.1 Environmental predictability and information available in time are different

Mean source–target detrended green-up correlation increased from 0.79859 to 0.87916, with a change of +0.08057 (source-cell block 95% interval +0.02410 to +0.13913). This is a restricted geographical forest sample, not a global trend or a biological migration response.

In rolled-forward held-out target years, adding completed same-year southern green-up to a target-calendar model reduced squared prediction error by 74.54% in 2002–2009 and 59.94% in 2010–2017. The difference in relative skill (-0.14608, interval -0.31459 to +0.02572) was uncertain; absolute prediction errors improved in both models. This is a source-event oracle comparison, not necessarily information an animal can use.

With the illustrative seven-day lead and seven-day reporting-delay gate, apparent savings were 0.1606% and 22.0806%. In the later period, 21.9909 percentage points of the latter came from post/on-target decisions, and only 0.0896 points from pretarget decisions (early pretarget contribution 0.0502 points). The change in pretarget contribution was +0.0394 percentage points (pointwise interval -1.720 to +1.485). A separate binary event-not-yet-observed sensitivity did not establish a change between periods (late-minus-early skill -0.11014, interval -0.25963 to +0.02295).

The full 49-cell surface changes the interpretation of the single illustrative condition (Figure 2). For assumed delays of 0, 1 and 3 days, and leads of 7, 10 and 14 days, each late-minus-early pretarget contribution was positive with a pointwise interval above zero. At 10-day lead and zero delay, the contribution was 0.201% early and 24.796% late (+24.596 percentage points, interval +17.936 to +32.181); 11/312 and 96/312 observations respectively were both eligible and pretarget. This is the descriptive grid maximum, not an independently estimated optimal commitment time. Across all scenarios, 10 intervals lay above zero, 7 below zero, 8 other intervals overlapped zero and 24 were degenerate zeros with no eligible source observation. These correlated scenario counts are not 49 independent tests. In the late zero-delay slice the contribution was -1.850%, -4.702%, +10.050%, +24.796%, +17.295%, 0% and 0% as lead increased. The surface separates too-late decisions from too-early availability failure under a fixed prediction policy. It does not estimate retained biological actionability, operational MODIS latency or an animal optimum.

Radar supplies an independent data source and a different prediction target, not replication of the forest design. Of 828 complete station-years, 455 had green-up before q10 and 739 before q50 (logical bounds 54.95–55.07% and 89.25–89.37%). Adding retrospective mean green-up to a site/year/temperature baseline previously gave no robust held-out gain: -0.019460 days squared (interval -0.095294 to +0.049598).

In the new forward-only audit, all 582 deadlines in each scenario preceded actual q50. Yet mean year-MSE savings were negative in every scenario. With the predicted q10 calendar deadline, 244/582 source observations were eligible at seven-day delay and 311/582 at zero delay; gain was -0.047861 days squared (interval -0.109844 to -0.000050) and -0.055423 (-0.125179 to -0.000144), respectively. At actual retrospective q10, eligibility was 260/582 and 319/582, with gains -0.026551 (-0.060100 to +0.002884) and -0.031903 (-0.071993 to +0.004887). The two stage-based intervals include zero, and calendar upper bounds are only narrowly negative; year dependence and the small number of test years limit inference. These are no-positive-gain results, not evidence that vegetation information harms birds. All post-target gain components were zero. Temporal availability alone cannot explain the absence of incremental prediction in these designs. The forest and radar metrics must not be pooled.

### 4.2 Within-individual behavior is associated with initial phase error

Within repeatedly observed mule deer, later departure phase was associated with shorter stopovers (slope -0.689113 stopover days per day of later phase; animal-bootstrap interval -0.815051 to -0.572581). A ten-day later phase was associated with 6.89 fewer stopover days. All eight leave-one-year-out coefficients were negative. The later source cohort accounts for 97.962% of identifying exposure variation.

This strengthens the within-individual robustness of the published compensation association, not the discovery of compensation itself. A same-sample screen for a joint calendar-day and departure-phase coefficient had VIF 16.53673, exceeding the frozen maximum of 10; the joint coefficient was not fitted. Therefore a calendar schedule cannot be ruled out. Descriptive phase convergence in the published 152 animal-years/72 individuals is compatible with correction, but neither perceived error nor fitness-scale recourse is identified by these observations.

### 4.3 Interacting partners differ in seasonal response

Published Burgess et al. (2018) bird–caterpillar timing slopes below unity (0.510, 0.515, 0.348 for blue tit, great tit, pied flycatcher in the source reconstruction) and Samplonius et al. (2018) resident–migrant laying-date separation (0.94 days per decade across 10 nest-box schemes) motivate the predicted asymmetry. These are published interaction-level timing patterns, not novel PAYOFF results or fitted controller retentions.

These published anchors do not identify common-target forecast innovation or independently calibrated correction fractions. The provisional E6 comparator is supplementary only, pending complete provenance review (Supplement S1).

## 5. Discussion

The central conditional result is that improved individual tracking and improved synchrony need not coincide. When both partners initially share forecast error, improving one forecast alone can remove the common component and increase their separation. Whether that separation persists depends on downstream correction and the other partner's information overlap. This differs from the claim that more information is intrinsically harmful, and from a binary coordination trap. The conditional-mean projection identity itself is established mathematics; the ecological specialization and testable sign boundary are the proposed contribution, pending complete novelty review.

The data distinguish three prerequisites that are often conflated: potential environmental predictability, temporal availability at a declared decision, and incremental predictive value for a target. In forests the potential cue is informative and the pretarget component depends strongly on hypothetical lead and delay; radar shows no additional predictive gain under a pre-median-passage gate. These are different targets and units, not a cross-taxon effect-size comparison. The intermediate lead peak in the forest surface arises from source-event availability and retrospective timing classification, not independently measured loss of behavioral options or the theoretical actionability maximum. Deer show a correction-associated behavior, but the phase-specific explanation is not identified. None of these modules observes nested animal information, the independently calibrated residual fractions, or the sign of a natural pairwise mismatch intervention.

Local sensing and mobile correction are independent axes, not taxonomic constants. Plants may extend or repeat flowering, whereas mobile animals can face severe energetic or route constraints. This motivates comparison of resident–migrant and plant–pollinator interactions on a common target coordinate rather than interpreting movement distance as recourse. Actual ecological effects require interaction windows, costs and demographic outcomes, not merely timing differences.

A discriminating test randomizes early forecast refinement for A and independently assigns later correction opportunity for B, with unchanged information, sham cue, and B-already-informed/shared-refinement controls. Prespecify the common target and optimal lag independently, calibrate cue discrimination and use, and estimate the correction fractions in a separate perturbation or independent sample. Evaluate final squared timing differences at independent pair/colony/site-year units and estimate G and C using predecision information evaluated out of sample. Under the nested-old-B condition and positive G, the contrast should cross zero at the stated residual-fraction boundary; if B already contains the innovation, the contrast should be nonpositive. If the later signal is not a common-target correction or changes the target/gains, the exact model is not the correct estimand. A direct payoff test requires separate actual outcomes. The proposed #412 colony-randomized bumblebee assay is prospective and does not yet implement all of these partner-specific manipulations.

The principal limitation is that no direct natural information-by-recourse or wave31 sign test is identified. The frozen barnacle-goose V7 q × geometry-U remains unestimated because source annual onset series and region assignments are missing; U is not a fitness-scale recourse measure. The separate factorial recruitment meta-analysis (#427) has zero eligible primary studies and the original Pardikes file remains HTTP 401 HOLD. The registered wigeon prediction was unsupported, historical hysteresis prerequisites failed, and Scottish prey specificity was not established. These limits and the conditional continuous-response robustness result are retained. We therefore present a theory-led article with empirical diagnostics, not a confirmed universal adaptation mechanism.

## 6. Conclusion

Seasonal organisms can become individually more accurate while becoming less synchronous. Under the stated ideal correction model, information overlap and residual error govern the direction of that contrast. Forest and radar diagnostics show why predictive relationship, timing and incremental value must be measured separately before claiming ecological information use; behavioral correction and partner-level consequences require independent tests. The framework yields a falsifiable conditional prediction rather than an empirically established natural fitness effect.

## Selected literature and source identity

- Amaral et al. 2025. Shifting gears in a shifting climate: birds adjust migration speed in response to spring vegetation green-up. https://doi.org/10.1111/ddi.70033 (satellite-only forest source for this draft).
- Adams et al. 2025. Ecology. https://doi.org/10.1002/ecy.70110; data https://doi.org/10.6084/m9.figshare.26050390.v2.
- Bauer et al. 2008. The relevance of environmental conditions for departure decision changes en route in migrating geese. https://doi.org/10.1890/07-1101.1.
- Burgess et al. 2018. Tritrophic phenological match–mismatch in space and time. https://doi.org/10.1038/s41559-018-0543-1.
- Dossman et al. 2023. Migratory birds with delayed spring departure migrate faster but pay the costs. https://doi.org/10.1002/ecy.3938.
- Kölzsch et al. 2015. Forecasting spring from afar? https://doi.org/10.1111/1365-2656.12281.
- Liu et al. 2026. Journal of Animal Ecology. https://doi.org/10.1111/1365-2656.70395 (stopover/phenological sensitivity prior-art boundary; verify complete citation before submission).
- Ortega et al. 2023. Migrating mule deer compensate en route for phenological mismatches. https://doi.org/10.1038/s41467-023-37750-z.
- Samplonius et al. 2018. Phenological sensitivity to climate change is higher in resident than in migrant bird populations among European cavity breeders. https://doi.org/10.1111/gcb.14160.
- Torstenson and Shaw 2025. Strength of seasonality and type of migratory cue determine the fitness consequences of changing phenology for migratory animals. https://doi.org/10.1111/oik.10862.
- Usui et al. 2017. Temporal shifts and temperature sensitivity of avian spring migratory phenology: a phylogenetic meta-analysis. https://doi.org/10.1111/1365-2656.12612.

## Figures (development previews)

![Conditional sign boundary](../figures/payoff_b_nov29/figure1_wave31_sign.svg)

**Figure 1.** Synthetic theory; normalized mismatch change ΔM/G for G>0, A residual fraction horizontally and B vertically. Left: B subset of original A, C=0; boundary αA=2αB and αA=0. Right: B contains refined A, C=G; ΔM/G=−αA². Colors indicate sign, not observed frequencies or fitness. Full derivation in §2.2.

![Forest sensitivity](../figures/payoff_b_nov29/figure2_forest_grid.svg)

**Figure 2.** All 49 forest deadline-delay scenarios, late-minus-early pretarget contribution to full-period baseline SSE saving (percentage points). +/− suffix denotes a pointwise 95% interval strictly above/below zero; unmarked values overlap zero or are degenerate zeros. 7+7 outlined. The surface is from rounded CI-log aggregates, with full-precision output in the original Actions artifact; no simultaneous inference, calibrated reporting latency or measured biological actionability.

## Development evidence links (not journal-facing)

[#335](https://github.com/zuizui0223/payoff/pull/335) corrected V4 mathematics; [#401](https://github.com/zuizui0223/payoff/pull/401) theory–evidence ledger; [#396](https://github.com/zuizui0223/payoff/pull/396) geographical MODIS; [#397](https://github.com/zuizui0223/payoff/pull/397) oracle forecast; [#398](https://github.com/zuizui0223/payoff/pull/398) availability; [#399](https://github.com/zuizui0223/payoff/pull/399) censored status; [#405](https://github.com/zuizui0223/payoff/pull/405) within-study E6; [#407](https://github.com/zuizui0223/payoff/pull/407) prior art; [#412](https://github.com/zuizui0223/payoff/pull/412) prospective assay; [#413](https://github.com/zuizui0223/payoff/pull/413) deer FE; [#414](https://github.com/zuizui0223/payoff/pull/414) calendar-phase support failure; [#415](https://github.com/zuizui0223/payoff/pull/415) radar prediction; [#416](https://github.com/zuizui0223/payoff/pull/416) median chronology; [#417](https://github.com/zuizui0223/payoff/pull/417) passage window; [#424](https://github.com/zuizui0223/payoff/pull/424) V7 source-only access status.

[#428](https://github.com/zuizui0223/payoff/pull/428) full forest surface; [#429](https://github.com/zuizui0223/payoff/pull/429) radar deadlines; [Wave 31](https://github.com/zuizui0223/payoff/blob/51b823c6d67d654cb667d3dfa15317caa9dea4d8/theory/PAYOFF_B_FORECAST_RECOURSE_SYNTHESIS_WAVE31_20261129.md); [Wave 26](https://github.com/zuizui0223/payoff/blob/1745559f301720051058e386191467a3e71fe760/theory/PAYOFF_B_CONTINUOUS_REACTION_NORM_WAVE26_20261126.md); [#427](https://github.com/zuizui0223/payoff/pull/427) separate recruitment meta-analysis HOLD. Supplement: PAYOFF_B_INFORMATION_ACTIONABILITY_NOV29_SUPPLEMENT.md. The selected references require full bibliographic and novelty review (including Visser & Gienapp 2019, DOI 10.1038/s41559-019-0880-8).

**Submission HOLD.** This is an alternative working synthesis, not a replacement of the frozen manuscript. Forest and radar CI results were verified from logs and saved aggregate receipts; source archive bytes have not been independently re-downloaded here. Figures are development SVGs, not a visually reviewed journal package. Wave31 CI replay is specified separately. No primary natural mechanism, author review, complete permissions/bibliography review, anonymous archive, merge or submission claimed. No eBird or original individual records added.
