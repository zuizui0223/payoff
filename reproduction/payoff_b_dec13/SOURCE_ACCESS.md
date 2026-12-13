# Source access and replay boundaries

| Input | Source and original version | Scope / access |
|---|---|---|
| Dutch tit aggregate | Jantzen & Visser 2023, https://doi.org/10.1098/rspb.2023.1474; data https://doi.org/10.5061/dryad.1zcrjdfz0 / Zenodo 8377972 | Macro43 aggregate artifact 16420616050; 19 years/40 site-years. M45 replays aggregate bounds only. Original workbook rights/source and raw reconstruction separate. |
| Wigeon archive + calibration + connectivity | van Toor et al. 2021 https://doi.org/10.1186/s40462-021-00296-0; data https://doi.org/10.5441/001/1.dv5mm289; prior NASA POWER/ERA5 reconstructions | Artifact IDs 10678143392,10785655358,10902930534. Original reconstruction ZIP contains a raw movement subset, HMM states and staging tables; not mirrored here. Rights and provider redistribution policy require review. M55/56 consume exact staging/calibration tables, not raw HMM or weather requests. |
| Stork reference and daily reductions | Bontekoe et al. 2023 https://doi.org/10.1098/rspb.2023.1268; control https://doi.org/10.5441/001/1.271, delayed https://doi.org/10.5441/001/1.276 | Prior Macro58 official DSpace manifest and CC0 metadata verified. Reference ZIP also contains natural cohort and README. Four GPS archives were verified and reduced by M59; raw 1.287 GB not mirrored or downloaded in M64. Do not redistribute reference animal identifiers or movement records without author/source review. See M58/M59 receipts, original acquisition code and original source DOIs. |
| M57/M58 | Published counts and durations in Bontekoe et al. | Embedded in scorer, no raw individual rows or joining assumptions. |
| Plover | Hedenström & Hedh 2024 https://doi.org/10.5061/dryad.44j0zpck5 | HOLD: official download HTTP401; no scored rows; no bypass or substitute. |
| Other prior empirical results | Dec10/Nov29 ledger and M43/M44 reports | Earlier archived replay and locally delivered scripts not all included as executable inputs; M44 external pair and complete snow gates remain HOLD. |

Every exact replay input and output hash is in the manifest. Source access is distinct from a licence to redistribute. Prior verified CC0 metadata is not a blanket clearance for derived archive contents or third-party climate inputs. A durable, rights-reviewed repository/DOI with independent access for anonymous reviewers remains to be arranged. The workflow archives are temporary and private to authorized repository users.

## Macro65–66 addendum

Stork original-source replay PASS (four original checksums, identical daily tables and downstream scores). Wigeon original Movebank bitstream 454316036 bytes, newly measured SHA256 78db1d8a689e94e36679d3d98220704100ebeac47ccd601bddb43441d8465851; original normalization and HMM outputs match historical archived hashes. The original raw download hash was unavailable. Weather source boundary: the two audited pinned wigeon archives contain POWER cell-year TGS, POWER/ERA5 event TGS and request provenance, but no original temperature series; 2,880 linkage identities pass. Raw provider series reconstruction is still HOLD, not a failure of the biological model. Neither new replay grants rights to redistribute raw files or a durable anonymous-review location.

## Macro67 update

Historical NASA POWER and Open-Meteo ERA5 queries were replayed on 2026-12-13. Newly retained temperature arrays: POWER 254,272 daily values (232 queries × 1,096 days), ERA5 1,302,744 hourly values (256 event queries across 14 batches). Original onset dates match 696/696 and 256/256, respectively. No claim of historical series byte identity. Both archives are temporary private CI artifacts (IDs/digests in README and Macro67 report), not anonymous reviewer access; no publication of raw movement locations or unverified source redistribution. Onset derivation verified for these query sets; remaining preprocessing/rights limitations remain. A later status replaces prior HOLD only in this specific lane.
