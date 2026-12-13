# Macro64 — clean-environment frozen-score replay completed
2026-12-13. Parent Macro63 #501, reviewed head 276cd4a4b4c27742fd19fef0c1bf7c424ee89d20. No new biological effect or model grid.

## Execution and correction
Initial runs 49068476973 and 49068527017 failed at setup-python before any analysis: ubuntu-latest resolved to Ubuntu 26.04, which lacked Python 3.13.5 x64. Commit b9657933b19a9ea6f4a5c5e9191d1d9665df2bdd pins Ubuntu 24.04; original Python version, inputs, code blobs and expected output hashes unchanged. Run 49068608595 completed successfully: all seven jobs (recourse, movement, published, empirical, figures, prepare, package) pass. Python 3.13.5, NumPy 2.3.5, Matplotlib 3.10.8, SymPy 1.14.0. The preparation job uses stdlib only.

| Lane | Exact JSON matches | Artifact ID | Artifact SHA256 |
|---|---:|---:|---|
| recourse |4|16657002785|e8e0879ebec45a7ecbebe4a80d09366ebe7533265c486fe54ad45ffaebcd078c|
| movement |4|16656768607|5d3d7702f97d2e45734bbfd33306b51af2f8f0cf41739342494bce6609fa58b3|
| published |2|16656926914|8f474b0283b4896822a87934706daafb99ed26402c023776e80f9352e2f8e15f|
| empirical |5|16656539332|4864ecbf813e68c54dd49e07a1d89dac940486dad89a63a5eaa2eb016f68fd0b|
| figures |0, eight render files|16656343947|23c18af4813857d77022f5d89a53e3442b9ca251d1743990a9da4f0567e05c62|
| prepare |1|16656688836|55f8a92aafe05912afae003c6689a64a25ed5782dcb2386d6e7db78f7a4edc90|
| package |source kit|16656913055|dfad7a35cfa3cad9420928c35701fa60f65f3183101e9519ea5901fd035594c2|

All 16 JSONs match frozen output SHA256s in data/payoff_macro64_replay_manifest.json. Both M48/49 decompressed CSVs pass their pins and compressed SHA256 also matches original. All 27 pinned source blobs and nine exact input archive SHA256/CRC checks pass. Figures are regenerated development material; cross-platform file hash equality is not a publication requirement. All seven CI artifacts reopened in the authorized session; receipt and exact hashes retained. Local source kit 65 source/evidence files plus SHA256SUMS.json, SHA256 c34455877edb9b46f7fc242dfeee6adac1f3ea76942af1e940ae27df93cdbe4d. Local code/results ZIP SHA256 75c7ca8210ced914bdc4703ea6fbc56aa1bab2d3a6ef63735bb31fe4f4cacf51. Separate private author-input ZIP SHA256 6a47c8992a5cb8970bc309f8c5aa60e27d1c825e5625cc407d07ab8bd934080b. All three ZIP CRCs verified. The input ZIP is for authorized author use only; no public redistribution. GitHub artifact expiry 2027-01-12 UTC; these temporary artifacts are not a durable anonymous reviewer archive.

## Remaining gaps
This is frozen-score replay in a clean runner, not independent human review or biological replication. Macro45 starts from tit aggregate, Macro55/56 from HMM staging and reconstructed environment tables, Macro59/60 from verified daily GPS reductions. Original raw GPS, HMM/weather normalization, earlier November analyses, Macro43 raw and Macro44 local score not rerun here. Earlier Dec10 replay is separate. M54 remains HOLD. Full priority review, source-policy/rights, durable independent reviewer access, author approval and figure editorial clearance still required. Next distinct step: replay the four pinned white-stork raw GPS ZIPs to daily output hashes, and reconnect the identical reductions to the existing M59/60 score hashes. No new outcome scoring or model selection, main/submission HOLD unchanged.
