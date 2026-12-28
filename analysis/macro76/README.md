# Macro76 | Red-eyed treefrog hatching after vibrations

Run `python analysis/macro76/analysis.py` from the repository root and compare stdout with results.json. Uses Macro75 results.json. All plot coordinates are manual readings at twice PDF point dimensions. Decimal output supports replay, not biological precision.

## Wild deaths on days four to six

[Warkentin et al. 2006, Fig. 6](https://doi.org/10.1016/j.anbehav.2005.06.007) followed 52 wasp-attacked clutches with assignable timing at Ocelot Pond in 1998. Two daily checks define each interval approximately. Wasp deaths in bins 4–5 and 5–6 account for about 5.47% and 1.14% of the original eggs per clutch. The seven bars sum to 47.92%, consistent with the reported 48%. These are chronological bins, not the final 48 hours aligned to each hatch.

[Warkentin 2000, Table 1](https://doi.org/10.1006/anbe.2000.1508) reports 23.5% wasp mortality over development across 122 clutches. If the 52 are nested in these 122 with identical accounting, their contribution is 52/122 × 6.61%. Allocate none or all of the remaining wasp deaths (23.5% − 52/122 × 48%) to these bins. The resulting full-sample range is 2.82–5.86% of original eggs, or 2.67–6.27% allowing ±2 pixels per late bar and rounding of totals. This is a conditional accounting bound. Clutch IDs are unavailable. Neither range accounts for sampling uncertainty. Snake deaths are not dated in that table. Early escape removes eggs from observation. Neither all-cause risk among eggs still alive on day four nor forced-wait mortality q can be inferred here.

## Vibration responses

[Warkentin 2005, Fig. 6](https://doi.org/10.1016/j.anbehav.2004.09.019) reports ten-minute responses of five-day clutches. Two snake stimuli each had ten clutches and two matched rain stimuli each had five per pair (40 clutches total). Equal clutch weighting gives snake hatching t ≈ 24.60% and rain hatching f ≈ 0.84%. Coding hatching as positive yields balanced accuracy (1+t−f)/2 ≈ 61.88% (61.60–62.12% under ±2 pixel reading changes only). The two clutch response rank AUCs are 1−U/100 from U=0 and 1. These measure separation within these playbacks. Neither behavior nor ranks identify sensory accuracy or transfer to new recordings.

## Survival to age seven

[Willink et al. 2014, Exp. 2 Fig. 5](https://doi.org/10.1007/s10682-013-9661-z) provides E and L for day-four and day-six hatching in single-predator treatments. See Macro75 for extraction. Preemptive advantage E−(1−q)L changes sign at q_star. Do not insert the field fractions above.

Separately assume one disturbance with attack probability p, otherwise rain. Assume five-day playback responses apply on day four, escape survival h and waiting survival w during attack, no later egg risk, and transferable aquatic survival. Relative to always waiting, gain is pt(hE−wL)−(1−p)f(L−E). The interval in results gives p where this beats both fixed actions, also requiring (1−p)(1−f)(L−E) > p(1−t)(hE−wL). We set h=1 and w=0 as an optimistic limit. Separate variants halve h or set w to 0.1. No wasp escape estimate is assigned to snakes.

| Predator | q_star | p range beating both | Gain vs waiting at illustrative p=2%, percentage points |
|---|---:|---:|---:|
| Libellulidae | 9.73% | 0.37–12.41% | +0.337 |
| Aeshnidae | 43.93% | 2.61–50.74% | −0.046 |
| Belostomatidae | 57.53% | 4.43–64.04% | −0.247 |

At 2%, perturbing E and L independently by one reported SE and playback endpoints by ±2 pixels preserves the first and last signs. The middle sign varies. This is sensitivity, not a confidence interval. The example was chosen to illustrate reversal, not estimated from nature. Assuming random assignment to one predator environment per hatchling, linear averaging predicts positive gain above 12.1% Libellulidae exposure with the balance Aeshnidae, or 42.3% with the balance Belostomatidae. These are exposure weights, not predator abundance. Simultaneous predators may interact. A field test still needs linked day-four risk sets, cause-specific losses and hatch times, attack frequency among comparable disturbances and survival under measured mixed communities.
