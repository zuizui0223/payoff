# When better seasonal tracking fails to coordinate ecological partners

**Theory-led Major Article — internal candidate, 13 December 2026 (Macro61).** Supersedes neither the archived 10 December candidate nor the separate theorem paper. Four development figure slots; supporting tables and derivations in the companion supplement. Author approval and submission remain on HOLD.

## Abstract

Seasonal organisms must coordinate responses to environmental information before opportunities for adjustment are lost. We derive conditions under which a private forecast refinement reduces individual timing error while increasing separation from a partner. A common binding earliest date can conceal this separation; relaxing it can expose it. In a two-stage game with endogenous movement, better cues reduce both partners' tracking errors yet increase their summed specified losses on a strictly certified cost region. This reversal is conditional: among 729 reciprocal-coupling cost tuples, six show it across all pure equilibria with fixed observation timing, but none do when useful later observations are freely available across nine tested accuracy mappings. Sufficiently costly later observation restores those six cases. Reanalyses distinguish available recourse from realized alignment and geographic reach. In Eurasian wigeon, calendar lateness covaries with shorter staging, but environmental alignment is weighting-sensitive. Among 59 tagged white storks, documented passage by late-released completers is faster on average, yet a 25.00-day entry gap remains 23.47 days at exit; documented geographic reach also differs. These observations do not identify cue uptake or fitness. Together, the results distinguish forecast quality, feasible revision and coordination as separate requirements for seasonal adaptation.

**Keywords:** phenology; migration; information timing; actionability; ecological interactions; temporal compensation; partial identification.

## 1. Introduction

A seasonal resource, a pollinator and a consumer can respond to the same spring without responding to the same information. An organism may commit before relevant conditions are observable, or it may observe a cue when the corresponding action is no longer feasible. A migrant may change travel or stopover schedules, while a local organism may change development or activity timing. Neither mobility nor taxonomic identity alone determines the capacity to revise an action. A more accurate forecast therefore need not imply a more synchronized interaction, and a faster stage of migration need not imply more successful tracking of an environmental target.

This problem is not the general observation that information affects coordination, or that migration can compensate for delay. Both are established lines of research (Bauer et al. 2008, 2020; Morris and Shin 2002; Ioannou et al. 2015; Schaub et al. 2008; Dossman et al. 2023; Bontekoe et al. 2023). Our narrower question is when individually improved seasonal tracking changes the timing relationship between ecological partners, and whether later, usable information changes that result. We distinguish the time at which information is available from the set of actions it can change. We also distinguish timing separation from fitness-relevant phenological mismatch (Visser and Gienapp 2019; Fisogni et al. 2025).

We develop a sequence of deliberately restricted models. A fixed-response identity establishes the role of information overlap; a common feasibility bound connects individual information value to separation. Endogenous recourse and movement then identify conditions in which a tracking improvement is accompanied by greater combined loss, and a negative extension shows when that conclusion ceases to hold across all pure equilibria. Existing observations are used to distinguish the measurable components of the framework: predictive value, timing carry-over, available adjustment time, realized calendar and environmental alignment, and geographic reach. No data set is claimed to identify all these components jointly (Fig. 1).

## 2. Conditional theory

### 2.1 Forecast refinement and a shared timing bound

Let H denote a square-integrable target date after independently established fixed species-specific lags have been removed. For calibrated model forecasts m_i = E[H|I_i], refine only A's information, I_A contained in I_A^+, and define delta = m_A^+ - m_A, G = E[delta²] and C = E[m_B delta]. Hold the distribution of H, B's information and both residual correction fractions alpha_i in [0,1] fixed. If final dates obey Y_i = H + alpha_i(m_i-H), conditional-mean orthogonality yields

\[
\Delta E_A=-\alpha_A^2G,\qquad
\Delta M=\alpha_A(2\alpha_B-\alpha_A)G-2\alpha_A\alpha_B C,
\]

