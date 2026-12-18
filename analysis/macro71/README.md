# Macro71 | Hatching coordination in Locusta migratoria

Exploratory reanalysis of two open experiments, 18 December 2026. The primary PAYOFF feasibility-by-information contrast remains unidentified. No change to the frozen article.

## Could reassignment of partners alone reproduce the observed gaps?

[Tanaka 2017](https://doi.org/10.3897/jor.26.20935), Fig. 13 (p.112). Eggs from different pods were held singly on day 10 and put into mixed contact pairs on day 12. Other eggs from each source pod remained isolated. We used the upper and lower control histograms in A and B and the measured pair intervals in C and D. We did not infer identities from hatching order.

For two fixed empirical distributions of isolated hatching times, the least possible mean squared separation over all couplings is the integrated squared difference between their quantile functions. For x ≤ x′ and y ≤ y′, crossing assignments adds 2(x′−x)(y′−y) to the sum of squared gaps. Sorting therefore minimizes cost. Replicating each empirical distribution to their least common multiple of sample sizes preserves every observation's probability mass, allowing unequal sample sizes. Independent pairing averages over the full Cartesian product. Neither calculation adds biological replicates.

| Pod laying dates | Isolated n | Contact pairs | Independent | Minimum | Contact observed |
|---|---:|---:|---:|---:|---:|
| Same day | 32, 28 | 14 | 268.44 | 42.92 | 9.29 |
| One day apart | 17, 20 | 21 | 527.81 | 436.12 | 14.76 |

All three outcome columns use hours squared. Mean recorded contact intervals were 2.43 and 2.76 h. Contact values were 78.4% and 96.6% below the respective empirical minima. Even shifting each isolated time by up to one hour toward its partner and increasing each observed gap by one hour leaves bounds of 24.33 vs 15.14 and 358.30 vs 21.29. Applying the same tolerance after deleting any one isolated observation or one observed pair leaves worst margins of +2.70 and +299.82 h². These are deterministic stress tests.

Reassignment preserving both observed isolated distributions cannot account for the two contact histograms. The control eggs are distinct from the paired eggs. Sampling differences, brood effects, selective inclusion, physical contact and signal exchange could change the distributions. These two examples do not estimate a population treatment effect or a developmental interaction. Figure 14 reports 38 pod comparisons and increasing residual separation at large baseline gaps. We did not treat these as independent replications of Fig. 13.

## Does response depend on playback timing?

[Sakamoto et al. 2019](https://doi.org/10.14411/eje.2019.030), [publisher PDF](https://www.eje.cz/pdfs/eje/2019/01/30.pdf), Fig. 7B–D. One recorded bout of 40 vibrations over 101 seconds was delivered to isolated eggs. Printed variances in h², n=12 per curve.

| Lead relative to isolated control mean | Isolated control | Stimulated | Ratio |
|---|---:|---:|---:|
| 36 h | 213.5 | 661.2 | 3.10 |
| 11.5 h | 213.5 | 80.3 | 0.376 |
| 5 h | 124.9 | 0.2 | 0.0016 |

Ratios are descriptive and the smallest printed variance is rounded. The comparison uses isolated controls throughout. The paper also compares with intact masses, a different reference. B and C show identical control curves and D has a different baseline. Do not pool these panels as independent trials. Values come directly from the labels. Reading cumulative steps did not recover exact variances, so no individual records, confidence intervals or tests were reconstructed. Twice the sample variance equals mean squared separation over all distinct within-group pairs. This identity supplies a dispersion diagnostic only. It does not generate observed interaction pairs.

## Implication for the theory

A common pulse can coincide with either wider or narrower dispersion depending on its timing. Heterogeneous readiness and feedback are credible alternatives to a change in forecast accuracy. A follow-up needs two independently validated common readiness bounds, a fixed target and comparable cue reliability, with pulse access randomized to one or both partners at each bound. Include neither as a baseline, prevent cross-talk, measure both times and track failed hatches. Delivery time alone cannot stand in for a bound. If the pulse simply triggers hatching, interpret the experiment as a test of responsiveness, outside the forecast model.

## Reproducibility

Run `python replay.py > fresh.json` and `cmp fresh.json results.json` under Python 3.12. For the original publisher PDFs run `python verify.py Tanaka2017.pdf Sakamoto2019.pdf` with PyMuPDF and NumPy. Both file hashes are pinned. Pixel checks cover 230 histogram positions in Tanaka's figure. Sakamoto's variance labels were read manually. No original PDF is redistributed.
