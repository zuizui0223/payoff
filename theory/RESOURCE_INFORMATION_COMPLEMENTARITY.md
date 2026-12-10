# Macro39 — resource–information complementarity under one-sided timing feasibility

2026-12-10. Exact result for the declared reduced decision model, not a new general theorem of Bayesian decision theory. Parent Macro38 b50526f68d483ecddbd9903221c8cd9f43b9235a. Design fixed at 53edf9e33677f3d912882b68915b3dd7450d1aa8 before numerical checks. Existing actionability balance, compensated deadlines, and finite-signal recourse unchanged.

## Proposition: a resource boundary changes the marginal value of information

Let H be the seasonal target date and a the arrival date. Resources determine an earliest feasible arrival b; the choice set is [b,infinity). A cue experiment Z yields a posterior on H; a less informative experiment W is a state-independent garbling of Z. Let L(a,H) be a common loss. For each posterior assume its expected loss is continuously differentiable, strictly convex and coercive, with a finite unconstrained minimizer m_s. Assume finite state/signal sets (or sufficient integrability and differentiation conditions), and that changing b changes neither the information experiment, the state distribution, the objective, nor additional costs. The resource boundary itself carries no extra information about H. Define

    g_s(a) = E[L(a,H) | S=s]
    R_S(b) = E[min_{a>=b} g_S(a)].