where E_i = E[(Y_i-H)²] and M = E[(Y_A-Y_B)²]. For G>0 and alpha_A>0, if B has only information contained in A's original information, C=0 and the gap increases precisely when alpha_A<2alpha_B. If B already has the refined information, C=G and the gap decreases. A shared target alone is insufficient; the overlap of information and the amount of remaining correction matter. These are fixed-policy identities, not estimated animal beliefs or equilibrium comparative statics.

A different model makes feasible timing explicit. For a deterministic lower bound b, a cue S, and continuously differentiable, strictly convex coercive posterior expected loss g_s(a), the optimal date is max(b,m_s), where m_s is the unrestricted minimizer. For richer experiment Z and its state-independent garbling W, Jensen's inequality applied to the positive part of the posterior marginal loss gives

\[
[R_Z(b_0)-R_Z(b_1)]-[R_W(b_0)-R_W(b_1)]\geq 0,\quad b_1\leq b_0.
\]

Here R is constrained Bayes risk. Relaxing an earliest feasible date weakly increases the value of richer information under these one-sided convex assumptions, not under arbitrary menu expansions.

A restricted bridge makes this statement relevant to a pair. Suppose both partners initially use the same forecast m and common lower bound b, and only A receives a refined conditional mean n. Under squared loss, let u=max(b,m), v=max(b,n), and d_b=v-u. Then

\[
\Delta M_b=E[d_b^2],\quad
G_b=E[d_b^2+2d_b(n-v)]\geq \Delta M_b .
\]

Here G_b is A's constrained risk reduction. Both G_b and the new gap weakly increase as b is relaxed, because the projection clips fewer differences. With identical shared refinement, both choose v and the gap remains zero. Unequal bounds can reverse the separation result. For example, target dates 110/130, prior mean 120 and q=.9 give a unilateral gap of 4.5 squared days under shared b=125 and 64 under shared b=110; fixing A's bound at 125 but B's at 130 instead reduces the pre-existing gap by 10.5 while improving A's loss by 4.5. This bridge concerns one-stage constrained dates; it is not a claim that all later options amplify separation.

### 2.2 Endogenous correction and information timing

To distinguish timing separation from strategic losses, consider two simultaneous initial commitments p_i followed by simultaneous final timing actions y_i with individual loss

\[
L_i=(y_i-H)^2+k_i(y_i-y_j)^2+c_i(y_i-p_i)^2,
\quad c_i>0,\ k_i\geq0.
\]

All quantities in this model are normalized assumed losses; the sum counts both specified interaction penalties and is not measured community fitness. In the first information protocol the centered binary target H=±1 and both initial plans are revealed publicly before final decisions. Linear first-order conditions yield a unique late Nash equilibrium and reduced quadratic losses. The early finite-type best-response map is a contraction (Supplement S2).

With symmetric costs, unilateral early information lowers both target MSEs when k>0 and raises the uninformed partner's full loss, but the sum decreases. Asymmetric costs permit a different sign. Write the reduced losses as A e_A²+2B e_A e_B+C_0 e_B² and W e_A²+2V e_A e_B+U e_B², with e_i=p_i-H. In the unilateral binary-cue case, put t=1+B/A and G=(2q-1)². The summed loss change from no cue is

\[
\Delta(L_A+L_B)=Gt[(W-A)t-2(W+V)].
\]

A's full loss changes by -At²G; A's target MSE decreases strictly and B's does so when k_B>0. The bracket, not greater q alone, determines the sign in this case. An explicit asymmetric witness has c=(2,5), k=(.1,5), q=.85: target MSEs .4484→.2292 and .5760→.4013, while summed loss rises 1.5739→2.0817. Across the examined cost grid the conjunction occurs in 1,540/12,005 cells and in none of the 245 fully symmetric cells; five q levels repeat the same sign. The witness was selected after scoring, not calibrated to a species.

