# PAYOFF-B Dec13 reproduction kit — internal author handoff

Scope: the reviewed manuscript at parent commit 276cd4a4b4c27742fd19fef0c1bf7c424ee89d20, Macro63. This is a frozen-score replay kit, not independent biological replication, an anonymous submission, or a public data release.

## Quick start from repository root

Python 3.13.5; create a new virtual environment and install requirements.txt from this directory. Leave assertions enabled. Use new output directories for each invocation.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r reproduction/payoff_b_dec13/requirements.txt
    python scripts/payoff_macro64_replay.py --lane recourse --out replay/recourse
    python scripts/payoff_macro64_replay.py --lane movement --out replay/movement
    python scripts/payoff_macro64_replay.py --lane published --out replay/published
    python scripts/payoff_macro64_replay.py --lane figures --out replay/figures

These four lanes need no original data files. They regenerate Macro46–53, Macro57–58, theory smoke tests and four development figures. Exact frozen JSON hashes are mandatory, uncompressed CSV hashes are mandatory (gzip storage may vary), and render file hashes are recorded rather than forced across platforms. NumPy/Matplotlib/SymPy are pinned; transitive package/OS rendering differences remain possible. Do not disable assertions or edit expected hashes to make a mismatch pass.

## Empirical scoring from frozen upstream inputs

Supply the nine exact original artifact ZIPs named and hashed in data/payoff_macro64_replay_manifest.json in a private INPUTS directory. They are not redistributed in the repository or shareable code kit. The authorized repo owner can retrieve unexpired artifacts from the repository using the separate fetch_artifacts helper with a read-only Actions token; reviewers will need approved durable access, not the owner's credentials. Local download copies may be retained privately. Verify the SHA256 and CRC before use.

    python scripts/payoff_macro64_replay.py --lane empirical --inputs INPUTS --out replay/empirical
    mkdir replay/prepare-input
    cp replay/movement/payoff_macro51_region_results.json replay/movement/payoff_macro53_results.json replay/empirical/payoff_macro56_results.json replay/empirical/payoff_macro60_results.json replay/prepare-input/
    python scripts/payoff_macro64_replay.py --lane prepare --inputs INPUTS --results replay/prepare-input --out replay/prepare

The empirical lane regenerates M45 from published-study aggregate tables, M55–56 from archived HMM staging/reconstructed onset tables, and M59–60 from previously verified GPS daily reductions and reference rosters. This lane starts from archived inputs. Separate completed Macro65 and Macro66 workflows now verify the stork raw GPS reduction and the historical wigeon normalization/HMM; see the addendum below. Weather series acquisition and original tit workbook processing remain separate. M62 prepares the aggregate figures from regenerated outputs and exact archives. Each lane has its own receipt and log, with PASS or HOLD. All relevant frozen code blob hashes are checked before running.

## Source rights and outstanding boundaries

See SOURCE_ACCESS.md. Earlier M24–42 have a separate Dec10 replay script and archives; M43 raw workbook replay, M44 secondary snow scorer (locally delivered previously), earlier November analyses and raw environmental temperature normalization are NOT executed by this kit. The original Macro64 kit remains a frozen reduced-input replay; Macro65/66 add separate preprocessing replays. M54 source HTTP401 remains HOLD. The source archive IDs expire; preserve approved exact copies or arrange durable repository deposit with rights checks before sending to reviewers. Do not publish private animal identifiers, locations, source ZIPs, proprietary provider files, or credentials. Code/figure archive also requires author and graphics-policy approval. No claim of direct natural cue-by-feasibility test, fitness effect, literature priority, external review or submission readiness.

## Completed preprocessing replay addendum (Macro65–66)

- [Macro65 report](../../docs/PAYOFF_B_MACRO65_RAW_GPS_REPLAY_RESULTS_20261213.md): four official white-stork GPS archives, all four daily reductions and both historical final score JSONs match exact hashes, run 49069105172. Final scoring preserves the pinned ZIP contract by checking inner CSV byte equality. No original movement data in the repository.
- [Macro66 report](../../docs/PAYOFF_B_MACRO66_WIGEON_REPLAY_RESULTS_20261213.md): official wigeon bitstream re-acquired; three normalization and five historical HMM files match exactly, run 49070993631. The historical original provider byte hash was not recorded; freshly generated normalization proves the analysis input identity. Published and reconstructed cohorts differ. Reproduction commands and historical commit/environment pinned in the Macro66 script/workflow.
- Environmental archive audit: 696 POWER cell-years, 256 event keys and 224 transitions, 2,880 numeric linkage checks, maximum absolute discrepancy 2.85e-14 days (rounded upward). Both retained archives contain derived onset dates and receipt logs, not the original daily/hourly temperature series. No new requests or onset recalculation. Run `python scripts/payoff_macro66_environment_archive_audit.py INPUTS/payoff_wigeon_original_reconstruction.zip INPUTS/payoff_wigeon_calibration_archive.zip environment_audit.json`.

The two raw/preprocessing replays do not establish an independent biological validation. Full weather normalization, older empirical processing, durable reviewer access, data rights, author and figure clearance remain open. The Macro64 source-only ZIP from run 49068608595 predates these addenda; use the current branch for the new scripts. No submission authorization.

## Macro67: completed temperature-onset reproduction (13 December 2026)

[Macro67 results](../../docs/PAYOFF_B_MACRO67_TEMPERATURE_REPLAY_RESULTS_20261213.md) supersede the earlier temperature-derivation HOLD for **these specific two onset tables**. Workflow 49072987714 re-acquired both original query sets. All 696 POWER cell-year dates and 256 ERA5 event dates match the archived onset values. Independently replayed newly cached temperature-only values offline and matched every onset and arrival-phase mapping. The September raw series and original HTTP payloads are still unavailable; no claim of historical temperature byte identity. POWER MERRA2 daily LST and ERA5 hourly GMT use their original distinct time standards. Do not pool as independent field data.

Use the authorized cache artifacts (do not redistribute without rights review): POWER 16658514811, SHA256 15a23bd5e12959724702dda727844a1a2e10c776d2b3861af567e589d2c1d2c7; ERA5 16659337706, SHA256 0a256165a19c862a99921fbda1a61710eb164078947ff54e498d8bcaaaf5ca32. Save as payoff_macro67_power_cache.zip and payoff_macro67_era5_cache.zip. No further API request needed.

    python scripts/payoff_macro67_cache_replay.py INPUTS/payoff_wigeon_original_reconstruction.zip INPUTS/payoff_macro67_power_cache.zip power_replay.json
    python scripts/payoff_macro67_era5_cache_replay.py INPUTS/payoff_wigeon_original_reconstruction.zip INPUTS/payoff_wigeon_calibration_archive.zip INPUTS/payoff_macro67_era5_cache.zip era5_replay.json

Expected receipt hashes: POWER d3c353db90edbb2052c4cae5d24e3d32048a69d4aa1ed0c2881c92b975a687d9; ERA5 8fe5f47bb43f4cbb7dbd73a5613677b1a3fe0f8b4e4607d686e1c16f610d0617. Both M55 and M56 then regenerated to exact original JSON hashes from the unchanged scoring archives, after the onset equality check. Corrected calibration/connectivity intermediates remain pinned rather than rebuilt. The Macro64 manifest and reviewed manuscript remain unchanged as historical versions. This addendum records the new scope, not an independent biological test. Earlier empirical lanes, durable reviewer access, rights, author and editor clearance remain unresolved; submission HOLD.
