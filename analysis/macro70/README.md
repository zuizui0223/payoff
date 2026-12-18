# Macro70 | Can public biological experiments identify the seasonal information contrast?

Targeted exploratory screen, 18 December 2026. None of the inspected experiments identifies J. No changes to the frozen manuscript. Published summary and figure data only. No animal-level tracking identifiers.

## Required comparison

For each of two experimentally varied common earliest dates, compare squared paired timing gaps under unilateral versus identical shared refinement of the same forecast. Subtract the tight contrast from the relaxed contrast. These four cells suffice for J. An additional no-refinement arm at each bound identifies individual gains under the model. Require a stable target, verified cue accuracy, lag correction, and timing outcomes under comparable measurement. Macro69 also requires independent pair replicates matched on cue realization to separate repeatable responses from noise.

## Paired endpoint with a manipulated communication pathway

[Tanaka 2021, Fig. 4 and p. 111](https://doi.org/10.3897/jor.30.63405). Under constant 30°C and continuous illumination, compare separated eggs with separated eggs linked by a wire. In D and E both conditions include a screen. Contact provides a reference. The thermal cycle experiment elsewhere in the paper cannot supply a crossed bound treatment.

The endpoint is the sum of the first two plotted bars (0.5 and 1.0 h on the adjusted axis). Half-hourly photography and the paper's addition of 0.5 h preclude interpreting this as exact continuous elapsed time. Species receive equal weight. Estimated counts reconstructed from printed percentages and denominators follow.

| Species | Contact | Separated | Wire | Wire gain, percentage points |
|---|---:|---:|---:|---:|
| Atractomorpha lata | 14/22 | 1/20 | 10/23 | 38.48 |
| Acrida cinerea | 19/23 | 2/22 | 15/22 | 59.09 |
| Oedaleus infernalis | 31/38 | 8/37 | 32/39 | 60.43 |
| Oxya yezoensis | 14/16 | 0/16 | 7/16 | 43.75 |
| Gastrimargus marmoratus | 10/16 | 0/12 | 5/13 | 38.46 |

Among 335 plotted pairs the species-equal means were 75.56%, 7.14% and 55.18%, respectively. The estimated gain was 48.04 points. Dropping one species at a time gave 44.95 to 50.44 points. Restricting to the first bin gave 32.32 points. Moving one pair per included bar against the contrast in each arm, clamped at zero for combined wire counts, still gives 27.15 points. These are sensitivity checks, not confidence intervals. Clutch structure and individual times are unavailable. The open upper bin prevents point identification of mean squared intervals. The intervention allows endogenous signals after a partner begins hatching. This is a plausible alternative mechanism to independent forecast updating.

Panel F prints 45/44/45 as denominators. Neither 61.4% of 45 nor 11.1% of 44 rounds from an integer count to the reported precision. We did not silently exchange denominators. Using the text's short-interval percentages for Chorthippus biguttulus (37.8% wire, 11.1% separated) gives a six-species sensitivity of +44.49 points, assuming comparable bins. The paper reports no significant wire reduction for F on its interval comparison. Endpoint choice matters.

## Other interventions

* [Myint et al., Results §3, Table 4](https://www.sciencedirect.com/science/article/pii/S0022191026001708). Earlier greenhouse transfer shifts developmental exposure too. Early minus late sex-gap changes were +4.89 and −2.97 days for Osmia bicornis in Greifswald and Freising and −0.20 and +1.20 for O. cornuta. The published treatment by sex by site p values are .017 and .577. Plant–bee overlap changed by −2.06 percentage points. The organism by treatment p=.961 concerns dates, not overlap. These are population summaries without partner links or unilateral cue arms. No inference of equivalence.
* [Lin et al. 2021, Fig. 1](https://doi.org/10.1073/pnas.2101985118). Blocking moonlight starting −3, −1 or +1 days from full moon yielded spawning on +1, +3 or +5 days. A constant four-day lag fits all three reported dates. A shifted trigger can explain this pattern without demonstrating an accuracy gain. The uncovered reference spawned on +6. No separate feasibility manipulation.
* [De Manincor et al.](https://doi.org/10.1111/ele.14158) manipulated community warming, affecting resource traits as well as timing. [Lestes sponsa archive](https://doi.org/10.5061/dryad.d51c5b0j1) crosses photoperiod with temperature but records larval development by family with no paired information allocation. Dryad file download and Zenodo records 20926703 and 7264149 returned HTTP 403 here. Screening those records used the published methods or metadata only.

Search covered experimental phenology, flowering and emergence, spawning, embryo communication and paired coordination. This was not an exhaustive systematic review. The missing contrast cannot be constructed by pooling different organisms or assigning a shared forecast label to post-action feedback.

## Reproduction

Run `python check.py > replay.json` and `cmp results.json replay.json` with Python 3.12. For the original publisher PDF use `python verify_figure.py paper.pdf` with PyMuPDF and NumPy. The script checks the SHA-256 and 30 heights from the original embedded image against the hand-read counts. Other readings are traceable to the cited text. The PDF is not bundled.
