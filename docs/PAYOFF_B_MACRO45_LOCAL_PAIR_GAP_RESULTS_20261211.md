# Macro45 — local tracking and co-consumer timing separation

2026-12-11. Design ab1049b1be7f5b1d2dfab6ea791d5f87e9a08e0e. Post hoc reanalysis of Macro43, not independent evidence. The exact annual aggregate artifact 16420616050 (ZIP SHA256 1d0983d441c1eac8f1c621539ef71ac7cf091f6c6bf3a072c7f2aa89c1714630) downloaded and verified, including four member SHA256s and CRC. Same 19 years, 40 site-years, three sites. No raw individual data.

## Identified results

All quantities days²; intervals are algebraic bounds on the missing cross-species covariance, not confidence intervals. A = Great Tit, B = Blue Tit. P = local pair gap against both common-only schedules. DeltaA = gap change restoring A's observed local deviations with B's observed schedule fixed. DeltaB analogous. G is decrease in own squared historical-resource timing loss. Means of annual bounds under fixed weights.

| Reference / weighting | G_A | G_B | P bounds | DeltaA bounds | DeltaB bounds |
|---|---:|---:|---:|---:|---:|
| Past mean / year | 2.192937 | -1.272761 | [1.242002,3.705788] | [-2.281332,0.182454] | [-2.440142,0.023644] |
| Past mean / site-year | 1.717031 | -1.664800 | [1.280677,4.791572] | [-2.429134,1.081761] | [-2.525537,0.985358] |
| Past trend / year | 2.354424 | -2.625994 | [1.826684,2.246745] | [-1.656963,-1.236902] | [-1.837749,-1.417688] |
| Past trend / site-year | 2.342921 | -2.379278 | [2.018843,2.617430] | [-1.719030,-1.120443] | [-1.859213,-1.260626] |

17 of 19 annual pair gaps point identified (two-site years). Remaining 2020 and 2021 bounds retain unknown residual directions. A joint positive own gain and positive lower bound of DeltaA occurs in 3/19 mean-reference years (1996, 2000, 2010) and 5/19 trend-reference years (1998, 1999, 2000, 2012, 2013); only 2000 overlaps. B: 3/19 (1999, 2001, 2012) and 1/19 (2001). Equal-year omission envelopes for DeltaA: mean [-2.593981,1.740304], trend [-1.921866,-0.246825]. Site-year omission envelopes: mean [-2.733108,2.604950], trend [-2.110678,-0.176346]. Thus the primary result cannot establish positive separation; trend sensitivity robustly points to reduced separation instead. The aggregate P relative to BOTH common-only schedules is positive in every weighting and reference, but this is not the unilateral-refinement comparison.

Exploratory, not frozen in design: if both species instead use the average of their centered schedules, retaining their respective annual means, the per-species reference gain is (G_A+G_B)/2+P/4. Equal-year mean reference [0.770589,1.386535], trend [0.320886,0.425901]; omission envelopes cross zero. This descriptive constructed schedule need not be feasible.

## Interpretation and admission

Add as a negative/heterogeneous descriptive diagnostic to Dec10 evidence ledger, not as new support for the information-refinement theorem. Shared prey reference and co-occurrence do not establish a direct biological interaction, animal cue use, intervention, true optimal lag, or fitness. The restored local schedule is not an information treatment; Macro43 and Macro45 reuse known outcomes and shared site-years, so no meta-analysis or independent validation. Macro44 physical-reference result is distinct. Preserve all existing holds, negative temporal Dutch diagnostic, and submission HOLD. The exact three-site gap could be recovered from original paired site-year timing if source access permits; the present annual aggregate bounds are sufficient to reject an invariant positive direction across the two reference definitions, not to exclude positive effects in all systems. Next priority: joint direct cue-sharing and action-feasibility test, not repeated favorable proxy selection.

## Verification

Local exact scorer run twice with byte-identical complete JSON; four synthetic checks passed, all annual supports, gain identities, PSD/rank checks passed. Local scorer SHA256 cd2111fce0284f237ad9be81fe1b14d2960c8be4f3f5d685e398c31a3b03d7df; complete result JSON SHA256 dbab001561faaab433141abd90c1e852fd10aa5bfb96c2f463d8da62b8b3721c. Reproduce from downloaded source artifact with `python scripts/payoff_macro45_pair_gap.py payoff_macro43_aggregate.zip results.json`. This is a replay of aggregate inputs, not a raw-data replay. No main merge or submission.
