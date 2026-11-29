# Paired tit resource tracking versus synchrony — executed result, 30 November 2026

## Status

OBSERVATIONAL_DIAGNOSTIC_ONLY; NO_COEXISTENCE_IN_PRIMARY_POINT_ESTIMATES (0/3 sites). Exploratory reanalysis of existing source, not an independent prospective replication. CI 46280682914 success; source SHA256 verification, synthetic checks and all three frozen sites completed. Prior grain failures 46280547978 and 46280609292 retained; correction 6235c9e88351779a8d63301cd1abbdc10b3693d3 changes header-inclusive worksheet counts to 30,181 and 96 data rows, without changing analysis. Artifact 15317289970, ZIP SHA256 468beea62dd7c916c147f1c06f88448ec47533e90b64fd56fff69a4f79df1760 (reported by CI, not independently downloaded). JSON receipt recovered from exact CI log output.

## Frozen endpoint

Three paired-site series: 80 site-years total, 25 calibration, 55 evaluation, 10,346 original included brood rows in the paired series. First-egg date minus observed caterpillar peak minus species-specific historical mean offset from the disjoint first third. Risk R is squared deviation from that reference, NOT forecast MSE, independently known optimal date, or precision alone; M is squared relative difference after the fixed offsets. Year bootstrap intervals are pointwise, conditional on calibration, not simultaneous or corrected for serial dependence.

| Site | Matched years (cal/early/late) | Delta R_A (days²) | Delta R_B | Delta M | 95% interval Delta M | Coexistence on deletion |
|---|---:|---:|---:|---:|---|---:|
| Hoge Veluwe | 41 (13/13/15) | -181.08 | -139.01 | -3.85 | [-9.94, 0.32] | 0/28 |
| Oosterhout | 20 (6/6/8) | +31.21 | +33.31 | -2.79 | [-12.17, 3.81] | 0/14 |
| Vlieland | 19 (6/6/7) | -23.83 | -39.88 | -2.30 | [-13.95, 5.65] | 1/13 |

Neither species improved while pairwise gap worsened in any site-level point estimate. All three M intervals include zero. No alternate split or selected-site search. Joint bootstrap coexistence fractions 0.0450, 0.0807, 0.3443 are descriptive resampling fractions, not probabilities of the biological hypothesis.

Hoge Veluwe: both risks fell, but centered variances rose (+43.86 and +36.79 days²); mean offsets moved toward their historical reference. Do not call this increased interannual precision. The two species' risk intervals exclude zero, but M does not. Oosterhout: both risks rose while M fell, an imprecise reverse-direction illustration of shared departures (cross moment +33.66 days²; interval [-43.09, 101.81]). No demonstrated change in biological synchrony. Vlieland: both risk estimates and M fell, all three intervals include zero. The exact second-moment decomposition is algebra, not independent evidence of the Wave31 causal mechanism.

## Decision

Retain the null/negative proxy result in the integrated manuscript's empirical limitations. Do not claim Wave31 has been empirically verified or refuted: neither nested information refinement, individual forecasts, independently calibrated correction fractions, actual shared demand peak nor interaction consequences were observed. No direct causal test. A genuine test needs timestamped or randomized cue innovations plus an independently measured later correction opportunity and independently defined resource/interaction target. Do not reopen the previous Hoge Veluwe history or biomass gates. No merge or submission.