Timing of information is separable from its quantity. In a second protocol a possibly noisy common late cue is observed, and the same early cue S is mandatorily disclosed at the final stage whether A obtained it early or both obtained it only late. Terminal information sets are identical between treatments; disclosure is not inferred from plans or deviations. Conditional-mean orthogonality makes the difference between early and delayed access identical to the preceding perfect-revelation contrast even when the common late cue is incomplete. When late disclosure instead adds information relative to a no-S treatment, the loss change also includes its effect on residual uncertainty; the two contrasts are not equivalent. A third protocol keeps the early cue private to A, gives each actor a separate private late cue, and hides plans. The early conditions become p_i=E[y_i|I_i] because deviations are not observed. Here a reversal is possible even with symmetric cost coefficients: 43/147 symmetric cost/early-accuracy cells with both late cue accuracies .8, but 0/147 with both perfect. Equal late accuracy does not mean equal information sets. These protocol-specific equilibria establish possibilities, not universal strategic or evolutionary predictions.

### 2.3 Movement and costly observation choice

A finite movement game connects information acquisition to a changing physical action menu. Let H be day 2 or day 4 with equal probability. Before a cue, each actor chooses move D or wait W; the total distance is two units, normal movement one unit per day and accelerated movement two. A day-1 private binary cue is conditionally independent across actors given H and chosen modes. Each actor then chooses arrival day 2, 3 or 4. Path costs for D are (0,s_i,2s_i); for W they are (w+f_i,w,2w), with w=.25, s_i≥w and f_i>0. The opponent's mode, cue and action remain unobserved before the decision. The individual loss is target squared error plus k_i times squared arrival gap plus path cost. There are 18 deterministic contingent policies per actor. For k_i>0, C_A/k_A+C_B/k_B+J is an exact potential for scaled losses, where C_i is expected tracking plus path cost and J is expected pair gap; pure equilibria exist. Zero-coupling cases are solved by best responses. No mixed-equilibrium census is claimed.

Define a *joint reversal* as strict decreases in both target MSEs together with a strict increase in summed specified loss. We call it robust across pure equilibria only if it holds for every Cartesian pair of baseline and treated pure equilibria. In the 1,296-tuple grid, with both moving cue accuracies increased from .75 to .90 and waiting accuracy held at .75, 150 tuples satisfy this criterion, but only six of 729 with both k positive. There is no such case among equal-k tuples. The frequency of designed parameter cells is not an ecological prevalence estimate.

One known reciprocal witness was perturbed off a tie before a local certificate was constructed. At (s_A,s_B,f_A,f_B,k_A,k_B)=(.26,3,.25,4,.5,8), the unique baseline pure equilibrium is W,W, each arriving on day 3; the unique treated pure equilibrium is D,D, each arriving on day 2 following an early cue and day 3 following a late cue. MSEs fall from 1 to .7, but combined loss rises from 2.50 to 4.56. The loss contrast is -1.1+.18(k_A+k_B)+.5(s_A+s_B). A certificate of 721 strict affine inequalities proves the same unique pure equilibria and sign on a six-dimensional closed cost box of radius .005 about the center (including a nonzero-volume interior). The summed loss increase is 82.128–82.672% on that local region. The feasible deterministic joint-policy optimum remains 2.50, with fixed-DD optimum 4.00; at the center excess loss is 1.50 from mode restriction and .56 within that mode. These are illustrative model units, not natural costs.

The restriction to a fixed observation day is consequential (Fig. 2). Add day-2 observations chosen ex ante, which eliminate day-2 arrival; D has feasible day-3/4 costs (s_i,2s_i), W has (2w+f_i,2w). The policy menu expands to 26 per actor. Day-2 moving and waiting cue accuracies range independently over {.90,.95,1} and are the same in baseline and treatment. Across all nine mappings the number of reciprocal tuples with a joint reversal in every pure-equilibrium comparison falls from six to zero. Yet 477–550/729 retain a joint reversal in at least one comparison. The absence of a robust conjunction does not guarantee that total loss decreases; an MSE improvement may also fail. At q_D2=.90, robust summed loss increases without the joint-MSE requirement persist in 22–30 reciprocal cases.

