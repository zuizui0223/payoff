# Macro74 | Survival consequences of hatching schedules

Targeted public evidence review and secondary calculations, 27 December 2026. No pooled estimate across taxa. No edits to frozen manuscript.

## Biological question

The locust contact experiments quantify a mean date and a within-pair interval. [The recent locust study](https://doi.org/10.1111/ens.70037) discusses predator avoidance as a possible explanation. We found no Locusta experiment in this search that assigned synchrony and followed the same units through predator exposure. No conversion of the Macro73 hours into survival is justified.

## Sibling age gap and cannibalism

[Schausberger & Hoffmann 2008](https://doi.org/10.1111/j.1365-2656.2008.01440.x), Fig. 1 and sibling experiment. One newly laid Phytoseiulus persimilis egg was placed with an older sibling. The treatment is age at pairing. Actual hatching intervals are unavailable. The outcome is junior survival to the protonymph stage. The alternative outcome was cannibalism. The 103 cages do not establish total brood fitness.

| Other prey | 24 h | 48 h | Survival difference, pp | Sample odds ratio (conditional 95% CI) | Fisher two-sided p |
|---|---:|---:|---:|---:|---:|
| Absent | 13/25 | 21/25 | +32.0 | 4.85 (1.12–24.36) | 0.032 |
| Present | 22/25 | 24/28 | −2.29 | 0.82 (0.11–5.46) | 1.000 |

The counts came from the indexed figure transcription. Direct PDF image retrieval failed. Adding 0.5 per cell in a log-odds Wald calculation reproduces both published Z and p pairs to three decimals. This agreement checks the transcription without establishing which correction the authors used. Uncorrected counts enter all exact tests. Both single-stratum tests and confidence intervals were checked against SciPy.

The difference of risk differences is +34.29 percentage points. The odds ratio for the age effect without prey divided by that with prey is 5.92 (conditional exact 95% interval 0.48–71.85). For each prey stratum fix both margins. Condition also on total 48 h survivors across strata, eliminating a common age effect under the null. Enumerate feasible splits using products of hypergeometric weights. The probability-ordered two-sided p is 0.133. The equal-tail interval inverts the distribution weighted by powers of the ratio of odds ratios. This tests interaction on the odds scale. Independent cages are assumed. Maternal clustering cannot be recovered. A difference in significance between strata is insufficient to establish moderation.

## Timing, predators and duration at risk

[Willink et al. 2014](https://doi.org/10.1007/s10682-013-9661-z), Figs. 4–5 and Results. Agalychnis callidryas entered water at age 4 or 6 days. Initial length was 9.84 vs 12.00 mm, an 18% difference. The first experiment compared equal aquatic durations. Early hatchlings experienced higher mortality with giant water bugs and lower mortality with aeshnid larvae. In the second experiment, at the common age of seven days, early hatchlings had two extra days of aquatic exposure. Late minus early survival was positive for all three predator groups, with 10 tanks per treatment per predator. These are published summaries from separate experiments. They do not trace the same individuals or measure sibling synchrony.

If remaining in eggs for two days adds an independent mortality probability q, while early hatching avoids that risk completely and aquatic survival stays fixed, early hatching breaks even when q = (L−E)/L for day-seven survival L and E. As L cannot exceed one, the reported survival gaps give lower bounds on the required egg mortality at the point estimates. These are scenarios, not estimated field risks or statistical confidence limits.

| Aquatic predator | Necessary minimum (%) | If L = 0.90 (%) | If L = 0.80 (%) |
|---|---:|---:|---:|
| Belostomatidae | 53.5 | 59.4 | 66.9 |
| Aeshnidae | 23.5 | 26.1 | 29.4 |
| Libellulidae | 9.0 | 10.0 | 11.3 |

The field [green turtle study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4947888/) also found group-dependent protection early in the evening. Its Dryad CSV was unavailable to this session. It measures emergence group size and crab predation, so it supplies context only.

## Proposed discussion text

Timing adjustments can change both the developmental state at exposure and the duration of exposure. In red-eyed treefrogs, the early hatchling advantage against aeshnid larvae during the first aquatic day reversed in a separate comparison at a common age (Willink et al. 2014). In predatory mites without alternative prey, a larger sibling age gap increased junior survival (Schausberger & Hoffmann 2008). Such contrasts motivate measuring partner-specific survival at a common endpoint before assigning a fitness value to a smaller timing gap.

## Reproduction

Run `python analysis.py > replay.json` and `cmp results.json replay.json`. Python standard library only. Inputs are inside the script. No raw individual records were inferred. The factorial forecast-by-feasibility prediction remains untested.
