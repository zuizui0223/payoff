# When better seasonal tracking separates ecological partners

**Major Article — internal review revision, 10 December 2026.** Proposed running head: Better tracking, weaker synchrony. Theory-led article, not a journal-invited Synthesis. Five main figures; numeric tables and full evidence ledger are supplementary. Previous candidates and separate Theoretical Ecology manuscript retained. No author approval or submission implied.

## Abstract

Seasonal organisms can track a common environmental target more accurately without becoming more synchronous. We derive conditions under which refining one partner's forecast reduces its timing error but increases the squared pairwise timing gap, depending on shared information and later correction. For convex timing losses, relaxing an earliest feasible date weakly increases the value of richer information. When partners share the original forecast and timing bound, relaxing that bound also amplifies the timing separation caused by a unilateral refinement. This link predicts when resource release can expose otherwise hidden information asymmetry. Secondary analyses distinguish the relevant observables: origin-temperature policies underperformed equally cost-aware climatology in all 12 mean comparisons across 18 destinations; among 1,793 annual cycles (78 bird species), nonbreeding timing retention was lower than spring retention despite greater spring variance contraction; 224 Eurasian wigeon transitions showed subunit phase retention alongside increased phase variance. Resource-moderation tests were not robust, and a three-site interacting-bird comparison did not establish the predicted sign contrast. The theory specifies testable conditions for timing separation, not a demonstrated fitness consequence or natural causal mechanism.

**Keywords:** phenological mismatch; information; seasonal tracking; feasibility; migration; ecological interactions.

## 1. Introduction

Organisms interacting with a seasonal resource, a pollinator, or a breeding partner face different problems even when they occupy the same calendar. A local organism may sample conditions relevant to its own phenology; a migrant may need to depart before its destination is observable, while retaining opportunities for adjustment en route. Conversely, local responses may be developmentally irreversible, whereas migrants may have substantial recourse. Information and movement capacity cannot therefore be assigned simply by taxon. Equal shifts in dates could reflect common information, shared error, or independent constraints.

A shared seasonal target is insufficient for synchrony: its date may not be identifiable before commitment or implementable after a cue arrives. Throughout, we distinguish squared **timing separation** (a difference between offset-adjusted dates) from phenological mismatch in the fitness sense. The latter requires an independently established interaction benefit or loss; the former is the theoretical response variable (Visser and Gienapp 2019; Fisogni et al. 2025). Established work on seasonal cues, migration, optimal decisions, compensation and mismatch motivates this distinction (Bauer et al. 2008; Kölzsch et al. 2015; Burgess et al. 2018; Ortega et al. 2023; Dossman et al. 2023). We do not claim to introduce optimal stopping, Bayesian value of information, energetic limitations or phenological compensation. Instead, we ask **when individual tracking gains change the timing relationship between interacting organisms**.

We derive two conditional results that address different links in this question. First, we ask when a change in one partner's information reduces its individual error but disrupts synchrony, holding subsequent correction fixed. Second, we ask why the benefit of a cue itself changes when resource constraints remove early timing options. We then connect the two results on their shared quadratic-loss case, with common initial information and a common earliest feasible date. This yields a direct prediction: releasing a shared timing constraint can increase the separation produced by a unilateral information gain. The fixed correction fractions in the first result are not inferred from clipped policies, and the linked prediction does not extend to arbitrary unequal constraints.

We then examine three observable distinctions: whether a predictive relationship is usable and adds value against an adequate benchmark; whether retention of timing differences is equivalent to convergence or environmental alignment; and whether resource conditions identify feasible responses or just their correlates. Our analyses use different datasets and observation units, not a pooled effect or identified causal chain. A final interaction-level diagnostic and explicit prospective contrasts indicate what remains to establish.

## 2. Theory

### 2.1 A common target does not make individual accuracy equivalent to synchrony

Let H be a square-integrable seasonal target in days, after independently established species-specific fixed optimal lags are removed. Consider nested information sets I_A and I_A^+ for organism A, with I_A contained in I_A^+, and fixed information I_B for B. Define calibrated forecasts m_i=E[H|I_i], refined forecast m_A^+=E[H|I_A^+], innovation δ=m_A^+−m_A, G=E[δ²] and C=E[m_B δ]. Conditional-mean orthogonality implies E[m_A δ]=0 and E[H δ]=G, where G is the expected reduction in forecast MSE. These are properties of model conditional means, not assumed animal beliefs.