Charge each actor a common additional day-2 observation fee phi≥0. Each profile's expected loss is affine in phi, so every pure equilibrium has a closed fee interval defined by all deviation inequalities. Intersect baseline and treatment intervals, exclude pairs failing either MSE condition or the positive loss contrast, and complement their union to obtain exact robust regions. Across 6,561 reciprocal tuple-by-mapping comparisons, only the original six tuples ever regain the robust conjunction, above strict thresholds .275–.500. At the certified center with waiting late accuracy .90 or .95, the boundary is phi*=2.25q_D2-1.765. Fee-excluded evaluation at the same equilibria gives the same sign regions on this grid. When late information has no accuracy advantage over early information within each mode, the expanded menu gives exactly the restricted equilibrium outcome sets in 1,458 reciprocal games. Thus the relevant option is *affordable additional information before final commitment*, not merely a new date label. This is a finite-game, protocol-dependent result; no adaptive repeated observation or continuous stopping is solved.

## 3. Evidence design

All biological data come from previously published studies. Reanalyses use explicit support and archived source identities; related outcomes were often known before the new estimands were frozen. The empirical lanes below are neither a pooled meta-analysis nor independent measurements of a single causal pathway. We retain source access failures and negative results.

**Predictability and timing structure.** The December 10 manuscript's matched environmental-policy and annual-cycle analyses are retained in the companion supplement. The former compares origin-temperature schedules with equally cost-aware historical climatology; the latter separates linear retention beta from dispersion by Var(Y)/Var(X)=beta²+Var(residual)/Var(X). Brlik et al.'s pinned v3 panel contains 1,793 common annual cycles from 78 species; the original article already describes weak temporal linkage across nonbreeding. For wigeon, two source-faithful temperature-growing-season surfaces use the same 224 transitions and 28 birds, not independent populations. We use 32 admitted staging chains and a past-only common 90-transition subset to distinguish observed dwell time from interstage time and alignment with a modeled seasonal reference. The geographic key is a stage-index pair, not necessarily identical routes.

**Resource and local timing.** Earlier food-access, godwit and sandpiper diagnostics do not establish cue-by-feasibility complementarity. The Dutch great/blue tit panel (Jantzen and Visser 2023) gives 19 years and 40 paired site-years for a spatial net-gain contrast that holds the observed common annual shift fixed; historical-mean and trend references are evaluated on identical support. Their historical lags are not independent optima; these two consumers share a prey reference but need not directly interact. An external pair-transfer source lacks site/interaction keys; a separate flowering-versus-snow reference analysis is not a consumer–resource replication.

**Movement and geographic reach.** Bontekoe et al. (2023) delayed release of juvenile white storks, a compound intervention whose timing-specific exchangeability is not established. We first bound published migration-classification outcomes on original tagged denominators, then independently join documented timing and geography within the same source's control (19) and delayed (40) rosters. Four original public GPS archives match their advertised hashes and sizes (1.287 GB compressed); 39,095,617 raw rows yield 30,817,866 accepted first-year fixes in 13,280 daily rows. Actual release dates are not imputed from deployment dates or discrepant capture coordinates. Chronological passage is the first observed north, in-band and south fixes in strict order at >=47.5N, [44,47.5)N and <44N, July–October; December sensitivity is fixed. This first-fix definition differs from the original authors' GPS burst ends. Documented cumulative reach uses all 59 birds and six common calendar deadlines, five latitude cutoffs, and a two-observed-day sensitivity. Individual outcomes, not GPS fixes or cutoff cells, are the units. No unobserved threshold is coded as a confirmed failure.

**Verification and AI assistance.** Derivations, synthetic enumerations, input hashes, code blobs, repeated executions and all negative outcomes are linked in the evidence ledger. This revision checks source reports and arithmetic anchors; it does not assert a new full raw-to-result replay. Generative AI (ChatGPT, OpenAI) assisted writing, mathematical and analysis-code development, secondary analyses and figure preparation. Authors must independently verify and edit the analysis, derivations, citations and graphics before submission. No author sign-off is asserted.

## 4. Empirical distinctions

### 4.1 Forecast usefulness and realized seasonal alignment are different

