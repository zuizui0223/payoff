# Macro27 — asymmetric timing costs change the ranking of fixed timing policies

2026-12-07. Design frozen at b5d04f5d9a97f7724b65293c09443cd246814a14 after previous results known. Same six destinations, 30 target-years, 480 fixed Macro26 scenarios. Input bundle and predictions SHA256 verified; 1,440 row losses and 12 equal-site losses replayed against the previous tables, exact loss decompositions and constrained oracle bounds checked. Eight output files and stdout byte-identical on rerun. No models refitted.

## Main 14-day wait contrast

For error power p, early cost one, late cost r, loss is e^p+r*l^p. Equal-site waiting gain is G(r)=B+r*C (positive favors waiting). Linear G=1.3473376-0.5325709r; positive crossing r=2.529875. All six leave-one-site-out linear contrasts have positive crossings, 1.336 to 6.387. Quadratic G=11.8332704+1.8491697r; no positive crossing for the equal-site mean. Four of six sites nevertheless reverse from waiting to early decision at ratios approximately 0.499, 0.577, 5.793 and 9.644. The other two sites favor waiting across positive r. Leave-one-site-out squared crossings arise on excluding either x+047_y+066 (4.370; one evaluation year) or x+113_y+055 (21.525); four other exclusions preserve the pooled sign. At r=16, four of six sites favor early decision under squared cost, despite positive pooled waiting gain. This is evidence of weighting and tail sensitivity, not universal benefit of waiting.

The squared late-error component is lower for waiting (19.614 vs 21.463 days²), even though mean positive lateness increases (2.782 vs 2.250 days). Thus weighting mean duration versus severe deviations can produce different rankings. Under the assumed constraint, the oracle cost of waiting increases by 13.244925*r for squared loss or 2.354402*r for linear loss. Lower realized fixed-policy loss does not contradict a smaller feasible action set.

## Other deadlines and controls

At 7/21 day waits, positive squared crossings are 12.810/3.401 and linear crossings 1.523/1.111. These are retrospective fixed-policy contrasts, not optimized cutoffs. Across all 28 squared cost-ratio/offset combinations (ratios .25,.5,1,2,4,8,16), the historical median schedule has lower equal-site loss than both the origin-only and calendar-trend alternatives. No cost-aware policy was fitted. Linear and squared scales are separate sensitivity analyses; no estimated biological cost ratio.

## Claim boundary

Do not infer natural selection for early arrival or waiting, actual fitness, species-specific thresholds, or optimal timing from these data. The six sites and 30 years are the same previously opened panel; 480 scenarios are repeated comparisons. Cost ratio and loss function are assumptions. Early decision is not necessarily early departure. A distinct next gate is fitting past-only asymmetric policies and validating on separately fixed spatial/time holdouts, ideally with observed arrival and resource timing. No alteration of earlier results or main.

Reproducibility: payoff_macro27_asymmetric_cost_20261207.zip SHA256 f137f68bb55f409734d4ae4854ecb82e344c079663e8ff61c02f8e1f31e81375 contains script, all site components, exact breakpoints, ratio comparisons, decomposition and identical rerun logs; original input bundle referenced by hash.
