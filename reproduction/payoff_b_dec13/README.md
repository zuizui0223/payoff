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

The empirical lane regenerates M45 from published-study aggregate tables, M55–56 from archived HMM staging/reconstructed onset tables, and M59–60 from previously verified GPS daily reductions and reference rosters. It does not redo original workbook/HMM/weather acquisition or raw GPS parsing. M62 prepares the aggregate figures from regenerated outputs and exact archives. Each lane has its own receipt and log, with PASS or HOLD. All relevant frozen code blob hashes are checked before running.

## Source rights and outstanding boundaries

See SOURCE_ACCESS.md. Earlier M24–42 have a separate Dec10 replay script and archives; M43 raw workbook replay, M44 secondary snow scorer (locally delivered previously), earlier November analyses, raw HMM/environment normalization, and original white-stork GPS raw-to-daily replay are NOT executed by this kit. M54 source HTTP401 remains HOLD. The source archive IDs expire; preserve approved exact copies or arrange durable repository deposit with rights checks before sending to reviewers. Do not publish private animal identifiers, locations, source ZIPs, proprietary provider files, or credentials. Code/figure archive also requires author and graphics-policy approval. No claim of direct natural cue-by-feasibility test, fitness effect, literature priority, external review or submission readiness.
