# Macro60 — documented geographic reach at common calendar deadlines

2026-12-13. Parent Macro59 #497; design b1d0cef73f9750f96c185be3a315d01705ce811e. Same Bontekoe et al. 2023 (doi:10.1098/rspb.2023.1268), Movebank control and delayed rosters. No new source requests or independent field data. Reopened exact five authorized archives, verified outer SHA256, CRC, original MD5/size receipts, reference hashes, reduced table hashes, counts and temporal/geographic support. Loader is a standalone port of Macro59's verification/merge routines with outer artifact hashes pinned explicitly. 59/59 birds, 13,280 daily rows from 30,817,866 admitted GPS fixes. No exact release-date imputation; no natural group; no post-treatment exclusions.

## Primary observed endpoint

For each roster bird, count at least one valid visible fix strictly south of a given latitude from July 1 in tagging year to the specified inclusive calendar date. This is documented geographic reach, not chronological complete passage, true unobserved reach, route completion, winter destination or fitness. At <44N by Oct31: 17/19 control (89.47%), 15/40 delayed (37.5%); difference -395/760=-51.973684 percentage points. Exactly the same counts when requiring two distinct observed dates south of threshold. This numerical agreement with Macro59 passage counts does not make the endpoint identical to strict chronological passage. 2019: 9/9 vs 14/20, -30 pp; 2020: 8/10 vs 1/20, -75 pp; equal-year mean -52.5 pp. This is between-group description under a compound late-release intervention, not a pure timing causal effect.

All fixed deadlines, cells are documented counts control/delayed:

| Deadline | <47.5N | <44N | <40N | <35N | <30N |
|---|---:|---:|---:|---:|---:|
| Aug31 |19/0|15/0|4/0|1/0|0/0|
| Sep30 |19/27|17/15|9/0|6/0|2/0|
| Oct31 |19/27|17/15|10/0|7/0|2/0|
| Nov30 |19/28|17/15|10/0|7/0|2/0|
| Dec31 |19/29|17/15|10/0|7/0|2/0|
| Jan31 next year |19/29|17/15|10/0|7/0|2/0|

No additional documented <44N successes in either group after Sep30. Delayed 10 fast and 5 other documented Macro59 passage completers all lack observed <40N through Jan31, so this is not specific to fast birds. No causal speed/geography mediation. All individuals count even if they have no complete passage.

## Partial identification and coverage

If validated observed positives are true but every undocumented outcome can be either value, actual reach in each group lies in [x/N,1]. At <44N Oct31 delayed-control difference lies in [-62.50,+10.53] pp: sign not identified without observation assumptions. To erase documented gap at least 21 of the 25 undocumented delayed birds must actually have reached <44N by then (best case all two undocumented control birds did not). This is an exact tipping point, not a probability.

Conditional sensitivity: call nonhits negative ONLY under assumption that no passage is missed before first observation or between observations for birds first recorded by Aug31, recorded on/after deadline, with maximum successive observed-date gap <=g days (g=1,7,14), including through first date at/after deadline. In Oct31 primary cell, 15 delayed nonhits meet even g=1; zero control nonhits do. Remaining unknown 10 delayed, two control. Delayed actual reach under assumption [37.5,62.5]%, control [89.47,100]%; difference [-62.5,-26.973684] pp; all three g yield same primary interval. Year-specific conditional upper limits -15 pp (2019), -40 pp (2020), equal-year bound [-62.5,-27.5] pp. Jan31 same endpoint conditional bound [-62.5,-16.973684] pp. Across all 30 deadline/latitude cells, 23 have strictly negative upper bound under each g, zero under unrestricted assumptions. These are dependent descriptive cells and not tests. <30N sign unresolved even conditionally. Do not present observation continuity as proof of actual nonreach; crossing between even daily fixes or before first observation remains possible. Even if all 10 unknown delayed nonhits actually crossed, erasing the gap would require at least 11 of the 15 assumption-supported negatives also to be missed crossings.

Coverage at Oct31: 9/19 vs 29/40 observed on/after deadline; 9/19 vs 29/40 observed within last seven days; mean fraction of July1–Oct31 dates observed .46855 vs .91687. This is calendar observation coverage, not survival status, proof of continuous tracking or accuracy of no-hit classifications. The conditional analysis explicitly allows every other outcome to be unknown; no censoring model or detection probability estimate.

## Replay

Run python scripts/payoff_macro60_deadline_reach.py macro58_reference.zip macro59-control-reduced.zip macro59-delayed1-reduced.zip macro59-delayed2.zip macro59-delayed3-reduced.zip macro60_results.json. Exact inputs are previous five artifact IDs and hashes; no raw coordinates or identities exported. Local full JSON and stdout byte-identical across two executions, seven synthetic checks, all six shard merge permutations, 180 direct group count checks, monotonic deadlines/latitude nesting, exact Macro59 classification replay. Git blob dab66990dabe8ce6d632255064bcf18fdb5fed79 matches executed SHA256 04f2a3d3284551a0ebd67dce51793ec18e5890827b624a55c6309c47c62a045a. JSON SHA256 305f1e5bd89b248774d4a990d9f372533f813324cdde88bbdee82431ee1b2e0d. No CI run claimed; full JSON regenerates from verified prior reductions. All earlier holds preserved, main unchanged, no submission. Interpretation: local speed adjustment does not establish comparable documented geographic progress, and neither implies seasonal environmental or fitness benefit. Next prioritize connecting this bounded evidence to the integrated paper and independently measured seasonal/resource targets, not selecting more latitude cutoffs to maximize a contrast.
