# Macro19 — distribution of forecast gains and prospective moderator design

2026-12-06. Derived from the frozen Macro18 12-target primary table at c5165fc6c0cfe5a74190b68a070ec7bf5e5bac06, blob f6caee591893bb6f55bbdec718630dd7ba078e02. No new forecast, source retrieval, model fitting or main merge.

## Executed descriptive diagnostics

Gain = local MSE minus augmented MSE (days squared). All target means use equal target weights. Relative gain is calculated within each target before averaging, not from the ratio of pooled MSEs. Leave-one-target-out is a sensitivity analysis only: no exclusion from the primary result.

```json
{
  "source_blob": "f6caee591893bb6f55bbdec718630dd7ba078e02",
  "n": 12,
  "ols": {
    "mean": 4.491531694998877,
    "median": -1.259343066338424,
    "positive": 3,
    "zero": 0,
    "negative": 9
  },
  "half": {
    "mean": 3.2516080063332335,
    "median": -0.25658379167589584,
    "positive": 4,
    "zero": 0,
    "negative": 8
  },
  "historical": {
    "mean": -0.09469763119489642,
    "median": 0,
    "positive": 0,
    "zero": 8,
    "negative": 4
  },
  "relative_mean_pct": -14.593295678073828,
  "relative_median_pct": -5.279693526529529,
  "leave_one_out": [
    {
      "excluded": "x+002_y+050",
      "mean": 5.128540724157475
    },
    {
      "excluded": "x+013_y+066",
      "mean": 6.142490777682278
    },
    {
      "excluded": "x+019_y+049",
      "mean": 5.043590017032868
    },
    {
      "excluded": "x+023_y+067",
      "mean": 4.9406986936676445
    },
    {
      "excluded": "x-067_y+054",
      "mean": 4.850959451202534
    },
    {
      "excluded": "x-073_y+049",
      "mean": 4.985157482833944
    },
    {
      "excluded": "x-079_y+039",
      "mean": 5.043519500134228
    },
    {
      "excluded": "x-082_y+039",
      "mean": 5.77138948421755
    },
    {
      "excluded": "x-083_y+043",
      "mean": 5.074250342335637
    },
    {
      "excluded": "x-097_y+041",
      "mean": -2.9447698216318994
    },
    {
      "excluded": "x-106_y+056",
      "mean": 4.9808398623097885
    },
    {
      "excluded": "x-140_y+067",
      "mean": 4.8817138260444795
    }
  ],
  "local_calendar_positive": 5
}
```

The arithmetic mean alone masks typical negative out-of-sample improvement. The historical shrinkage selector failed to produce positive mean gain at any of the 12 targets. Local temperature itself beats calendar at only five targets; this is not proof that remote information is intrinsically harmful or that animals use the fitted rule. The large positive target and the late-deadline cases remain in the frozen primary analysis.

## Coverage audit

See data/payoff_macro19_annual_first38_audit_20261206.json. All 30 newly downloaded annual ZIPs, two pinned LC archives, source response hashes, point-to-area witnesses, and fixed-area annual labels were audited locally without network re-acquisition. 224 reconstructed annual rows match exactly, 16 explicit HTTP 502 HOLD rows match and remain unfilled. Final offline replay script checked all 240 rows. 38 of 50 baseline-eligible targets audited; 15 support at least one potential evaluation year and 12 are already scored. The next three are x+038_y+065, x+047_y+066, and x+098_y+039 (17 possible target-years before climate support). Remaining 12 candidates are still unacquired. This is a coverage milestone, not a population inference.

## Next prospective secondary test (design only, not executed)

Do not alter Macro02/Macro10 primary model, nominal 25 km/day, 250 km, matched folds, original geometry, or score all supported candidates only after source and support audits. No reuse of the 12 opened target outcomes as independent validation. Test on subsequently scored targets, including all supported directions; no choosing favorable direction, cutoff, target or shrinkage after seeing score.

1. For each outer target-year and direction, obtain historical inner rolling-origin local and augmented prediction residuals using the existing Macro10 historical-selection folds. Use only labels through outer t-2, and the original inner minimum training/evaluation support. Compute past incremental gain A = mean(e_local^2 - e_augmented^2) over matched inner folds. Retain negative values; if insufficient support mark missing, not zero. Average over the four directions on common support.
2. Estimate chronology risk R = fraction of eligible historical onset labels at or before the outer forecast cutoff, using only the outer training labels; retain the original cutoff, no actual current-year label in this predictor. Also retain historical onset-minus-cutoff quantiles. R is a prior risk proxy, not measured individual constraints or actual recourse.
3. Evaluate the continuous association of A with future signed gain and R with actual pretarget status, by equal-target descriptive summaries and all points. A positive association and useful pretarget classification would be consistent with conditional information value and chronology feasibility respectively. Report gain and feasibility jointly, not as a post-outcome-selected primary effect. These are exploratory secondary tests frozen before the new forecasts, no claims of significance or mechanism from three new targets or from repeated site-years. No prespecified threshold, classification tuning or post-hoc selection. Larger dependence-aware inference requires adequate target support.

The distinction is between availability of climate observations, additional forecast information, and the decision-time feasibility of using that information. This remains an environmental prediction experiment, not direct evidence of organism cognition, fitness, climate-driven deterioration or migration strategy.