The constrained action is a_s(b)=max(b,m_s). Since g'_s(m_s)=0, differentiating on either side of m_s gives

    dR_S/db = E[(g'_S(b))_+].

With H -> Z -> W, the tower property gives g'_W(b)=E[g'_Z(b)|W]. The positive-part function is convex, hence

    dR_Z/db >= dR_W/db.

For a stricter boundary b0 and a relaxed boundary b1<b0, integrate:

    [R_Z(b0)-R_Z(b1)] - [R_W(b0)-R_W(b1)] >= 0.

Equivalently the incremental information value V(b)=R_W(b)-R_Z(b) satisfies V(b1)>=V(b0). This is an exact complementarity between **earlier feasible timing** and **Blackwell-more-informative cues** for this one-sided convex problem. A strict gain requires a nonzero Jensen gap over a positive-length part of [b1,b0]: conditional marginal losses given rich signals within at least one coarse-signal group straddle zero with positive probability. If all posterior preferred dates lie on the same side of the boundary throughout that interval, the interaction is zero. Optimal conditional risk is used; a finite-sample learned policy can perform worse than a simpler comparator (Macro24–30) without contradicting the proposition.

Not a result for arbitrary expansions of arbitrary action sets. E.g. equal-probability states and two loss vectors (0,4),(4,0) give perfect-information value 2. Adding a hedge with loss (.5,.5) gives value .5: complementarity reverses for this nonconvex menu. The result also need not hold if feeding changes sensory accuracy or the target/fitness surface, if resources reveal H, if action costs change with the treatment, or if the resource set depends on the signal. These are separately identified extensions, not assumed away in interpreting organisms.

## Symmetric two-state witness and threshold

Let H=mu±d with equal probabilities, squared loss, symmetric binary cue accuracy q>=.5. Write s=d(2q-1), z=b-mu. Posterior preferred dates are mu±s, with realized constrained choices max(b,mu±s). Without a cue the action is max(b,mu). Exact free cue value in squared-day loss units:

    V(q,z)= [(s-z)_+²+(-s-z)_+²]/2 - (-z)_+².

If z<=-s, V=s²; if -s<z<0, V=(s-z)²/2-z²; if 0<=z<s, V=(s-z)²/2; if z>=s, V=0. For strict uptake with exogenous cost D>=0 at this same boundary, require V>D; if V(1,z)<=D, never use. Otherwise write the threshold q*=(1+s*/d)/2, with

    s* = z+sqrt(2D),                        z>=0
    s* = sqrt(D),                           z<0 and D<=z²
    s* = z+sqrt(2(D+z²)),                   z<0 and D>z².

Ties do not use the cue. In particular if b>=mu+d, even perfect information cannot affect the optimal arrival. A bound b>=mu clips advancement relative to the no-cue schedule for an early cue but may preserve the delay response to a late cue. Thus symmetric information does not imply symmetric behavior. This is a directional feasibility prediction, not measured cognitive asymmetry.

With mu=120, d=10, b=125 vs 110, q=.6/.9, risks are 125/120.5 and 96/36. Rich-cue improvement is 4.5 under the tighter bound and 60 under the relaxed one. Interaction=55.5 squared days. V(q=0.6,b=125)=0 but V(q=.9,b=125)=4.5, while corresponding unconstrained values are 4 and 64. Hence a single q-independent scalar multiplier r(b) cannot reproduce this continuous-bound model; this does not invalidate the previous reduced mixture formulation r*V_A within its own assumptions. With D=9, uptake thresholds are q*=0.962132 and 0.65 respectively. All parameter values are hypothetical, not calibrated.

## Readiness before commitment

Let energy accumulate continuously at fixed rate g>0 starting at time zero; readiness time t_R=max(0,F*-F0)/g, travel duration tau fixed. If observing a cue at t does not interrupt accumulation and the actor can choose any departure date after both t and t_R, then earliest feasible arrival is

    b(t)=tau+max(t,t_R).

Before readiness, waiting for a Blackwell-improved cue does not remove any otherwise feasible arrival dates. With no additional waiting cost the constrained risk weakly decreases through readiness. After readiness, the boundary moves later and the earlier result applies to the loss of options. This plateau is a temporal opportunity result, not free feeding or absence of mortality/stress. It is not a general solution to sequential stopping; a richer dynamic model would require an explicit stock/cost process, mortality and observation times.

## Executed checks and evidence boundaries

scripts/payoff_macro39_resource_information.py is byte-identical to the executed local program (git blob bf6225db4a54d76cb69744efb0ac2e23a93621ec). 1,323 grid cells (q=.5..1, 21 b offsets, late/early ratios .25/1/4), 441 closed-form symmetric comparisons; maximum difference 2.85e-14. 256 seeded random finite experiments (four states, five rich signals, three garbled signals) and 1,792 boundary-derivative order checks; 142 strictly positive interactions and 114 numerically zero, no negative beyond tolerance (minimum -7.28e-12). Derivative finite-difference max absolute error 0.0001251, below fixed 0.001 audit tolerance; this is truncation/numerical error, not exact arithmetic. The random-case proportions are not biological frequency estimates. 25 threshold and 24 pre-readiness plateau checks, counterexample passed. Two output files and stdout matched byte-for-byte on rerun. Exact risks computed by posterior asymmetric-quadratic minimization, not sampled biological observations.

## Empirical identification / manuscript boundary

Macro38 food manipulation supports examining resource-dependent opportunity, but neither the earliest feasible date nor cue quality was identified there. Tagged 59-bird 14-day confirmation contrast 24h vs 12h is +17.5 pp, possible difference bounds +1.25 to +49.17 pp conditional on accepted dates; stricter date sensitivity -5 to +49.17 pp, archive-roster bounds also span zero. No estimate of b, q, D or fitness may be obtained by substituting these departure yields or body masses into the model. Prior tracking/forecast results, including negative/weight-sensitive ones, stay unchanged.

Distinct factorial falsification: manipulate or independently identify both early timing feasibility (e.g. randomly assigned food access plus independently validated readiness and travel constraints) and pre-decision signal precision (a documented richer experiment and its garbling, independent of resource provision). Keep target-state distribution, loss scale, observation times and action costs comparable. Measure the later target directly, not only a cue; record all assigned individuals and unresolved outcomes, independent assignment units, actual actions and time of readiness. Compare the resource-relaxation reduction in predeclared timing loss under rich vs coarse cues, plus early- vs late-cue action shifts. The predicted nonnegative difference-in-differences applies to optimally chosen actions under the assumptions; actual behaviors are testable proxies, not automatically optimal. Check whether boundary sits between posterior optima, otherwise a null interaction is expected. A negative contrast under verified assumptions would falsify the application. Confounded temperature cues that also fuel development do not satisfy the independent-experiment design. No such joint dataset in Macro38; do not claim causal support or fitness.

Prior art: Bauer, McNamara & Barta (2020), Proc R Soc B 287:20200622, doi:10.1098/rspb.2020.0622, already develops migration decisions under environmental variability and predictive information; Schaub et al. (2008), Behav Ecol, doi:10.1093/beheco/arn023, examines fuel and stopover departure; Lameris et al. (2025), Funct Ecol, doi:10.1111/1365-2435.70183, experimentally varies food access. Generic VOI, Blackwell order, fuel limitation, constrained optimal decisions and sequential learning are established. The narrow contribution here is an explicit boundary-dependent, directional, testable resource–cue interaction within PAYOFF. Priority not established by a limited literature screen. No main merge.
