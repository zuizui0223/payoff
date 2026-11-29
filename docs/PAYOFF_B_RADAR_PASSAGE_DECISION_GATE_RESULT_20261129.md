# Radar decision-time gate — completed result, 2026-11-29

Post-open exploratory same-source audit; contract 72edbad98fb28f7d3da8cc213a62c123c2e14305, analysis 477ca5d42910f56ca03fa5822621a21f00882068, run https://github.com/zuizui0223/payoff/actions/runs/46271835233, job 141374247118. Artifact 15314412342, GitHub metadata digest sha256:e2b329d890fa25c9b88a54504886de10ae3dcc55a09958d9c1a6e23a1902cc50 (archive bytes not independently hashed here). Source SHA check, private extraction, synthetic leakage test, original 833/828/827 and q10/q50 counts 455/739, all four frozen fits and artifact upload passed. No original station-year rows committed. Full aggregate CSVs in artifact; table transcribed from printed CI output.

11 expanding heldout years 2008–2018, 582 site-years, one unknown greenup (-27) retained with baseline fallback. Equal-year MSE reduction in days² (positive better), 10000 paired year bootstrap draws, pointwise percentile intervals:

| Deadline | Assumed delay | Available / 582 | Baseline MSE | Gated MSE | Gain | 95% interval |
|---|---:|---:|---:|---:|---:|---|
| Past-only predicted q10 | 7 | 244 | 8.4042447 | 8.4521053 | -0.047860576 | [-0.10984436,-0.000049982693] |
| Past-only predicted q10 | 0 | 311 | 8.4042447 | 8.4596673 | -0.055422604 | [-0.12517939,-0.00014423248] |
| Actual retrospective q10 | 7 | 260 | 7.5799946 | 7.6065451 | -0.026550575 | [-0.06009969,0.0028838955] |
| Actual retrospective q10 | 0 | 319 | 7.5799946 | 7.6118974 | -0.031902852 | [-0.07199328,0.0048865515] |

All 582 deadlines in each scenario precede actual q50; all available observations pass that audit. Posttarget contributions exactly zero. Thus absence of added predictive value cannot be attributed to decisions after q50 in these specific designs. The calendar gate shows tiny negative increments (pointwise upper bounds narrowly below zero); stage gate negative point estimates with intervals spanning zero. Do not infer biological harm or a general inability of birds to use vegetation information. The actual q10 is a retrospective whole-season quantile, not an observable real-time landmark; assumed 7/0 days not calibrated MODIS latency. Neither test measures cue uptake or recourse. Small number of potentially dependent years, no simultaneous inference, and the same radar source as earlier negative result; no independent data replication.

Editorial: retain the robust distinction between potential source predictability, temporal availability and incremental predictive value. Forest deadline grid shows a conditional positive region; radar greenup prediction does not gain even with a pre-q50 gate. Different systems, targets and metrics; do not pool or describe them as a direct test of wave31 or the information × recourse interaction. Main and frozen papers untouched.
