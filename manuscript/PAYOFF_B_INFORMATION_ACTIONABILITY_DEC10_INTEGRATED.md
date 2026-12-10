# When better tracking need not improve seasonal synchrony: information, feasible action and retained timing error

**Paper 2 — 10 December 2026 integrated candidate.** Theory-led original research synthesis; supersedes neither the frozen Theoretical Ecology paper nor the November 29 candidate on their original branches. Proposed target: The American Naturalist, subject to author and journal-scope review. No submission or merge authorized by this candidate.

## Abstract

Environmental predictability does not determine seasonal synchrony by itself. We distinguish information available before decisions, feasible timing responses and realized timing relative to a shared target. For a fixed common-target correction model, improving one partner's conditional-mean forecast reduces its individual error but can increase pairwise timing mismatch, depending on the other partner's information overlap and residual error. In a separate one-sided convex timing model, we prove that relaxing the earliest feasible arrival weakly increases the value of a more informative cue. We examine the observable distinctions using secondary data analyses. Across 18 environmental destinations, origin-temperature policies lost to equally cost-aware historical climatology on all 12 prespecified cost–deadline comparisons. Among 1,793 paired annual cycles from 78 bird species, within-population-year timing retention was lower across nonbreeding than spring migration, yet spring timing variance contracted more. In 224 wigeon transitions, retention below one coexisted with increasing environment-relative variance under two reconstructions. Food-access and fuel analyses delimit, but do not identify, the predicted resource–information interaction. The results support separating individual tracking from synchrony; the joint biological mechanism remains a prospective test.

**Keywords:** phenological mismatch; information; seasonal tracking; feasibility; migration; ecological interactions.

## 1. Introduction

Organisms interacting with a seasonal resource, a pollinator, or a breeding partner face different problems even when they occupy the same calendar. A local organism may sample conditions relevant to its own phenology; a migrant may need to depart before its destination is observable, while retaining opportunities for adjustment en route. Conversely, local responses may be developmentally irreversible, whereas migrants may have substantial recourse. Information and movement capacity cannot therefore be assigned simply by taxon. Equal shifts in dates could reflect common information, shared error, or independent constraints.

The original coordination problem is insufficient: a jointly appropriate timing may exist, but it may not be identifiable before commitment or implementable after the relevant cue arrives. Established work on seasonal cues, migration, optimal decisions, compensation and mismatch motivates this distinction (Bauer et al. 2008; Kölzsch et al. 2015; Burgess et al. 2018; Ortega et al. 2023; Dossman et al. 2023). We do not claim to introduce optimal stopping, Bayesian value of information, energetic limitations or phenological compensation. Instead, we ask **when individual tracking gains change the timing relationship between interacting organisms**.

We derive two conditional results that address different links in this question. First, we ask when a change in one partner's information reduces its individual error but disrupts synchrony, holding subsequent correction fixed. Second, we ask why the benefit of a cue itself changes when resource constraints remove early timing options. The two results share the decision target and timing-loss scale, but their assumptions differ: the fixed residual fractions of the first model are not inferred from the clipped policies of the second. We do not assert a joint theorem for arbitrary resource-dependent correction.

We then examine three observable distinctions: whether a predictive relationship is usable and adds value against an adequate benchmark; whether retention of timing differences is equivalent to convergence or environmental alignment; and whether resource conditions identify feasible responses or just their correlates. Our analyses use different datasets and observation units, not a pooled effect or identified causal chain. A final interaction-level diagnostic and explicit prospective contrasts indicate what remains to establish.

## 2. Theory

### 2.1 A common target does not make individual accuracy equivalent to synchrony

Let H be a square-integrable seasonal target in days, after independently established species-specific fixed optimal lags are removed. Consider nested information sets I_A and I_A^+ for organism A, with I_A contained in I_A^+, and fixed information I_B for B. Define calibrated forecasts m_i=E[H|I_i], refined forecast m_A^+=E[H|I_A^+], innovation δ=m_A^+−m_A, G=E[δ²] and C=E[m_B δ]. Conditional-mean orthogonality implies E[m_A δ]=0 and E[H δ]=G, where G is the expected reduction in forecast MSE. These are properties of model conditional means, not assumed animal beliefs.

After ideal common-target correction, suppose Y_i=H+α_i(m_i−H), with fixed residual fractions 0≤α_i≤1. Zero means full correction. Let E_i=E[(Y_i−H)²] and M=E[(Y_A−Y_B)²]. Change only A's precommitment information; keep the target, B's information, correction fractions and all costs fixed. Then