At 18 environmental destinations, all twelve mean origin-temperature policy comparisons against equally cost-aware climatology were negative. At assumed cost ratio 4 and 14-day early decision, loss was 135.272 versus 88.246 squared-day units; 66 annual QA reconstructions remain unresolved. These are learned hypothetical policies rather than measured animal cue use or evidence against gross optimal information value. In the annual-cycle panel, within-population-year nonbreeding retention (-.0130) is lower than spring retention (.3305), but spring variance contracts more (ratio .5007 versus .7136). In wigeon, phase retention below one (.8901/.8904) accompanies increased phase variance (1.2023/1.1921). Thus smaller carry-over does not identify environmental convergence.

### 4.2 Observed adjustment time is not necessarily usable environmental recourse

In wigeon, the admitted first-to-last-staging-arrival chains have median span 36.32 days. The bird-equal mean fraction of observed span occupied by counted staging intervals is .9025. At 75% elapsed, 13/32 chains have less than seven days of remaining counted staging time even if all such time could be removed; 28/32 under a hypothetical half-removable scenario. The remainder is approximately proportional to elapsed time rather than showing an identified abrupt deadline. The accounting bound assumes fixed interstage durations and route, and cannot establish a physiological minimum, readiness or actual compression.

For 90 later transitions from 11 birds, write next-arrival date D=A+S+G, with origin arrival A, observed staging duration S, and interstage elapsed time G (not measured flight time). The fixed past-year reference is B=A+bar S+bar G. For destination modeled onset H and historical onset bar H, the exact extra environmental alignment gain over a historical calendar gain is

\[
I=2(D-B)(H-\bar H)=2(S-\bar S)(H-\bar H)+2(G-\bar G)(H-\bar H).
\]

All historical means are year-equal, then row-equal, using at least three distinct birds in strictly earlier years on the same stage pair. Within pair-year, a ten-day later calendar arrival is associated with 2.188 days shorter staging and .006 days shorter interstage duration. The staging slope remains negative on fixed-reference individual and pair omissions. This is observational; A occurs in S algebraically, so timestamp error may induce a negative relationship. Calendar lateness is not an experimentally assigned delay.

The staging contribution to I is -6.382 (POWER) and -11.221 (ERA5) days² with pair-equal weighting, but +12.536 and +5.980 with bird-equal weighting. The interstage contributions are small compared with these respective means. Both omission ranges and environmental-lateness slopes are sensitive. These data show time allocation without robust evidence of a realized environmental alignment advantage (Fig. 3). The earlier fuel and calendar-pressure moderators likewise do not identify the predicted resource–information interaction.

### 4.3 Faster local passage is not full-cohort geographic attainment

The white-stork source already reports shorter passage among delayed completers and more northerly recorded destinations. Our additional comparison uses matched individual entry and exit dates and full-cohort geographic reach under explicit missingness assumptions.

Documented chronological passage is available for 17/19 control and 15/40 delayed birds. Relative to July 1, mean entry dates are 53.687 and 78.687 days; mean passage durations 4.054 and 2.521 days. Thus the delayed-minus-control gap decomposes exactly into +25.001 days at entry, -1.533 days in duration, and +23.467 days at exit. The pooled calendar gap shrinks by 6.13%; this is not an individual causal recovery fraction. Within 2019, duration difference is -2.499 days; in 2020 it is +1.952, with only one delayed completer. Equal-year duration difference is -0.273. Conditional passage selects on a post-treatment outcome, and no arrival-at-common-optimal-destination estimate follows.

On the original roster denominators, 17/19 and 15/40 have a recorded fix south of 44N by September 30; counts do not increase through January 31. Requiring two distinct observed dates south of 44N leaves the October counts unchanged. By October 31, 10/19 controls and 0/40 delayed birds have a documented fix south of 40N. All 15 delayed completers, including the ten passing in at most two days, lack this observed reach through January. Therefore the geographic pattern is not confined to the fast subset. Spearman correlations of duration with individual minimum recorded latitude (-.197 and -.280 in the two completer cohorts) do not establish that faster passage causes shorter geographic range.

