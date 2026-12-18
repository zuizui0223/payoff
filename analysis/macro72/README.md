# Macro72 | Locust hatching intervals across baseline timing differences

Source [Tanaka 2017, Fig. 14A, p. 113 and Results p. 111](https://doi.org/10.3897/jor.26.20935). Exploratory digitization of the published figure. Primary manuscript unchanged.

![Control and contact timing](intervals.svg)

The horizontal coordinate x is the difference in mean hatching times between individually held controls from two egg pods. It is not the time separating oviposition dates. The vertical coordinate y is the mean interval between first and second hatchings in mixed contact pairs. The two quantities have different aggregation rules. Neither is a squared loss. A ratio y/x is descriptive and does not estimate an individual recovery fraction.

## Resolving the denominator

The caption reports 38 pod comparisons. In the published raster 16 centers can be read above x=24 h. Only eight lie above 40 h. The paper associates r=0.90 and n=16 with differences above 40 h. Using all 16 resolved centers yields r=0.898, versus 0.759 above 40 h. These results suggest a possible difference in subset definition. They cannot identify the authors' exact analysis set. No corrected p value is asserted.

For the low cluster, overlaps prevent assigning exact counts. The figure supports a conservative box of 0–24 h by 0–8 h. If all 38 comparisons are shown and the 16 centers above 24 h each represent one comparison, 22 fall in the box. Under that assumption the equal-comparison average interval across all 38 lies between 14.06 and 18.70 h using nominal digitized centers. Allowing hidden repeats also at higher marks gives a loose outer range of 14.06–63.47 h, treating the unresolved 22 as free on the displayed support. Neither range is a confidence interval. No duplicate rows were fabricated.

## Timing differences and residual separation

| Observed x range (h) | Marks | Median y (h) | Range y (h) | Median y/x | y/x ≥ 0.5 |
|---|---:|---:|---:|---:|---:|
| 28.2–36.7 | 8 | 8.05 | 1.49–25.76 | 0.235 | 3/8 |
| 46.1–87.0 | 8 | 54.83 | 38.35–85.33 | 0.901 | 8/8 |

Varying each coordinate adversely by 1 h preserves both counts. The 12.59 h separation between the displayed y ranges remains at least 10.59 h under these perturbations. This checks digitization sensitivity only. The y/x cut is exploratory. At 0.75 the counts become 2/8 and 5/8.

No x values are visible between 36.7 and 46.1 h. A two-level step with a training-selected split (minimum three marks per side) gave 14.08 and 15.03 h prediction RMSE under two 5 h groupings offset by 0 and 2.5 h. The continuous model max(0,x−h) with training-selected h gave 12.25 and 12.77 h. A simple additive adjustment gave nearly identical errors to that continuous model. These are internal diagnostics on 16 marks with low x excluded. No pod IDs are available to establish independence. The apparent gap does not identify a biological threshold or prove the complete loss of adjustment.

## Interpretation and reproduction

Large baseline differences coincide with wider intervals despite contact. Small intervals among similar controls could also arise without contact. This panel lacks paired no-contact intervals and randomized assignment of private versus shared forecasts. It does not test the principal PAYOFF interaction. Do not combine the Fig. 13 examples with these marks as independent replicates.

Run `python audit.py Tanaka2017.pdf > replay.json` and `cmp replay.json results.json` with NumPy and PyMuPDF. The script checks the publisher PDF hash, circle outlines, and interior ink outside the low cluster. A label mask excludes the printed panel letter. Raster checks cannot detect exactly superposed points. Without the PDF argument the script replays the digitized centers alone. Run `python plot.py` with Matplotlib to regenerate the chart.
