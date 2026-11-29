# MODIS deadline-delay sensitivity — executed result, 2026-11-29

Status: CI SUCCESS, post-open exploratory same-source chronology sensitivity, NOT real-time MODIS or animal information/recourse/fitness evidence. Freeze eb5aa41a123329219c260d63a1f20e6ba17cfd2f; analysis b165c8e0bf80b015cc73237bdbfcac6b010a931f; run https://github.com/zuizui0223/payoff/actions/runs/46270330300 job 141369600398. Artifact 15314140841, digest (GitHub metadata) sha256:87e194f53033283b0051225dceec023e5359130f311af6eb03260c86e4579686. Archive bytes not independently hashed here; full precision CSVs in artifact. Committed compact aggregate transcription of printed CI log (rounded, not raw archive). All steps passed: synthetic nonleakage, original source and 7+7 reproduction, 49 cells x 2 periods, 49 paired changes.

Primary descriptive quantity: pretarget gain contribution = sum((M0 squared error - gated squared error) × I(decision < realized target))/full-period M0 SSE. This is an outcome-conditioned decomposition, not an executable advance forecast or an estimate of animal payoff. Same target truth used only after scoring. Late-minus-early contrast in percentage points:
| Lead | Delay | Early (%) | Late (%) | Change (pp) | Pointwise 95% CI (pp) |
|---:|---:|---:|---:|---:|---:|
|0|0|1.611|-1.850|-3.461|[-6.741,-0.915]|
|3|0|-0.121|-4.702|-4.581|[-9.283,-1.274]|
|7|0|0.392|10.050|9.658|[5.164,14.616]|
|10|0|0.201|24.796|24.596|[17.936,32.181]|
|14|0|0.161|17.295|17.134|[9.942,24.671]|
|10|1|0.199|18.577|18.378|[12.399,25.261]|
|10|3|0.239|10.755|10.517|[5.869,15.744]|
|7|7|0.0502|0.0896|0.0394|[-1.720,1.485]|
|10|7|0.0502|2.008|1.958|[0.422,3.917]|
|21|0|0|0|0|[0,0]|

Across 49 cells, 10 pointwise intervals strictly above zero, 7 strictly below, 8 overlap zero without both endpoints zero, 24 degenerate zero (no eligible cue when L+D>=21). Pointwise, correlated scenarios; not 49 independent tests or simultaneous inference. 10-day lead, zero delay is the grid maximum for late pretarget contribution, selected descriptively after inspecting the whole grid, not an estimated biological optimum. At L=10,D=0, 96/312 late rows and 11/312 early rows are both source-eligible and pretarget. At L=7,D=7, 12/312 and 4/312 respectively. All-row positive skill may be driven by post/on-target decisions; for 7+7, late-minus-early total +21.920 pp, pretarget only +0.0394 pp, post/on-target +21.881 pp. For short assumed delay (0/1/3 d), a contiguous region L=7,10,14 has positive pointwise late-minus-early pretarget contribution; later decisions can be too late and earlier decisions can lack an observed source event. Increasing delay shrinks this region. Mechanistically this is a trade-off between chronology and completed-event availability under a fixed calendar forecast, not evidence for the theoretical q×recourse mechanism or direct biological actionability optimum. Forecasts and sample unchanged; equality by L+D checked for total and eligibility; pretarget classification depends separately on L. No real latency calibration. Same-source and source-block dependence limitations remain; no claim of population prevalence. No wave31 direct test, no radar outcomes accessed in this run.

Editorial consequence: replace single-scenario near-zero pretarget contribution with the full surface; do not generalize that near-zero to all deadlines. Keep all cells and historical negative radar result. Main and frozen papers unchanged.
