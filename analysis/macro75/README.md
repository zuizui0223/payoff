# Macro75 | When can hatching early improve survival to day seven?

This analysis separates a decision before danger from a response during a direct attack. It uses two published studies of Agalychnis callidryas in Panama. The scenarios below combine different cohorts. They do not estimate a field treatment effect or the two-partner PAYOFF interaction.

## Measured aquatic outcomes

[Willink et al. 2014](https://doi.org/10.1007/s10682-013-9661-z), experiment 2, [Fig. 5, p. 112](https://www.bu.edu/cas-promotion/files/2014/11/47.Willinkal2014-EvolEcol-CostofRisk-InducedEarlyHatching.pdf). Compare survival to the same age after hatching on day four (E) or six (L). Late hatchers were assumed safe in their eggs before water entry. The figure shows ten tanks of twenty per predator and treatment. Tank means are the experimental evidence. We recovered means from vector error-bar midpoints and rounded to the 0.005 grid implied by equal tanks. The three recovered differences agree with the text. No tank data or independent animal-level replicates were reconstructed.

| Aquatic predator | E | L | Egg mortality at break-even | One-SE sensitivity range |
|---|---:|---:|---:|---:|
| Libellulidae | .835 | .925 | 9.73% | 5.03–14.25% |
| Aeshnidae | .300 | .535 | 43.93% | 25.74–57.95% |
| Belostomatidae | .395 | .930 | 57.53% | 50.32–64.50% |

Before an attack, if remaining in eggs adds probability q of death during days four to six and surviving eggs retain L, the early advantage is E − (1−q)L. Its zero is 1−E/L. Each range moves both plotted means by one standard error in opposing directions. It is a sensitivity calculation. At a hypothetical q of 30%, the differences are +18.75, −7.45 and −25.60 percentage points in table order. Local field q for those two days remains unknown.

## What a direct attack changes

[Warkentin 2000](https://doi.org/10.1006/anbe.2000.1508), pp. 507–508. In directly attacked eggs, 15 of 17 hatching embryos escaped and 2 of 26 nonhatching embryos were counted as alive despite injuries. Observations include four- and five-day embryos. These conditional frequencies may reflect readiness, placement, damage and clutch dependence. The whole-incubation fraction killed by wasps in Table 1 has a different time window and denominator from q.

In a one-event scenario, use h = 15/17 and w = 2/26 for immediate survival under attack. Assume subsequent survival E after escape and L for the two remaining embryos. This deliberately ignores any injury or age effect on subsequent survival. An attack response improves expected survival if h exceeds wL/E. The resulting minimum escape probabilities are 8.52%, 13.72% and 18.11% in table order. The point estimate h exceeds all three. This is a cross-study calculation. No individual was followed from a wasp attack through these aquatic treatments.

## Value of information

Consider a disturbance at the decision time. With probability p it is a direct attack, otherwise it is benign. Assume no later egg danger. Here p differs from the cumulative death probability q. During attack the advantage of responding is B = hE − wL. In a benign state the cost is C = L − E. With attack detection t and false alarm f, a cue-dependent strategy beats waiting when ptB exceeds (1−p)fC. It beats hatching at every disturbance when (1−p)(1−f)C exceeds p(1−t)B. Policy comparisons use the same immediate attack hazard for any response at that disturbance.

| Predator | Range of p beating both fixed responses at t=.8, f=.1 | At t=.6, f=.2 |
|---|---:|---:|
| Libellulidae | 1.66–37.83% | 4.31–21.29% |
| Aeshnidae | 11.61–82.55% | 25.95–67.77% |
| Belostomatidae | 19.45–89.68% | 39.17–79.44% |

Boundaries are ties. Both accuracy settings are illustrative. No empirical sensitivity, specificity or attack prevalence is inferred. Even for the same embryo cue response, predator identity changes the cost of a false alarm. A direct field test would need age-specific attack exposure, response and subsequent aquatic survival for the same cohorts.

Run `python analysis.py bu.pdf > replay.json` with the linked BU PDF and PyMuPDF. The code verifies its SHA-256 and figure geometry. Run `python analysis.py` for a standard-library replay using the recorded coordinates. Both routes should match results.json.
