# Macro29 — 10-site cost-aware policy synthesis

2026-12-07. Design 81ec2ae341d88faacd1b9134845a82aaf7579bd5; support 7cfbb1c6e132caa7e50ec6adcb5b9aadde9c4812. Exact Macro28 policy and score functions loaded from verified bundle, only support adapter changed. Same six Macro25–27 sites, all 30 years and 480 windows. Replay 720 prior forecasts and 480 prior symmetric policies to max 2.85e-14 days. New 1,440 scenarios, 4,320 leakage checks, 1,440 symmetric parity checks, 7,200 oracle bounds; identical score rerun. No source requests. Combine the untouched four-site Macro28 summaries with six new sites at equal destination weights (10 sites, 55 years, 2,640 scenarios).

## Waiting gain

For 14 days of waiting, ratio .25: +6.5494 (8/10 positive); ratio 1: +9.2324 (6/10); ratio 4: -7.1017 (4/10). At ratio 4, Macro28 four European sites mean -45.7743 versus six Macro25–27 sites +18.6801. Ten-site leave-one-out range -18.6859 to +6.1493; pooled sign not robust. Waiting raises oracle loss by 63.6149 and reduces excess loss by 56.5132. Cost asymmetry alone does not establish the ranking of these fitted policies; differences in prediction and action errors remain.

## Cost adaptation versus climate cues

At ratio 4 and 14-day-earlier decision, cost-aware origin loss 78.3629 versus symmetric origin 119.5845 (gain 41.2217, 6/10 positive, leave-one-out always positive). But cost-aware intercept-only climatology loss 50.4766 (gain of origin relative to climatology -27.8862, 8/10 negative, all leave-one-out negative). Trend-only 77.5757 and fixed historical median 75.7610. Thus changing the loss at fitting can help without extra remote temperature providing robust value. No inference about causal source of region differences.

## Boundary

All sites previously scored under standard models, six previously analyzed with symmetric policies. Not pristine independent validation or observed migration. Loss ratios assumed; no fitted fitness. Same fixed ten-day travel and free waiting, no later revisions. Remaining eight archived sites not scored in Macro29. No optimization, prior scores preserved, no main merge. A packaging variable-shadowing error was corrected before ZIP integrity check; scoring tables unchanged.

Local bundle payoff_macro29_ten_site_results_20261207.zip SHA256 8609f4f1f86c8f85c09f0b19b9635416c1ea8f1aae154f286277fdbceec96178 contains extension and synthesis scripts, all new outputs, full pooled site tables, rerun logs. Existing verified input bundles referenced by hash.