For <44N by October 31 the documented difference is -51.97 percentage points. Treating every unobserved reach as unknown yields actual-reach contrast bounds [-62.50,+10.53] points. At least 21 additional successes among the 25 undocumented delayed birds, even with no additional control successes, would erase the documented difference. In a conditional sensitivity, assume no missed passage before or between fixes for tracks first observed by August 31, extending to the deadline with successive observed-date gaps at most one day. Fifteen delayed nonhits and zero control nonhits meet this coverage rule; assuming their negatives valid gives [-62.50,-26.97] points. Seven- and fourteen-day gap rules give the same October interval under their respective stronger observation assumptions. Daily coverage does not prove no missed passage. The unrestricted interval remains the primary bound (Fig. 4).

Separately, the published >200 km displacement classifications provide full-tagged-cohort bounds [-62.50,-5.66] points for delayed minus control because classified negatives remain known; the >3000 km sign is unresolved. These are different endpoints and missingness definitions from latitude reach. Neither a more northerly observed position nor a shorter migration is a demonstrated adaptive failure, especially since published survival proportions differ in the opposite direction. No survival effect is inferred from these unlinked counts.

### 4.4 The direct partner-level prediction remains unconfirmed

In the Dutch panel, local deviations from a common annual timing shift give an exact net gain 2E[xh]-E[x²], with x and h centered local laying and resource-date anomalies. Year-equal historical-mean gains are +2.193 and -1.273 days² for great and blue tits; both covariance credits are positive. The paired gain contrast is more stable than separate gain signs. Restoring A's local deviation while retaining B's observed schedule yields a gap-change bound [-2.281,+.182] under the mean reference and [-1.657,-1.237] under the trend reference. Positive separation is not established; the trend reference instead indicates reduced separation. The older three-site temporal diagnostic likewise does not demonstrate the predicted sign. In 18 plant taxon-event series referenced to snow90, 17 have positive local covariance but 12 negative mean net gain (year-equal), an independent source but not a test of a paired interaction. The primary complete-snow and external pair-transfer gates remain on HOLD. No observation in this article directly tests the joint cue, action-feasibility and partner-response intervention.

## 5. Discussion

The principal result is a conditional distinction between tracking a seasonal target and coordinating with another organism. A private forecast refinement can remove shared error and increase a timing gap. Releasing a common earliest date can expose this difference; an endogenous movement game shows that individual tracking gains can also coexist with increased summed specified loss. The latter result survives a strict local cost perturbation but does not survive free access to useful later information as an all-pure-equilibrium conjunction on the examined reciprocal grid. Reintroducing a waiting/observation cost restores precisely the sparse original cases. Common-bound relaxation and late-observation availability are different interventions, and their effects need not have the same sign: one unlocks disparate responses to existing information, while the other changes the feasible information-conditioned strategies and equilibrium set. The central issue is not whether information is intrinsically beneficial or harmful, but what action can be changed when it arrives and who else must respond.

The observations motivate the distinction, not a natural confirmation of the game. Wigeon have large counted staging budgets, but recorded timing allocation is not equivalent to tracking an environmental reference; apparent calendar compensation may include statistical coupling. In white storks, faster conditional passage does not guarantee convergence of dates or comparable documented geographic reach across tagged cohorts. Reaching a different winter region may be an adaptive alternative rather than a failed goal. Neither study observes what information was used, an independently fixed ecological target, or interaction losses of a second partner. Summed model loss must not be equated with survival or population welfare.

This framework applies equally to local developmental phenology and migratory timing only when the relevant decision, target and lag are independently established. An early feasible date can change cue usefulness, whereas actual activity profiles and alternative partners may change the fitness mapping. Fixed-width Gaussian activity curves provide a restricted encounter-overlap illustration (Supplement S1), not a model of reproductive success. Direct ecological priority against work on coordination, information economics, stopover behavior and seasonal tracking remains unresolved; the proposed contribution is the explicit sequence of conditional seasonal-timing and feasibility contrasts and their failure modes, not invention of optimal stopping or public/private information games.