After ideal common-target correction, suppose Y_i=H+α_i(m_i−H), with fixed residual fractions 0≤α_i≤1. Zero means full correction. Let E_i=E[(Y_i−H)²] and M=E[(Y_A−Y_B)²], the squared offset-adjusted timing gap, not an observed loss of fitness. Change only A's precommitment information; keep the target, B's information, correction fractions and all costs fixed. Then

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

#### 2.3 Common feasibility connects individual information value to timing separation

Specialize section 2.2 to squared loss and a shared initial information set. On the same probability space let m=E[H|I] and n=E[H|J], with I contained in J. For a deterministic common earliest feasible date b, write a_0=max(b,m), a_1=max(b,n), and d_b=a_1−a_0. Both partners initially use a_0; only A receives J and changes to a_1. B remains on the old schedule. In contrast to section 2.1, these are one-stage constrained optimal dates without an additional later correction.

\[
\begin{aligned}
\Delta M_b&=E[d_b^2],\\
G_b&=E[(H-a_0)^2]-E[(H-a_1)^2]\\
&=E[d_b^2+2d_b(n-a_1)]\ge \Delta M_b .
\end{aligned}
\]

The identity follows by conditioning on J; the final inequality follows from projection onto [b,∞). When n<b, a_1=b and d_b≤0; otherwise n=a_1. As b decreases, |max(b,n)−max(b,m)| weakly increases pointwise. Consequently both the individual optimal information gain (section 2.2) and the new timing gap weakly increase when the common constraint is relaxed. A strict timing-gap increase requires positive probability that relaxation exposes a formerly clipped difference. If B instead already uses the refined schedule, refinement of A removes the gap and ΔM_b=−E[d_b²]. Shared information is therefore a discriminating control, not simply another high-accuracy treatment.

For an ecological illustration, suppose the two offset-adjusted activity curves have fixed Gaussian widths w_A,w_B, fixed total activity, and centers at their chosen dates. Their normalized temporal product integral is exp[−d_b²/{2(w_A²+w_B²)}]. Starting from matched dates, the expected overlap cannot increase when the common bound is relaxed in the unilateral-refinement treatment; under shared refinement the gap is zero. This follows pointwise, not merely from an increased mean squared gap. It is a fixed-shape encounter proxy, not measured interaction frequency or lifetime fitness. Changes in activity width, abundance, preferred lag, partner switching or interactions that themselves alter decisions require a different model.

The common-bound assumption matters. At μ=120, d=10 and q=.9 in the binary example, a shared bound b=125 gives unilateral gap 4.5 days² and individual gain 4.5; relaxing it to 110 gives gap and gain 64. If A retains b_A=125 but B has b_B=130, the same A refinement reduces the existing gap by 10.5 days² while still reducing A's loss by 4.5. Thus a resource intervention must specify which partner's feasible set changes. The general unequal-bound sign is not identified from the resource theorem alone (Supplement S1). This restricted link, rather than two juxtaposed single-actor and pair models, is the joint prediction tested in a proposed shared-versus-private cue experiment.

### 2.4 Observable timing is not a controller gain

Let X and Y be consecutive centered event times and β=Cov(X,Y)/Var(X). For their weighted linear projection Y=βX+ε,

\[
\frac{\operatorname{Var}(Y)}{\operatorname{Var}(X)}
=\beta^2+\frac{\operatorname{Var}(\varepsilon)}{\operatorname{Var}(X)}.
\]

A low retention β need not imply reduced variance; the residual includes all variation not linearly explained by X. This is a statistical identity, not a stochastic biological innovation identified from a regression. For environment-relative phase A−H, Var(A−H)=Var(A)+Var(H)−2Cov(A,H). Calendar-time convergence does not necessarily imply convergence in phase. A fitted β is not the α of section 2.1, the physical bound b, the cue accuracy q or an independently identified controller gain. This distinction directs our empirical diagnostics.

## 3. Evidence design

