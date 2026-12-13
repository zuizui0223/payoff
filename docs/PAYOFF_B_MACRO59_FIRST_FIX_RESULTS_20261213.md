# Macro59 — first-observed-fix passage and subsequent geographic coverage

2026-12-13. Acquisition PR #496; scoring PR #497, scorer frozen at 9241f47e7edd5d769cccd399b35cde3416966e09. Same Bontekoe et al. 2023 study, doi:10.1098/rspb.2023.1268. Movebank control doi:10.5441/001/1.271; delayed doi:10.5441/001/1.276. New individual linkage of observed GPS passage and geographic coverage, not independent field replication.

## Acquisition and support

All four original GPS archives (1,287,203,503 compressed bytes) matched advertised MD5/size. Initial 49043767832 run yielded verified delayed2, other three stopped at strict single-member ZIP gate. Revised 49044147153 run passed all three remaining shards: each contained the exact CSV plus 176-byte AppleDouble sidecar (__MACOSX), whose name, magic and CRC were verified. No source substitution, credential use or access bypass. The later first-fix scorer independently validates reduced artifact CRC, original-source digest receipts, accepted counts, reference hashes, chronological support, and all six delayed shard permutations. Full source CSV CRCs were checked by acquisition jobs; the local scorer reopens reduced outputs, not 1.287 GB raw inputs.

| Shard | Raw rows | Admitted fixes | Daily rows | Birds |
|---|---:|---:|---:|---:|
| control |8621096|7790335|2664|19|
| delayed1 |9136163|7146009|3287|11|
| delayed2 |10377147|7794338|3599|16|
| delayed3 |10961211|8087184|3730|13|
| Total |39095617|30817866|13280|59|

Only valid visible fixes in first-year windows. All roster animals present. Natural group not included. Actual release dates not reconstructed from deploy-on-date or conflicting capture coordinates.

## Results

First-observed-fix definition requires initial north (>=47.5N), then band [44,47.5), then south (<44N), in strict first-fix order during July 1–October 31 of tagging year. This is distinct from the paper's first GPS burst-end definition. December 31 sensitivity gives identical outcomes. No missing case is coded as a verified non-migrant. Time is measured from July 1, not release. Within each comparison, means use identical documented-completer cohorts for entry, exit and duration.

| Group | Roster | Documented complete | Mean entry (d) | Mean exit (d) | Mean duration (d) | Median duration (d) |
|---|---:|---:|---:|---:|---:|---:|
| Control |19|17|53.686549|57.740503|4.053954|3.097870|
| Delayed |40|15|78.687370|81.207966|2.520596|1.971169|

Pooled delayed-minus-control contrasts: entry +25.000821 d, duration -1.533358 d, exit +23.467463 d. Exact rational-time identity exit difference = entry difference + duration difference. The group calendar gap decreases by 6.13%, not a measured individual delay recovery fraction. Although complete counts match the published aggregate, individual membership equivalence is not established; the delayed median differs from paper's 1.2 d because these are distinct estimands.

| Year/weighting | Control completers | Delayed completers | Entry diff | Duration diff | Exit diff |
|---|---:|---:|---:|---:|---:|
|2019|9/9|14/20|25.296551|-2.498932|22.797619|
|2020|8/10|1/20|27.254825|+1.952355|29.207180|
|Equal-year mean contrast|—|—|26.275688|-0.273288|26.002400|

The apparent duration advantage attenuates with equal-year weighting. 2020 has only one documented delayed completer, not evidence of a reliable reversal across years. These contrasts condition on passage, a post-treatment outcome, and are not treatment effects or overall migration times. Timing, captivity, condition, site and cohort may differ.

## Individual linkage and geography

Ten delayed completers (all 2019) pass within <=2 days; none of those ten has a documented fix south of 30N in the first-year archive; nine of the ten have a last observed date on/after January 31. Control has zero fast completers. For all roster birds, documented <30N: control 2/19, delayed 0/40. Median of individual minimum recorded latitude: 38.56N vs 46.88N (rounded aggregate). Monitoring is unequal: median valid days 64 vs 365, and 6/19 vs 25/40 have a last observation on/after January 31. The latter does not imply continuous monitoring or exclude death/censoring. Spearman duration vs minimum latitude among completers is -0.197 control (17), -0.280 delayed (15); January-coverage sensitivity -0.029 (6) and -0.256 (14). No strong evidence that an individual's faster passage predicts reduced geographic extent; no causal mediation. Latitude 30N is a new descriptive proxy, not the paper's 3000 km displacement endpoint, actual winter site, common environmental optimum or fitness. Earlier Macro57/58 distinct aggregate endpoints remain unchanged.

## Reproducibility

Scorer SHA256 e3765bd0528d62ab23a1723e8c17ff98181c570f583738654db063e029ca38ff, Git blob 33dad93d5fe5d8c1e9f8210fa87a1c9ca3cb1a69 matched the executed file. Full local aggregate JSON SHA256 954950169350322b42859937da1707c50a933c0737c4e1da37501b7d72058663. Two byte-identical executions, seven synthetic tests each. Reproduction: python scripts/payoff_macro59_first_fix_score.py REFERENCE.zip CONTROL.zip DELAYED1.zip DELAYED2.zip DELAYED3.zip results.json. Input artifact IDs/digests in compact receipt. No raw IDs or individual coordinates committed; main unchanged. Macro54 hold, Macro52 negative menu sensitivity and Macro56 weight-dependent environmental alignment retained. No information acquisition, physiological cost, target adaptation or fitness inference. Next empirical gate: fixed calendar observation deadlines and explicit partial-identification of geographic reach, rather than treating missing tracks as nonmigration.