A decisive prospective experiment would cross independently assigned common timing feasibility (tight/relaxed) with no, unilateral and shared cue refinement, using partner units and independently calibrated targets, lags and observable cue access. Measure actual choices, timing gap, individual target error and a separately validated interaction/fitness endpoint. The common-bound model predicts increased unilateral separation on relaxation when clipping conceals a forecast difference, with no gap under identical shared refinement. A separate move/wait experiment should hold the final environmental state and route options fixed while varying the quality and cost of late information; record both early choice and feasible subsequent responses. A negative contrast under verified assumptions would challenge the respective application. Adding data to an unidentified outcome cannot resolve its sign without further observation or constraints. For migration, track all assigned birds to a common calendar cutoff, measure independent environmental opportunity at destination, retain deaths/unknowns separately, and distinguish alternative geographic choices from failure. These are future tests, not performed experiments.

## 6. Conclusion

Individual seasonal tracking, time correction, geographic attainment and ecological coordination are distinct outcomes. Their relationships depend on information overlap and feasible revision. The restricted theoretical results demonstrate the possibility and boundaries of tracking–coordination reversal; existing empirical reanalyses identify differences among observables but do not establish the natural causal or fitness consequences. Useful later observation is a mechanism to test, not a universal cure.

## Figures — development plan

1. Conditional information-overlap sign boundary and common-bound projection; distinguish the fixed response and one-stage constrained theorem.
2. Finite movement witness, reciprocal pure-equilibrium control, and exact late-observation fee boundary. Display sparse 6/729 control and zero robust reciprocal cases across nine free-observation mappings; clearly label synthetic model units.
3. Wigeon: counted staging envelope and alignment-specific decomposition under both weighting schemes. Distinguish time budget from demonstrated compression; both environmental products reuse the same birds.
4. White storks: entry/exit calendar-gap decomposition, full-roster documented latitude reach over fixed deadlines, unrestricted and explicitly conditional missingness bounds. Do not depict a route or winter destination that was not observed.

These are figure specifications, not claims that new graphics have passed rendering or editorial review. Source numbers and panel units are in the companion supplement.

## Selected source identities

- Bauer et al. 2008, https://doi.org/10.1890/07-1101.1; Bauer et al. 2020, https://doi.org/10.1098/rspb.2020.0622.
- Morris and Shin 2002, https://doi.org/10.1257/000282802762024610; Ioannou et al. 2015, https://doi.org/10.1086/681988; Schaub et al. 2008, https://doi.org/10.1093/beheco/arn023.
- Visser and Gienapp 2019, https://doi.org/10.1038/s41559-019-0880-8; Fisogni et al. 2025, https://doi.org/10.1093/icb/icaf034; Dossman et al. 2023, https://doi.org/10.1002/ecy.3938.
- Brlik et al. 2026, https://doi.org/10.1038/s41559-026-03208-w; pinned v3 https://doi.org/10.5281/zenodo.19821864, published concept DOI https://doi.org/10.5281/zenodo.18175801.
- van Toor et al. 2021, https://doi.org/10.1186/s40462-021-00296-0; source data https://doi.org/10.5441/001/1.dv5mm289.
- Bontekoe et al. 2023, https://doi.org/10.1098/rspb.2023.1268; control https://doi.org/10.5441/001/1.271; delayed https://doi.org/10.5441/001/1.276; naturally timed https://doi.org/10.5441/001/1.277 (published-count sensitivity only, no natural raw GPS fit).
- Jantzen and Visser 2023, https://doi.org/10.1098/rspb.2023.1474; data https://doi.org/10.5061/dryad.1zcrjdfz0.
- Ovaskainen et al. 2020, https://doi.org/10.1038/s41597-020-0376-z; archive https://doi.org/10.5281/zenodo.3607556.
- Loughnan et al. 2024, https://doi.org/10.1038/s41559-024-02499-1; KNB https://doi.org/10.5063/F12J69B2 (pair-support HOLD).
- Hedenstrom and Hedh 2024, https://doi.org/10.1098/rspb.2024.0624; data https://doi.org/10.5061/dryad.44j0zpck5 (raw access HOLD).

The December 10 and November 29 source bibliographies are retained with their original restrictions. Bibliographic completeness, full priority review, durable source/code access for reviewers, independent mathematical and author review, source-policy and figure/AI-policy clearance, and anonymous journal formatting are outstanding. **Submission HOLD.** No main merge or submission.