We separate exact theory, synthetic verification, secondary original-data analysis and published context. All empirical analyses are on previously published sources; some estimators and support were frozen before new scores, but related outcomes were often known. No claim of a blinded prospective replication. Full source identities, units, alternative models, unsuccessful gates and overlap are in the companion evidence ledger. Scenario rows and repeated stages are not independent samples.

**Predictability and feasible policies.** We retain the November forest and radar audits and add the completed, QA-limited 18-destination MODIS green-up and ERA5-Land environmental panel. For the new panel, 114 target-years have matched support for the nominal source quartet 250 km away, deterministic 25 km/day travel and origin-only temperature through a hypothetical cutoff. Target labels used for training end at t−2. Fitted asymmetric squared-loss expectile models and historical intercept-only comparators use the same past support and projection to earliest feasible arrival. Late/early cost ratios .25, 1 and 4 and four decision offsets (0,7,14,21 days earlier) are fixed. Equal-site means are descriptive; sites and years overlap with earlier analyses. No animal information access, travel velocity, costs or optimal dates are estimated. Of the predesignated annual QA candidates, 66 unresolved annual reconstructions remain on HOLD; the current 18-site sample is not a global representative frame.

**Timing retention and alignment.** We use the pinned Brlík et al. v3 archive (Zenodo 19821864, 27 April 2026; version of the concept DOI 18175801 cited in the published article), with complete common fall, nonbreeding and spring records and exact date/ID checks. Six of 1,799 common cycles fail calendar-year checks. The 1,793 retained cycles represent 1,737 individuals, 78 species, 216 populations and 379 population-years. Within-population-year variation arises from 1,704 records in 290 population-years, 171 populations and 69 species. Equal-population, then equal-year, then record weights define orthogonal species/population/year/record moments. The repeated-individual contrast uses the same 95 cycles in 46 individuals from eight species with contemporaneous leave-focal-out peer means. Those means are not measured environmental states. Past-only local and regularized pooled predictions (120 and 491 records) use nested subsets of the same archive. The complete 83-species source is not the evaluated panel.

For Eurasian wigeon (*Mareca penelope*; van Toor et al. 2021) we use 224 consecutive staging transitions from 28 birds (17 route pairs), with both source-faithful Jan–Jul temperature-growing-season reconstructions (NASA POWER and ERA5). We compare within-route-pair/year phase moments and decompose phase variance. For 90 later-year transitions from 11 birds and 12 route pairs, observed arrival is compared to arrival after past mean elapsed duration, relative to the current modeled onset plus historical mean destination phase. This is a retrospective benchmark of actual actions, not an optimized counterfactual or independent forecast. Both surfaces share the birds and dates. The original study reported slower passage of tagged than ring-marked birds; thus the sample is not assumed representative of untagged movement schedules. Nemes et al.'s four-species paired detections provide a separate study of annual versus mean spatial spring gradients (102 birds, 63 common first-leaf/NDVI records); no route pair repeats across years, and the realized destination anomaly is not necessarily available at commitment.

**Resource constraints.** We reanalyze Lameris et al.'s food-access experiment (Figshare v2) by confirmed departure within a fixed horizon in 59 dual-tagged releases, preserving unresolved events and weighting the 12 year-aviary cells. This is a selected release cohort, not an independently verified randomized intention-to-treat roster. A separate measured-mass endpoint has 74 records. Rakhimberdiev et al.'s 20 annual godwit observations and Herbert et al.'s 90 native minimum-stopover records test exploratory directional and calendar-pressure moderation, respectively, not the risk interaction in section 2.2. No biological calibration of b, q or fitness is available.

**Interaction-level check.** Retain the November 29 three-site Dutch great/blue tit diagnostic with common caterpillar-peak reference and disjoint calibration/evaluation years, alongside published ecological anchors. The offsets are historical mean offsets, not measured optimal demand dates; neither nested information nor correction fractions are measured. The direct resource–cue and partner-information experiments remain proposals.

**AI assistance and verification (author review pending).** Generative AI (ChatGPT, OpenAI) assisted drafting and revision, development of analysis and audit code, secondary analyses, and figure-rendering code. The analyses and deterministic figures are based on the identified source data, model equations and aggregate receipts rather than AI-invented observations. Code, derivations, outputs and citations require independent human verification and editing before submission; no such author sign-off is asserted here. Figure publication eligibility must be confirmed with the editors under the journal's AI policy.