\[
\Delta E_A=-\alpha_A^2G,\qquad
\Delta M=\alpha_A(2\alpha_B-\alpha_A)G-2\alpha_A\alpha_B C.
\]

If B's information is contained in the original I_A, C=0. For positive G and α_A, M increases precisely when α_A<2α_B, decreases when α_A>2α_B, and is unchanged at equality. With equal positive residual fractions, the increase in squared pair mismatch equals the decrease in A's own squared error. If B already contains A's refined information, C=G and ΔM=−α_A²G. For nonnested information sets C is a covariance, not necessarily bounded between zero and G. If G or α_A is zero the contrast vanishes. These exact identities explain how removing shared forecast error can disrupt synchrony even without a discrete strategic barrier.

For a declared fixed-policy payoff U_i=−E_i−k_i M, with fixed nonnegative mismatch weights and costs, ΔU_A=α_A²G−k_AΔM and ΔU_B=−k_BΔM. Equal retentions and C=0 allow positive individual A payoff but negative summed payoff when the common k lies strictly between one-half and one. This is an illustrative loss mapping, not measured fitness or an equilibrium comparative static. Free optional information retains nonnegative gross individual value at fixed action sets and loss. The earlier binary coordination and continuous-response models are retained in Supplement S1; neither is needed for this identity.

### 2.2 Resource constraints change which forecast gains can be realized

Consider a different reduced model with seasonal state H, cue experiment S, arrival date a and loss L(a,H). A fixed lower bound b defines the feasible timing set [b,∞). Assume a finite state and signal space and continuously differentiable, strictly convex, coercive posterior expected loss g_s(a)=E[L(a,H)|S=s]. Let m_s be its unique unrestricted minimizer. Changing b changes neither the target distribution, information, loss nor other costs, and b itself conveys no additional target information. The conditional action is a_s=max(b,m_s), and the Bayes risk is

