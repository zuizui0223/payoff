# Macro53 — exact observation-affordability regions

2026-12-12. Design 24d9999cb260cfca46adcb6339b5a0008442b014; parent Macro52 #489. Same 26 private deterministic policies, ex ante choice of one observation day and arrival rule, binary conditional-independent cues, physical travel menus, losses and matched day-1 D accuracy .75→.90. Add a common nonnegative fee phi per player choosing day 2. The fee is an assumed additional loss, not a measured biological cost or changed travel duration. Pure policy equilibria only; no mixed or adaptive stopping results.

## Exact continuum of fees

For profile p, player i's loss is l_i(p)+phi*d_i(p), where d_i=1 for day 2 and 0 otherwise. A profile can be a pure NE only if its own-date alternatives are no cheaper. An early player's cross-date deviations require phi >= l_i(p)-min_late l_i(deviation); a late player's require phi <= min_early l_i(deviation)-l_i(p). The intersection for both players and phi>=0 is a closed interval, possibly empty or unbounded. Thus all 676 profiles in each regime are accounted for throughout the continuum, including ties. For each baseline/treatment profile pair intersect their intervals. If either strict target-MSE decrease fails, the entire intersection fails the robust joint reversal. Otherwise retain its intersection with Delta l_A+Delta l_B+phi*Delta(d_A+d_B)<=0. Union these closed failure intervals and take the complement on [0,infinity). This is an exact all-pure-equilibrium criterion, not sampled fee values. The fee-excluded sensitivity uses the same equilibrium intervals but sets the fee slope in the total-loss comparison to zero. Loss numerators scaled by 80000; MSE by 800; fee endpoints represented in units 1/160000 to include half-integer roots. Finite upper endpoints of robust regions are excluded. A missing eventual threshold means no unbounded robust region, not zero cost.

## Results

The 18-policy restricted control reproduces 150/1296 robust joint reversals, including 6/729 reciprocal (both k>0). Main census 729 reciprocal cost tuples × 9 late cue mappings = 6,561 complete fee-region comparisons; additionally the known Macro51 center is scored at all nine mappings. Every mapping reproduces zero robust reciprocal cases at phi=0. At any nonnegative fee, only the same original six tuples ever exhibit robust joint reversal in each mapping. All six have one unbounded open robust interval above the listed threshold; no extra case, temporary-only or disjoint region. This is a conditional census of a synthetic grid, not a prevalence estimate. Fee-excluded and fee-included robust regions agree exactly for all scored comparisons (including center); this concerns the specific sign conjunction, not equality of total losses or individual incentives.

| Day-2 q_D / q_W | Thresholds across six original cases (strictly above) | Macro51 center threshold | Last possible late equilibrium (center) |
|---|---:|---:|---:|
| .90/.90 | .275 | .26 | .26 |
| .90/.95 | .275 | .26 | .26 |
| .90/1 | .275 (four), .375 (two) | .375 | .48 |
| .95/.90 | .3875 | .3725 | .3725 |
| .95/.95 | .3875 | .3725 | .3725 |
| .95/1 | .3875 | .3725 | .48 |
| 1/.90 | .5 | .485 | .485 |
| 1/.95 | .5 | .485 | .485 |
| 1/1 | .5 | .485 | .485 |

The threshold is strict: at equality at least one comparison fails. Across all six original cases, restoration occurs before all late equilibria disappear in .90/1 and .95/1, but not other mappings. In the remaining settings sufficiently expensive late observation suppresses the extra equilibrium and recovers restricted outcomes, which is a mechanism check, not a general new reversal theorem. Neither q nor phi is calibrated to natural organisms.

## Exact mechanism at Macro51 center

For q_W=.90 or .95, the last obstructing baseline equilibrium is A:D/day2/(3,4), B:W/day1/(3,4). Compare A's deviation to W/day1/(3,3), holding B's policy fixed. The late policy MSE=2.5-2q_D, gap=.75-.5q_D, path cost=1.5s_A. Early deviation MSE=1, gap=.5, path cost=.25. The fee threshold for this unilateral deviation is
phi* = 2q_D - 1.25 + k_A(.5q_D-.25) - 1.5s_A.
At the known center s_A=.26,k_A=.5 this is 2.25q_D-1.765, giving .26,.3725,.485; this matches the exact robust-region boundary for the six tested mappings. This derivation is conditional on the specified opponent and alternative, not a universal waiting-cost threshold; all other equilibrium comparisons are certified by the interval census. For q_D=.90,q_W=1 the robust threshold .375 is instead below last late equilibrium .48. At phi=.4275, baseline unique WW constant day3, MSEs 1/1 and total 2.5. Treatment has DD day1 (2,3)/(2,3), MSE .7/.7, total 4.56, and D/day1/(2,4) against W/day2/(3,4), MSE .4/.5, original loss 9.61, fee-inclusive loss 10.0375. Both comparisons reverse even though one late observation is still optimal in a treated equilibrium. Therefore costly observation can change which equilibrium blocks the sign result without literally deleting every late strategy.

## No-information-advantage control

Set late cue accuracy equal to early cue accuracy for the same mode within each regime (this control intentionally is not a matched late-accuracy contrast across regimes). D day2 policies are payoff/distribution-identical to their D day1 counterparts; W day2 policies map to day1 with weakly lower path cost and same distribution; for any positive chance of date 3, W day1 strictly saves .25 per such outcome. Late policies supply no novel payoff possibilities at fee zero. Hence each expanded equilibrium maps to an early equilibrium with equal payoffs, and each early equilibrium remains an equilibrium, because replacing any late deviation by its early counterpart is no worse. This is conditional on this nested menu and equal accuracy, not an arbitrary menu expansion result. Verified mapped profile sets and all MSE/individual-loss outcome sets in 1,458 expanded reciprocal games. Thus the Macro52 change does not arise from adding equivalent date labels or already available routes alone.

## Reproducibility and admission

Exact script scripts/payoff_macro53_affordability.py, executed Git blob 56ed6adf7f3bb71447bb047b465aac3118638a45, SHA256 5d6b505791f16a4206b716a37a84318e9c57a8c3a4d5394644489606f30c42ff. Full JSON SHA256 73f6daf3e7c36095a05c0b302787490f9332ded0ed9682f08034af5f28ddaf47, byte-identical replay. The initial local/Git mismatch was a single blank line, removed locally, exact blob and replay reverified. 36 independent direct state-enumeration matrices (24,336 profile pairs; center and first original tuple × nine mappings × two regimes) and 138 boundary/interior fee checks, including ties and fee-excluded comparison, pass. Full 63 primary cases include all feasible equilibrium intervals; all 6,561 census rows include exact robust intervals. Reproduce with python scripts/payoff_macro53_affordability.py macro53_results.json (NumPy, no external data). No CI claim. Local execution invocation originally failed, switched to ordinary container invocation and completed. Preserve Macro52 negative result, sparse Macro50 reciprocal region, Macro45 empirical negative/heterogeneous result, Macro44 support HOLD, main and submission HOLD. Next meaningful target: determine whether waiting/observation time cost and feasibility can be independently measured or bounded in an ecological study; optional adaptive observation model only if it identifies a distinct mechanism. No empirical data, continuous-time/stopping claim or literature priority.