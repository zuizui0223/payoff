# Macro57 — delayed release and geographic task attainment: published-count identification
2026-12-13. Parent Macro56 #493. Design 2d2bdfd683046285047d06699ffd889eb51ad5ac. Bontekoe et al. (2023), doi:10.1098/rspb.2023.1268, https://pmc.ncbi.nlm.nih.gov/articles/PMC10369029/ (Methods; Results 3a/3b; Figures 1/2 captions). All original outcomes were read before the design; this is a retrospective aggregate sensitivity analysis, not new individual data or blinded validation. The late-release intervention may combine timing, captivity duration, age, condition, site and cohort; random assignment/exchangeability not verified. Main comparator released aviary controls rather than naturally timed birds, but this does not remove those confounders.

| Published unit | Naturally timed | Control | Delayed |
|---|---:|---:|---:|
| Initially tagged |40|19|40|
| Classified migration/destination sample |23|12|32|
| >200 km (paper-defined migration) |23|12|15|
| >3000 km (paper proxy for sub-Saharan destination) |7|2|0|
| Complete 47.5–44°N segment |36|17|15|
| Median segment duration among completers, days |3.0|3.1|1.2|
| First-year survivors |13|6|23|

Distinct samples; never join them from counts. The conditional segment duration difference delayed vs control is -1.9 days (-61.29%); the proportion with documented complete passage is 37.5% vs 89.47% (-51.97 pp). It is not an estimate of actual unobserved completion or of common-destination arrival. Survival proportion is +25.92 pp vs control, +25 pp vs natural, not a pure treatment or fitness effect. No causal speed compensation claim because completion is post-treatment; wind support and changed social conditions are alternative explanations already discussed by the authors. Delayed classified migration proportion differs dramatically by year (14/17 in 2019 vs 1/15 in 2020), limiting generalization.

## New exact conservative identification calculation
For each endpoint and tagged group, let N be original group size, n classified, x observed positives. Treat all N-n unknowns as possible positives or negatives, even if early deaths or exclusion might restrict them. The feasible full-tagged-cohort fraction is [x/N,(x+N-n)/N]. Exact endpoint contrast bounds are delayed lower minus comparator upper, delayed upper minus comparator lower. Enumerate all integer missing-success counts in each group and verify extrema. This is a conservative finite-sample missing-outcome interval, not a confidence interval or population effect. Outcomes within each endpoint considered separately; no joint-individual or joint-endpoint assumptions.

| Endpoint | Natural bounds | Control bounds | Delayed bounds | Delayed − control | Delayed − natural |
|---|---:|---:|---:|---:|---:|
| >200 km |57.5–100%|63.16–100%|37.5–57.5%|[-62.50,-5.66] pp|[-62.50,0] pp|
| >3000 km |17.5–60%|10.53–47.37%|0–20%|[-47.37,+9.47] pp|[-60,+2.50] pp|

For >200 km, all 72 delayed-control missing-count combinations yield a negative difference. Even with comparator unknowns all negative, delayed group would require 11 additional successes to erase the observed gap, but has only eight unclassified birds. Delayed vs natural 161 negative, one tie, zero positive (162 combinations). >3000 km sign is not identified: delayed-control 66 negative, six positive; delayed-natural 159 negative, two ties, one positive. Five delayed unknown successes could reverse the >3000 km difference versus control if comparator unknown successes zero; eight against natural. Counts are logical combinations, not probabilities. The original published result on observed migration destinations remains separate from the deliberately conservative missingness sensitivity. The 200 km cutoff is migration classification, not fitness, intention, or attainment of a common seasonal optimum.

## Reproduction and admission
Local script scripts/payoff_macro57_aggregate_bounds.py SHA256 cefb37aca0efd51d96cd3bf7f96cf795d905e0ef5c7d57928941c05dde5c8ae2, committed blob 78bdc25eba2800f92807c7ec72ad4be4d55a07f7 matches local Git hash. Output SHA256 a22d2d3eb693aca39ad9b817af979451c7df290e9229289638561537c2293ef5. Two runs and stdout byte-identical. Four exact extrema checks against independent enumeration, all 468 count combinations retained (72+162 per endpoint). Reproduce python scripts/payoff_macro57_aggregate_bounds.py results.json. No external input file beyond source counts in code; individual rows/fits zero.
Metadata-only workflow added for article-linked code and three official Movebank DOIs listed at https://www.movebank.org/cms/movebank-content/literature. Local DNS failed for Zenodo/DataCite; no individual files acquired. Independent study source gives intervention context, not direct proof of PAYOFF-B information acquisition or pairwise welfare theorem. Previous Macro54 source HOLD, Macro56 weight-dependent alignment, Macro52 negative robustness result and submission HOLD unchanged. No main merge.