## 4. Results

### 4.1 More information at the right time still requires a strong comparator

The earlier 104-link forest analysis found increasing detrended source–target correlation (.799 to .879), but its hypothetical pretarget gain depended on lead and reporting delay; the maximum later-minus-earlier contribution (+24.596 percentage points at ten-day lead and zero delay) is not an estimated optimum. The independent radar study had 582 forward-year predictions across 53-station source coverage; all four deadline scenarios preceded actual median passage, yet green-up provided negative mean gain in all four. Two stage-based uncertainty intervals include zero. These different targets must not be pooled.

In the completed 18-destination panel, at the nominal cutoff adding remote temperature to a local benchmark yielded mean MSE saving +3.754 days², median −0.915, with six of 18 destinations improving; omitting the highest-gain site changed the mean to −1.101. Only four sites improved over both local and calendar models. A local-temperature model is an oracle-like comparator, not necessarily an observable cue for a migrant. In a six-site subset, origin-only forecast MSE was 39.091 compared to calendar trend 38.425 and the historical median schedule 26.750. All 30 cutoffs preceded onset, but 19 onsets preceded the assumed earliest arrival. Thus chronological availability, added prediction value and action feasibility differ.

The completed 18-site cost-aware comparison provides the stronger policy diagnostic (Fig. 3; Supplement table S1). With assumed late/early cost ratio 4 and the decision 14 days earlier, refitting the origin model for asymmetric costs reduced pooled loss from 207.982 to 135.272 (11/18 sites improve). Yet the equally cost-aware historical climatology scored 88.246; 13/18 sites were worse with origin information, and every single-site omission retained the negative average origin gain. Across all 12 fixed cost/offset cells the mean origin gain relative to cost-aware climatology was negative; 11 retain that sign under every single-site omission. This concerns finite-sample learned policies, not a violation of nonnegative optimal value of information.

Waiting 14 days yielded mean gains +3.963, +5.973 and −5.404 at cost ratios .25, 1 and 4, respectively. The latter sign changes under site omission. In the earlier six-site symmetric analysis, imposing a tighter bound actually improved a noisy realized policy even while the constrained oracle worsened: for the 14-day comparison, feasible loss gain +13.682 and oracle cost +13.245. Clipping an inaccurate forecast can improve realized loss while removing options. No universal optimum, estimated fitness penalty or climate-driven degradation follows.

### 4.2 Seasonal stages have different retention and dispersion

Within population-year in the matched annual-cycle data, linear retention was .4015 in fall migration, −.0130 during nonbreeding and .3305 in spring migration. The spring-minus-nonbreeding contrast +.3435 remained positive under every single-species omission (.3246 to .4158), species-equal and record-equal weighting, and the fixed prediction subset. Nonbreeding retention was lower than spring and fall at all four nested levels. Brlík et al. (2026) already report the weak connection across nonbreeding and persistent migration-stage links in their 83-species compilation. We make no claim to discover that reset. The added estimands are within-group weighted variance decomposition, comparison of dispersion with retention and held-out schedule prediction on the explicitly pinned earlier version.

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

The principal contribution is a conditional, directional account of how more accurate seasonal tracking can create timing separation. In collective movement, individually informed leaders can already improve goal-directed performance while losing uninformed followers (Ioannou et al. 2015); in coordination games, public/private information structure has long been known to alter welfare (Morris and Shin 2002). Neither the general individual–group trade-off nor information-dependent coordination is new. Likewise, migration decision models have investigated predictive information and environmental variability (Bauer et al. 2020), and fuel thresholds can shape stopover departure (Schaub et al. 2008). Our narrower candidate contribution is the common-seasonal-target sign boundary under fixed correction, the explicit one-sided feasibility dependence, and their restricted connection: a shared binding timing floor masks separation due to a private forecast refinement, while releasing it exposes separation. This prediction concerns an intervention on information and feasible dates, rather than assuming evolutionary or equilibrium responses. It does not require strategic coupling; a true game with endogenous strategies or changing payoffs is outside these comparisons. Full priority has not been established.

