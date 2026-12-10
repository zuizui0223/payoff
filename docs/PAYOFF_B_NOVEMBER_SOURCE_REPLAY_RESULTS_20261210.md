# November source-to-score replay — 2026-12-10

Status: PASS for the four specified frozen lanes; submission HOLD.
Run: https://github.com/zuizui0223/payoff/actions/runs/48526292051
Protocol: PAYOFF_B_NOVEMBER_SOURCE_REPLAY_PROTOCOL_20261210.md
Receipt: ../data/payoff_b_november_replay_receipt_20261210.json

All four CI jobs recovered their pinned input source bytes and executed the original scoring code. Eight original/replay aggregate-output ZIP archives passed SHA-256/CRC verification. The local comparator used the predeclared absolute numerical tolerance 1e-8 and exact checks for counts, signs and categorical outcomes. Seven output files passed: four byte-identical, three differing only below tolerance.

| Lane | Comparison | Result |
| --- | --- | --- |
| Forest #428 | 98 period rows + 49 paired-change rows | Maximum absolute difference 2.000888343900442e-10; no categorical or sign differences |
| Radar #429 | 44 annual rows and 4 scenario rows | Both CSVs byte-identical |
| Deer #413 | 100 rows, 38 deer, 8 years, 10,000 bootstrap draws, year omission checks | Entire primary JSON matches original Git blob 8934f5fbada2e909864bbd390a7f37da51b7d086 |
| Deer #414 | Calendar-conditioned collinearity support gate | Two numerical differences, maximum 3.552713678800501e-15; support-only HOLD unchanged |
| Tit #430 | 3 areas, 80 matched site-years, 10,346 brood records | Entire aggregate JSON byte-identical |

Interpretation unchanged. The deer within-animal association is reproduced, not causally identified: the calendar-conditioned fit remains inadmissible (VIF 16.54 > 10). The tit coexistence criterion remains unsupported in 0/3 sites, with gap-change intervals crossing zero. The forward radar gate remains negative in the four scenarios. The forest deadline-grid conclusions remain unchanged.

Together with the earlier 17 December scoring-program replays (86/86 byte-identical output files), this establishes computational reproducibility for the specified components, not a count of independent biological samples or a full raw-to-results rebuild. The earlier radar leave-entire-year-out model and December raw satellite/weather normalization remain outside the completed replay. No new effect estimation specification, hypothesis selection, or manuscript claim changes.

An internal aggregate comparison kit was generated locally: payoff_b_november_replay_audit_20261210.zip (SHA-256 e55d78c8e8c2574d9ebe1434f2a57306cdd1b19e36290ac85b5c3e3df137f438). It contains the eight aggregate archives, comparison script, receipt and README, not raw input data. Source rights, durable access, source policy, author review, priority review, figures and anonymous submission files remain pending. Do not treat this audit as public-release permission, direct mechanism validation, or submission approval. Main unchanged.
