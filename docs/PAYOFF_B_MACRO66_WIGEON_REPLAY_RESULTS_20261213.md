# Macro66 — historical wigeon normalization and HMM replay: PASS
2026-12-13. Parent Macro65 #503. Executed head 5f76523569b623e02fc1882810881b66bcaee5e9, run 49070993631: both jobs completed successfully. Reopened exact job logs 150944269060 (normalize) and 150944268824 (hmm); both status PASS_BYTE_IDENTICAL, not tolerance-only.

## Original source and normalization
Official Movebank DOI 10.5441/001/1.dv5mm289, bitstream UUID 3ec61a27-dec2-4ceb-8b9c-520baf46526c. HTTP200 metadata and content; 454,316,036 bytes, verified advertised MD5 5e5dfd1ccd6e0de372c1094d23b22738; newly observed SHA256 78db1d8a689e94e36679d3d98220704100ebeac47ccd601bddb43441d8465851. Historical raw byte digest unavailable, so do not claim original 2026-09 download bytes equal. The unchanged historical normalization yields byte-identical raw_subset.csv (1,600,690 rows, 38 birds), individual_source_summary.csv and source_receipt.json against the pinned archive. ORIGINAL_MOVEBANK_PRIMARY; no fallback.

## HMM
Independent job used the pinned archived normalized input proven equal to the freshly normalized CSV. Historical code commit 906aa634ff260ee2f8dfe8a42bcdd60cc7f0f907; Python 3.12.14, pandas 3.0.6, NumPy 2.5.3, SciPy 1.18.1, pyproj 3.8.0, PROJ 9.8.1. All five outputs match exact archived SHA256:
- hmm_states.csv 4b781e3971f38c7d67691a98e2f3e63103cc83bea03d1fb9c83e80759ee66fe0
- staging_sites.csv 78e359e9fe9336a9aaeceebcfaf5c3065b6209f3b1da93dcda0ef94c593ead15
- track_summary.csv 3c842555ff0defdf1a9ceac61382d5833ccf0daeaae11db22c3f4fab6b26f7a8
- track_filter_audit.csv fa36e6c078e4ae39a9216e2b434876893e3073f72adf4e99d4e3315cd87b3e37
- hmm_reconstruction_receipt.json b0b9927618f548e35e4da4967ac371c2a8223c286d51028276685235c6b8fffb

Reconstructed 33 tracks / 29 birds / 256 staging events; track filter 33 PASS, 13 NO_MIGRATORY_SPEED, four NO_MAY_JUL, two START_AFTER_END. Median endpoint distance 1911.009 km, median migration speed 56.371 km/day. Published reference was 35 tracks/31 individuals, median distance 1899 km and speed 48.2 km/day. Reproduction of our exact historical analysis is not exact replication of original paper's cohort. Macro55 counts 32 admitted chains/28 birds, Macro56 uses its fixed later-year subset. No result selection, tolerance relaxation or source substitution.

## Delivery
Normalize artifact 16657633871 (SHA256 ee21bf8353d5722a882c404cca0566d05835e31808c031829e0a2aa5841e990f); HMM artifact 16658530994 (SHA256 149648a95353fd7ac88067618ef3710adc3ab8fe87ca8e66ade08832ba0875ad). Both are temporary CI receipt/log archives, expiry January 12 2027 UTC. No original locations committed. Macro64 already regenerated M55/56 from the archived tables. Remaining gap: reprocessing original temperature time series, provider version/coverage, environmental onset and connectivity inputs. No new provider weather request, new biological estimate, causal or fitness validation. Author review, rights/durable access and submission HOLD unchanged; main unchanged.