The reanalyses show why familiar observations cannot stand in for those quantities. Remote weather may add little predictive value even before a hypothetical deadline; a cost-sensitive historical schedule can outperform a cost-sensitive cue model. Low temporal retention can occur alongside increasing dispersion, and a contraction of calendar-time variance need not improve alignment with resources or partners. Fuel availability may covary with departure without identifying responsiveness to future conditions. Rather than interpreting every negative result as an information barrier, the framework distinguishes noninformative cues, infeasible actions, learned-policy estimation error, residual timing variation, environmental-reference uncertainty and partner asymmetry. Several remain observationally equivalent in the present datasets.

The framework is not restricted to migrating species. Local flowers and pollinators may receive different environmental cues and have different developmental or duration constraints; mobile animals may update while travelling. A common target and independent biological lag must be established for each system. Interacting species may require overlapping activity windows rather than matching a single day. Section 2.3 gives a restricted bridge to overlap for fixed activity profiles, while real phenophase duration, abundance, partner switching and asymmetric reproductive responses can change the relationship (Fisogni et al. 2025). A squared timing-gap loss does not identify ecological interaction strength or population viability. This is why the paper retains measured timing outcomes separately from the illustrative payoff.

Two complementary prospective tests would discriminate the theoretical links. For the pair-mismatch result, refine A's predecision forecast while separately manipulating B's information overlap and later correction opportunity; calibrate common target, lags, forecast innovation and correction in independent trials. Test the sign contrast conditional on G>0 and B's information, at independent pair or colony units. For the resource–information result, independently assign a verified early-timing feasibility manipulation and richer versus garbled cues, preserving the target distribution, action loss and observation times. Compare the four optimal-risk contrasts in theory against actual measured timing losses and directional responses. A null interaction is expected if all posterior optima remain on one side of the relaxed boundary. A negative contrast under verified assumptions would oppose this application. The proposed worker-pair and resource factorial designs are not implemented experiments. For the linked common-bound prediction, hold both partners' original forecasts and independently validated earliest dates common, cross tight versus relaxed bounds with unilateral versus shared refinement, and retain a no-refinement control at each bound. Predicted contrasts are the change in A's individual timing loss, the squared gap relative to the matched baseline and, if fixed activity profiles are justified, their temporal product integral. This joint comparison is a new prospective extension, not an existing treatment in the Macro42 simulation.

Outcome completeness is a separate identification requirement. In the synthetic four-arm design, with loss bounded [0,C] and equal independent deletion probability p, the expected worst-case lower bound of the interaction I is (1−p)I−2pC. A positive expected lower bound needs p<I/(I+2C). For C=400 and hypothetical I=55.5, 6.49% is the threshold; for I=15.5, 1.90%. These are scenario-dependent, not recommendations for animal numbers or universally permissible loss rates. The blocked simulation used four independently assigned treatment units per block with shared target and four synthetic birds per unit: at two-day implementation noise, 32 blocks yielded 87.15% nominal one-sided rejection in the strong case, and only 23.275% for the worst-case lower-bound test at 5% missingness. More individuals cannot restore an unidentified sign without further assumptions or observations. Actual outcome limits, perceptible cues and ethical feasibility need pilot validation.

Limitations are consequential. No dataset jointly measures the decision-time information experiment, physiological feasibility, calibrated correction and interpartner mismatch. Earlier barnacle-goose and factorial recruitment gates remain unresolved; the Arctic tracking archive returned HTTP 401 and yielded no analyzed rows. The 18-site environmental panel is QA-limited; the 78-species calendar dataset is reused across multiple analyses, and possible membership overlap with other bird sources is not resolved. Inconsistent tracking dates, source-version differences and missing observation outcomes are retained. The complete bibliography, license/source-policy checks, durable review-accessible reproduction archive and independent author review remain required. The journal requires transparent disclosure of AI assistance and explicit editor permission for graphics generated by such tools; the present code-rendered figures are development material pending editor clarification. No natural information×resource interaction, fitness change, evolutionary hysteresis, or climate-driven deterioration of information is established.

## 6. Conclusion