\[
R_S(b)=E\left[\min_{a\ge b}g_S(a)\right],
\qquad \frac{dR_S}{db}=E[(g'_S(b))_+].
\]

Let Z be the richer experiment and W its state-independent garbling. By iterated conditional expectation and convexity of positive part, E[(g'_Z(b))_+]≥E[(g'_W(b))_+]. Integrating from relaxed bound b_1 to stricter b_0 gives

\[
\big[R_Z(b_0)-R_Z(b_1)\big]-\big[R_W(b_0)-R_W(b_1)\big]\ge 0.
\]

Thus earlier feasible timing and richer information are complementary in **optimal risk** under this one-sided convex model. Strict complementarity requires a positive Jensen gap over a nonzero interval: within a coarse signal group, rich-signal marginal losses must straddle zero. If all rich posterior optima are on the same side of the bound over the interval, the gap is zero. Arbitrary menu expansion need not complement information: adding a good state-independent hedge to a two-action nonconvex problem can reduce the value of perfect information.

For two equiprobable dates H=μ±d, symmetric binary accuracy q≥1/2, and squared timing loss, let s=d(2q−1) and z=b−μ. The cue-contingent dates are max(b,μ±s); the prior-only date is max(b,μ). Free cue value relative to the prior-only action is

\[
V(q,z)=\frac{(s-z)_+^2+(-s-z)_+^2}{2}-(-z)_+^2.
\]

A sufficiently late lower bound eliminates advancement, even when the cue is perceived correctly; delay responses may remain feasible. A cue with higher accuracy can therefore have no behavioral effect in resource-limited conditions. With μ=120, d=10, tightening b from 110 to 125 changes the benefits of moving from q=.6 to .9 from 60 to 4.5 squared days (interaction 55.5). This synthetic example is not an estimated biological effect. The shape of V also shows why a single cue-independent scalar actionability multiplier cannot generally represent a moving lower bound.

Information can improve during necessary preparation without sacrificing earlier feasible dates. With deterministic readiness time t_R, decision time t and fixed travel duration τ, b(t)=τ+max(t,t_R), if observation does not interrupt preparation. Before readiness, observing a more informative experiment does not narrow the set. After readiness, waiting moves the bound later. Direct costs, mortality, resource-dependent cue accuracy and target-dependent feasibility would require additional terms. The earlier reduced waiting model N(t)=r(t)[Sq−B]_+−C(t) and its actionability-balance condition are a separate special case (Supplement S1).

### 2.3 Observable timing is not a controller gain

Let X and Y be consecutive centered event times and β=Cov(X,Y)/Var(X). For their weighted linear projection Y=βX+ε,

\[
\frac{\operatorname{Var}(Y)}{\operatorname{Var}(X)}
=\beta^2+\frac{\operatorname{Var}(\varepsilon)}{\operatorname{Var}(X)}.
\]

A low retention β need not imply reduced variance; the residual includes all variation not linearly explained by X. This is a statistical identity, not a stochastic biological innovation identified from a regression. For environment-relative phase A−H, Var(A−H)=Var(A)+Var(H)−2Cov(A,H). Calendar-time convergence does not necessarily imply convergence in phase. A fitted β is not the α of section 2.1, the physical bound b, the cue accuracy q or an independently identified controller gain. This distinction directs our empirical diagnostics.

## 3. Evidence design

We separate exact theory, synthetic verification, secondary original-data analysis and published context. All empirical analyses are on previously published sources; some estimators and support were frozen before new scores, but related outcomes were often known. No claim of a blinded prospective replication. Full source identities, units, alternative models, unsuccessful gates and overlap are in the companion evidence ledger. Scenario rows and repeated stages are not independent samples.

**Predictability and feasible policies.** We retain the November forest and radar audits and add the completed, QA-limited 18-destination MODIS green-up and ERA5-Land environmental panel. For the new panel, 114 target-years have matched support for the nominal source quartet 250 km away, deterministic 25 km/day travel and origin-only temperature through a hypothetical cutoff. Target labels used for training end at t−2. Fitted asymmetric squared-loss expectile models and historical intercept-only comparators use the same past support and projection to earliest feasible arrival. Late/early cost ratios .25, 1 and 4 and four decision offsets (0,7,14,21 days earlier) are fixed. Equal-site means are descriptive; sites and years overlap with earlier analyses. No animal information access, travel velocity, costs or optimal dates are estimated. Of the predesignated annual QA candidates, 66 unresolved annual reconstructions remain on HOLD; the current 18-site sample is not a global representative frame.

**Timing retention and alignment.** We use the pinned Brlík et al. v3 archive (Zenodo 19821864, 27 April 2026), with complete common fall, nonbreeding and spring records and exact date/ID checks. Six of 1,799 common cycles fail calendar-year checks. The 1,793 retained cycles represent 1,737 individuals, 78 species, 216 populations and 379 population-years. Within-population-year variation arises from 1,704 records in 290 population-years, 171 populations and 69 species. Equal-population, then equal-year, then record weights define orthogonal species/population/year/record moments. The repeated-individual contrast uses the same 95 cycles in 46 individuals from eight species with contemporaneous leave-focal-out peer means. Those means are not measured environmental states. Past-only local and regularized pooled predictions (120 and 491 records) use nested subsets of the same archive. The complete 83-species source is not the evaluated panel.

For Eurasian wigeon we use 224 consecutive staging transitions from 28 birds (17 route pairs), with both source-faithful Jan–Jul temperature-growing-season reconstructions (NASA POWER and ERA5). We compare within-route-pair/year phase moments and decompose phase variance. For 90 later-year transitions from 11 birds and 12 route pairs, observed arrival is compared to arrival after past mean elapsed duration, relative to the current modeled onset plus historical mean destination phase. This is a retrospective benchmark of actual actions, not an optimized counterfactual or independent forecast. Both surfaces share the birds and dates. Nemes et al.'s four-species paired detections provide a separate study of annual versus mean spatial spring gradients (102 birds, 63 common first-leaf/NDVI records); no route pair repeats across years, and the realized destination anomaly is not necessarily available at commitment.

**Resource constraints.** We reanalyze Lameris et al.'s food-access experiment (Figshare v2) by confirmed departure within a fixed horizon in 59 dual-tagged releases, preserving unresolved events and weighting the 12 year-aviary cells. This is a selected release cohort, not an independently verified randomized intention-to-treat roster. A separate measured-mass endpoint has 74 records. Rakhimberdiev et al.'s 20 annual godwit observations and Herbert et al.'s 90 native minimum-stopover records test exploratory directional and calendar-pressure moderation, respectively, not the risk interaction in section 2.2. No biological calibration of b, q or fitness is available.

**Interaction-level check.** Retain the November 29 three-site Dutch great/blue tit diagnostic with common caterpillar-peak reference and disjoint calibration/evaluation years, alongside published ecological anchors. The offsets are historical mean offsets, not measured optimal demand dates; neither nested information nor correction fractions are measured. The direct resource–cue and partner-information experiments remain proposals.

## 4. Results

### 4.1 More information at the right time still requires a strong comparator

The earlier 104-link forest analysis found increasing detrended source–target correlation (.799 to .879), but its hypothetical pretarget gain depended on lead and reporting delay; the maximum later-minus-earlier contribution (+24.596 percentage points at ten-day lead and zero delay) is not an estimated optimum. The independent radar study had 582 forward-year predictions across 53-station source coverage; all four deadline scenarios preceded actual median passage, yet green-up provided negative mean gain in all four. Two stage-based uncertainty intervals include zero. These different targets must not be pooled.

In the completed 18-destination panel, at the nominal cutoff adding remote temperature to a local benchmark yielded mean MSE saving +3.754 days², median −0.915, with six of 18 destinations improving; omitting the highest-gain site changed the mean to −1.101. Only four sites improved over both local and calendar models. A local-temperature model is an oracle-like comparator, not necessarily an observable cue for a migrant. In a six-site subset, origin-only forecast MSE was 39.091 compared to calendar trend 38.425 and the historical median schedule 26.750. All 30 cutoffs preceded onset, but 19 onsets preceded the assumed earliest arrival. Thus chronological availability, added prediction value and action feasibility differ.

The completed 18-site cost-aware comparison provides the stronger policy diagnostic (Table 1). With assumed late/early cost ratio 4 and the decision 14 days earlier, refitting the origin model for asymmetric costs reduced pooled loss from 207.982 to 135.272 (11/18 sites improve). Yet the equally cost-aware historical climatology scored 88.246; 13/18 sites were worse with origin information, and every single-site omission retained the negative average origin gain. Across all 12 fixed cost/offset cells the mean origin gain relative to cost-aware climatology was negative; 11 retain that sign under every single-site omission. This concerns finite-sample learned policies, not a violation of nonnegative optimal value of information.

Waiting 14 days yielded mean gains +3.963, +5.973 and −5.404 at cost ratios .25, 1 and 4, respectively. The latter sign changes under site omission. In the earlier six-site symmetric analysis, imposing a tighter bound actually improved a noisy realized policy even while the constrained oracle worsened: for the 14-day comparison, feasible loss gain +13.682 and oracle cost +13.245. Clipping an inaccurate forecast can improve realized loss while removing options. No universal optimum, estimated fitness penalty or climate-driven degradation follows.

### 4.2 Seasonal stages have different retention and dispersion

Within population-year in the matched annual-cycle data, linear retention was .4015 in fall migration, −.0130 during nonbreeding and .3305 in spring migration. The spring-minus-nonbreeding contrast +.3435 remained positive under every single-species omission (.3246 to .4158), species-equal and record-equal weighting, and the fixed prediction subset. Nonbreeding retention was lower than spring and fall at all four nested levels. The underlying temporal links are already reported by Brlík et al.; our added analysis separates weighted levels, held-out predictability and variance propagation.

The output/input variance ratios were 1.7153, .7136 and .5007, respectively. Spring retained more previous timing information than nonbreeding, while having less residual dispersion relative to input variance (.3915 versus .7134). In the 46-individual peer-adjusted panel, nonbreeding retention .1335 was lower than spring .2382, yet variance increased in nonbreeding (ratio 1.485) and contracted in spring (.264). Raw within-individual slopes on those same cycles instead gave a negative spring-minus-nonbreeding contrast (−.185 versus +.105 after peer adjustment). Different estimands and sparse repeated histories limit inference about individual plasticity. These are pooled moments, not average population-specific causal responses.

On the matched 491-record past-only prediction panel, adding the preceding observed date to the historical population schedule with regularized slopes changed MSE by +7.92%, −9.18% and +14.42% savings for fall, nonbreeding and spring, respectively. The absolute spring-minus-nonbreeding gain difference +70.964 days² retained its sign under chronology projection and single-population and single-species omissions. However, the spring-only mean is influential-site sensitive, and averaging population-specific percentage gains reverses the seasonal contrast (mean −122.235 percentage points, median +29.852). The result is an absolute-error comparison, not scale-free evidence that spring is always more predictable. The 120-record local model and separate unseen-population diagnostic are retained in Supplement S2.

### 4.3 Retention below one does not establish environmental convergence

The wigeon records show the complementary environmental-phase diagnostic. Within route-pair/year, phase retention was .8901 (POWER) and .8904 (ERA5), while destination/origin phase variance ratios were 1.2023 and 1.1921. Both reconstructions therefore show a smaller linear carry-over with increasing phase dispersion. The increase in phase variance was +27.783 and +27.217 days², of which +22.983 and +18.185 were the exact alignment-covariance components. These decompositions do not identify causal control.

The later-year fixed elapsed benchmark did not show a robust realized-action advantage. Route-pair-equal phase loss gains were −14.708 and −17.882 days² for POWER and ERA5. After subtracting calendar-target gain, the environment-specific increments were −6.658 and −9.832. Individual-equal weighting reversed the signs (+12.766 and +7.171 for the latter contrast); only five of 12 route pairs showed positive increments on either surface. The prior wigeon connectivity prediction was also unsupported, and stopover response was reconstruction-sensitive. We do not infer that actual adjustment is harmful.

In the Nemes et al. reanalysis, despite the published pattern of catching up with spring, the annual-onset anomaly coefficient for elapsed duration was −.159 for first leaf and −.076 for NDVI in the common 63 birds after controlling for the historical spatial gradient, species, year, distance and southern detection date. Adding geographic covariates reversed NDVI to +.136. Full first-leaf sensitivity (102 birds) was −.290. These observations do not identify adjustment to an early or late biological target and do not establish causality. Existing deer results are compatible with temporal correction (−.689 stopover days per day of later phase within 38 individuals) but calendar-versus-phase effects could not be separated (VIF 16.54, frozen gate failed). These are three distinct source-specific observations, not replication of a joint mechanism.

### 4.4 Resource limitation is observed; cue–resource complementarity is not yet identified

In the food-access experiment, observed April 29 mass means across 6, 12 and 24 hours of food access were 136.93, 150.07 and 154.28 g in 74 measured records. The 59 tagged releases instead showed 14-day confirmed departure proportions 15.63%, 21.25% and 38.75%, respectively, with 44 confirmed spring dates and 15 unresolved overall. The 24-versus-12 hour difference was +17.5 percentage points with descriptive missing-event bounds [+1.25,+49.17]. Treating two calendar/Julian discrepancies or missing values as unresolved widened the lower endpoint to −5.0; using the full archived roster also spans zero. The 21-day confirmed difference was zero. This is evidence about observed time-specific departures in a selected cohort, not causal mediation by fuel or a measured expansion of b. The original intervention's findings are not novel here; the fixed-deadline and missingness accounting are added.

The exploratory godwit annual prey-by-signed-snowmelt contrast was −.846 with the primary range-wide proxy and +.599 with the southern proxy; neither all-year omission range excludes zero. In individual sandpipers the fuel-duration association was −1.377 days per .1 relative fuel; the added fuel-by-capture-date interaction was −.218 days per .1 fuel and five days of capture timing, partial R²=.001847, changing sign on omission of 2018 or 2019. Neither proxy analysis consistently supports the directional working hypothesis. Their measured variables cannot identify the optimal-risk complementarity theorem. We retain them as failed/limited links rather than select alternative proxies.

### 4.5 The ecological interaction claim remains conditional

Published bird–caterpillar timing slopes and resident–migrant laying-date separation motivate a common-target analysis, not measured nested information. In the earlier Dutch tit diagnostic (80 matched site-years, 25 calibration, 55 evaluation; 10,346 brood records), none of the three site point estimates combined reduced squared historical-offset error in at least one species with increased pairwise squared timing gap. Gap changes were −3.85, −2.79 and −2.30 days², with all pointwise intervals including zero. This does not establish the predicted sign contrast or directly falsify the conditional model. No information manipulation or independently determined biological optimum was available.

## 5. Discussion

The principal contribution is a conditional explanation for an individual–interaction gap in seasonal tracking. Two partners can initially make the same mistake, and reducing only one mistake can create a timing gap. Downstream correction and shared information govern the direction. Resources can also gate the earlier, individual tracking benefit by determining which timing responses are possible. The resource theorem and the mismatch identity are complementary pieces of a framework, not a single demonstrated causal mechanism; in particular we have not derived a sign rule for pairs with arbitrary clipping and endogenous information. We should not call the general value-of-information or individual-versus-group trade-off new. Collective movement research and ecological decision theory are relevant prior art (Couzin et al. 2005; Ioannou et al. 2015; Bauer et al. 2020). The precise ecological contribution is the stated sign boundary and the explicit one-sided feasibility prediction, together with empirically discriminating observables.

The reanalyses show why familiar observations cannot stand in for those quantities. Remote weather may add little predictive value even before a hypothetical deadline; a cost-sensitive historical schedule can outperform a cost-sensitive cue model. Low temporal retention can occur alongside increasing dispersion, and a contraction of calendar-time variance need not improve alignment with resources or partners. Fuel availability may covary with departure without identifying responsiveness to future conditions. Rather than interpreting every negative result as an information barrier, the framework distinguishes noninformative cues, infeasible actions, learned-policy estimation error, residual timing variation, environmental-reference uncertainty and partner asymmetry. Several remain observationally equivalent in the present datasets.

The framework is not restricted to migrating species. Local flowers and pollinators may receive different environmental cues and have different developmental or duration constraints; mobile animals may update while travelling. A common target and independent biological lag must be established for each system. Interacting species may require overlapping activity windows rather than matching a single day. A squared timing-gap loss does not identify ecological interaction strength or population viability. This is why the paper retains measured timing outcomes separately from the illustrative payoff.

Two complementary prospective tests would discriminate the theoretical links. For the pair-mismatch result, refine A's predecision forecast while separately manipulating B's information overlap and later correction opportunity; calibrate common target, lags, forecast innovation and correction in independent trials. Test the sign contrast conditional on G>0 and B's information, at independent pair or colony units. For the resource–information result, independently assign a verified early-timing feasibility manipulation and richer versus garbled cues, preserving the target distribution, action loss and observation times. Compare the four optimal-risk contrasts in theory against actual measured timing losses and directional responses. A null interaction is expected if all posterior optima remain on one side of the relaxed boundary. A negative contrast under verified assumptions would oppose this application. The proposed worker-pair and resource factorial designs are not implemented experiments.

Outcome completeness is a separate identification requirement. In the synthetic four-arm design, with loss bounded [0,C] and equal independent deletion probability p, the expected worst-case lower bound of the interaction I is (1−p)I−2pC. A positive expected lower bound needs p<I/(I+2C). For C=400 and hypothetical I=55.5, 6.49% is the threshold; for I=15.5, 1.90%. These are scenario-dependent, not recommendations for animal numbers or universally permissible loss rates. The blocked simulation used four independently assigned treatment units per block with shared target and four synthetic birds per unit: at two-day implementation noise, 32 blocks yielded 87.15% nominal one-sided rejection in the strong case, and only 23.275% for the worst-case lower-bound test at 5% missingness. More individuals cannot restore an unidentified sign without further assumptions or observations. Actual outcome limits, perceptible cues and ethical feasibility need pilot validation.

Limitations are consequential. No dataset jointly measures the decision-time information experiment, physiological feasibility, calibrated correction and interpartner mismatch. Earlier barnacle-goose and factorial recruitment gates remain unresolved; the Arctic tracking archive returned HTTP 401 and yielded no analyzed rows. The 18-site environmental panel is QA-limited; the 78-species calendar dataset is reused across multiple analyses, and possible membership overlap with other bird sources is not resolved. Inconsistent tracking dates, source-version differences and missing observation outcomes are retained. The selected bibliography, license/source-policy checks, durable reproduction archive and independent author review remain required. No natural information×resource interaction, fitness change, evolutionary hysteresis, or climate-driven deterioration of information is established.

## 6. Conclusion

More accurate individual tracking is not equivalent to improved ecological synchrony. Under an ideal fixed-correction model, forecast overlap and retained error determine whether a one-partner information gain increases the timing gap. Under a separate one-sided convex timing model, the value of richer information increases weakly when earlier actions become feasible. The data distinguish prediction, timing retention, dispersion and alignment, and locate the missing joint causal tests. These are conditional predictions for seasonal ecology rather than a universal confirmed adaptive mechanism.

## Tables and figures (development previews)

**Table 1.** Eighteen-destination environmental policy loss at assumed late/early ratio 4 and offset 14; equal-destination squared-day loss, not field fitness.

| Policy | Loss |
|---|---:|
| Historical cost-aware climatology | 88.2462 |
| Cost-aware trend | 123.0873 |
| Fixed historical median | 129.6656 |
| Cost-aware origin temperature | 135.2722 |
| Symmetric origin temperature | 207.9824 |

**Table 2.** Paired calendar-stage moments, within population-year, full valid annual-cycle archive. Different moment components, not fitted controller gains.

| Stage | Retention | Output/input variance | Inherited ratio | Residual ratio |
|---|---:|---:|---:|---:|
| Fall | .401490 | 1.715347 | .161194 | 1.554153 |
| Nonbreeding | −.012998 | .713616 | .000169 | .713447 |
| Spring | .330454 | .500694 | .109200 | .391494 |

**Figure 1.** Existing Wave31 conditional mismatch sign surface (development SVG retained): two nested-information cases, α_A and α_B. No biological prevalence estimate.
![Conditional sign boundary](../figures/payoff_b_nov29/figure1_wave31_sign.svg)

**Figure 2.** Resource feasibility and cue precision: free cue-value curves and fixed binary risk witness. Synthetic inputs labeled.
![Resource feasibility and information](../figures/payoff_b_dec10/figure2_resource_cue.svg)

**Figure 3.** Matched environmental policies (Table 1 and full twelve-cell comparator); no mixing of source-local forecasts with observable origin-only policies.
![Environmental policy comparators](../figures/payoff_b_dec10/figure3_policy_comparators.svg)

**Figure 4.** Calendar retention/dispersion and separate wigeon phase results with sample units and the peer-adjusted sensitivity. Separate panels, not combined effect sizes.
![Timing retention and dispersion](../figures/payoff_b_dec10/figure4_retention_alignment.svg)

**Figure 5.** Food-access early-departure bounds and proposed independent factorial design. Proxy moderator failures reported in text; no implied causal arrows from unrelated datasets.
![Resource access and joint test](../figures/payoff_b_dec10/figure5_resource_test.svg)

## Selected source identities and literature (development bibliography)

- Amaral et al. 2025. https://doi.org/10.1111/ddi.70033 (satellite-only forest source).
- Adams et al. 2025. https://doi.org/10.1002/ecy.70110; data https://doi.org/10.6084/m9.figshare.26050390.v2.
- Bauer et al. 2008. https://doi.org/10.1890/07-1101.1; Bauer et al. 2020, https://doi.org/10.1098/rspb.2020.0622.
- Brlík et al. 2026. https://doi.org/10.1038/s41559-026-03208-w; pinned archive https://doi.org/10.5281/zenodo.19821864 (v3, not verified identical to final release).
- Burgess et al. 2018. https://doi.org/10.1038/s41559-018-0543-1.
- Couzin et al. 2005. https://doi.org/10.1038/nature03236; Ioannou et al. 2015, https://doi.org/10.1086/681988.
- Dossman et al. 2023. https://doi.org/10.1002/ecy.3938.
- Herbert et al. 2022. https://doi.org/10.1111/1365-2656.13670; data https://doi.org/10.5061/dryad.2rbnzs7q3 (Zenodo 6086268).
- Kölzsch et al. 2015. https://doi.org/10.1111/1365-2656.12281.
- Lameris et al. 2025. https://doi.org/10.1111/1365-2435.70183; data https://doi.org/10.6084/m9.figshare.28660718.v2.
- Liu et al. 2026. https://doi.org/10.1111/1365-2656.70395 (stopover frequency and phenological sensitivity, established prior-art boundary).
- Nemes et al. 2024. https://doi.org/10.1111/1365-2656.14025; data https://doi.org/10.5281/zenodo.10094686.
- Ortega et al. 2023. https://doi.org/10.1038/s41467-023-37750-z.
- Rakhimberdiev et al. 2018. https://doi.org/10.1038/s41467-018-06673-5; data https://doi.org/10.5281/zenodo.1051134.
- Samplonius et al. 2018. https://doi.org/10.1111/gcb.14160.
- van Toor et al. 2021 (wigeon source; full bibliographic identity to be completed from pinned original source before submission).

See November 29 manuscript and supplement for full earlier source links, and companion evidence ledger for each added result, non-admitted result and source. No new source identity or journal priority claim inferred from publication titles.

**Submission HOLD.** This is a complete alternative narrative draft, not submission-ready typesetting. Remaining: source/permission and full bibliography review, durable executable archive including uncommitted scorers, final figure inspection and journal formatting, author review, and decision on whether the theory-led scope is sufficient without direct empirical tests. Prior manuscripts, source data and main unchanged.
