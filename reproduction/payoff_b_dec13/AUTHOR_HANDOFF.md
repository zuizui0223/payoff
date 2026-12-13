# PAYOFF-B author handoff — 13 December 2026

Internal author-review candidate, not a submission or public repository release.

Read `manuscript/PAYOFF_B_INFORMATION_ACTIONABILITY_DEC13_AUTHOR_HANDOFF.md` and its reviewed supplement. The Macro63 draft is retained unchanged for the original replay manifest. Macro68 updates only reproducibility statements and handoff framing, not the abstract, mathematical predictions, effect estimates, original figures or conclusion.

## Offline storage and replay
The source-only kit contains pinned scripts, historical HMM/TGS modules in historical/, aggregate figure inputs, manuscript drafts, and evidence reports. The separately retained private author-input cache has exactly 11 pinned ZIPs: the nine Macro64 inputs and the two Macro67 temperature caches. They must be extracted so the eleven archives are in INPUTS (the private archive's inputs/ directory). Do not publicly redistribute or send to reviewers before source/rights/anonymous-access review. They contain original/derived tracking information, including identifiers/locations, even though the source-only kit does not. Do not expose account tokens.

With Python 3.13.5 and the packages in requirements.txt installed, from the extracted source root:

    python scripts/payoff_macro68_verify_handoff.py --inputs INPUTS --out replay68

This driver first verifies the exact eleven archive hashes/CRCs, then executes the saved-temperature and archived-source linkage audits, followed by the four Macro64 data-free lanes, empirical lane and figure preparation. Exact original JSON hashes and decompressed CSV hashes remain mandatory. Figure rendering checks output presence and records hashes, not cross-platform byte equality. The driver makes no network calls. Use a fresh output directory, keep assertions enabled, and preserve HOLD receipts. Dependencies may be installed before going offline. The earlier raw source replays M65 and M66 are separate verified procedures, not repeated in this offline command. For raw stork GPS and current wigeon official source reacquisition, use the exact source scripts/workflows and historical/ module pins, respecting provider limits. M67 caches permit no-request onset derivation; no need to repeat provider requests.

## Evidence and decisions
See CLAIM_SCOPE.md for the section-to-source mapping and remaining boundaries. The old Dec10 full set and locally delivered M44 scorer are not fully bundled; historical climate series bytes were not retained. The package preserves the current audit and independent local copies of temporary inputs, not a durable anonymous repository accessible to reviewers. The main unresolved scientific question is whether the primary directional contrast holds when information sharing and timing feasibility are manipulated in a biological pair. Internal AI review is not independent review.

**Author action before submission:** verify derivations and code, decide whether the theory-led contribution without a direct biological test warrants submission, confirm full literature and references, authorize the exact rights-reviewed repository/anonymous access and verify figure/editor policy and final manuscript metadata. No authorship, licence or public upload is presumed. Submission remains HOLD.