Information can improve individual tracking without improving synchrony. A common binding timing floor can conceal the separation that a private forecast refinement would otherwise generate; its relaxation can reveal it, whereas sharing the refinement can remove the gap. The broader fixed-correction model identifies when this direction reverses. These are conditional results, not universal predictions for unequal feasible sets. Existing observations establish distinctions among predictability, timing retention and dispersion, while the causal resource–information–synchrony link and fitness effects require independent tests.

## Figures (development previews)

**Figure 1.** Existing Wave31 conditional mismatch sign surface (development SVG retained): two nested-information cases, α_A and α_B. No biological prevalence estimate.
![Conditional sign boundary](../figures/payoff_b_nov29/figure1_wave31_sign.svg)

**Figure 2.** Resource feasibility and cue precision: free cue-value curves and fixed binary risk witness. Synthetic inputs labeled.
![Resource feasibility and information](../figures/payoff_b_dec10/figure2_resource_cue.svg)

**Figure 3.** Matched environmental policies (Supplement table S1 and full twelve-cell comparator); no mixing of source-local forecasts with observable origin-only policies.
![Environmental policy comparators](../figures/payoff_b_dec10/figure3_policy_comparators.svg)

**Figure 4.** Calendar retention/dispersion and separate wigeon phase results with sample units and the peer-adjusted sensitivity. Separate panels, not combined effect sizes.
![Timing retention and dispersion](../figures/payoff_b_dec10/figure4_retention_alignment.svg)

**Figure 5.** Food-access early-departure bounds and proposed independent factorial design. Proxy moderator failures reported in text; no implied causal arrows from unrelated datasets.
![Resource access and joint test](../figures/payoff_b_dec10/figure5_resource_test.svg)

## Selected source identities and literature (development bibliography)

- Amaral et al. 2025. https://doi.org/10.1111/ddi.70033 (satellite-only forest source).
- Adams et al. 2025. https://doi.org/10.1002/ecy.70110; data https://doi.org/10.6084/m9.figshare.26050390.v2.
- Bauer et al. 2008. https://doi.org/10.1890/07-1101.1; Bauer et al. 2020, https://doi.org/10.1098/rspb.2020.0622.
- Brlík et al. 2026. https://doi.org/10.1038/s41559-026-03208-w; pinned archive https://doi.org/10.5281/zenodo.19821864 (version-specific v3; published article cites concept DOI https://doi.org/10.5281/zenodo.18175801; no newer version substituted).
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
- van Toor, M. L., S. Kharitonov, S. Švažas, M. Dagys, E. Kleyheeg, G. Müskens, U. Ottosson, R. Žydelis, and J. Waldenström. 2021. Migration distance affects how closely Eurasian wigeons follow spring phenology during migration. Movement Ecology 9:61. https://doi.org/10.1186/s40462-021-00296-0; tracking data https://doi.org/10.5441/001/1.dv5mm289.
- Visser, M. E., and P. Gienapp. 2019. Evolutionary and demographic consequences of phenological mismatches. Nature Ecology & Evolution 3:879–885. https://doi.org/10.1038/s41559-019-0880-8.
- Fisogni et al. 2025. Complexities of phenological shifts for plant–pollinator interactions and ways forward. Integrative and Comparative Biology 65:932–941. https://doi.org/10.1093/icb/icaf034.
- Morris, S., and H. S. Shin. 2002. Social value of public information. American Economic Review 92:1521–1534. https://doi.org/10.1257/000282802762024610.
- Schaub et al. 2008. Fuel stores, fuel accumulation, and the decision to depart from a migration stopover site. Behavioral Ecology. https://doi.org/10.1093/beheco/arn023.

See November 29 manuscript and supplement for full earlier source links, and companion evidence ledger for each added result, non-admitted result and source. No new source identity or journal priority claim inferred from publication titles.

**Submission HOLD.** Revised internal manuscript, not submission-ready. Remaining: author line-by-line mathematical and code review; full bibliographic and priority review; review-accessible executable archive including locally delivered scorers, licenses and source-policy checks; figure/AI-policy clearance; anonymized, double-spaced, line-numbered submission files; and decision on theory-led scope. No direct joint biological test has been completed. Prior manuscripts, source data and main unchanged.
