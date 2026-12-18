# Macro73 | Earlier hatching and closer hatching are distinct responses

Exploratory reanalysis of [Tanaka (2017), Fig. 10A,C, pp. 109–110](https://doi.org/10.3897/jor.26.20935). This experiment uses 38 pods with paired treatments within a pod. It differs from the 38 pod combinations in Fig. 14. Do not join rows between figures.

On day 10 eggs were placed in pairs 2–3 mm apart. A brush brought 12 pairs into contact while controls received brush handling without contact. Lead is the time from that manipulation to the separated controls' mean hatch. It is an observed reference that depends on outcomes. It is not a randomized earliest feasible date.

| Lead before control hatch | Plot slots | Mean advance (h) | Separated pair interval (h) | Contact pair interval (h) | Shortening (h) |
|---|---:|---:|---:|---:|---:|
| 4.5–8.5 h | 8 | 2.09 | 4.45 | 0.27–1.84 | 2.61–4.18 |
| 12–66 h | 30 | 7.74 | 4.43 | 1.83–1.97 | 2.47–2.61 |

Ten hours was chosen for description because the text discusses that window for Fig. 10B. No threshold was estimated. Slots receive equal weight. The intervals in the table represent sensitivity to overlapping marks. They are not confidence intervals.

## Reading and verification

The 38 x positions including repeat slots were read to 0.5 h from Fig. 10A. Negative values in A mean advancement. Fig. 10C plots pair intervals for separated (open) and contact (filled) eggs. Where multiple observations have the same x, the order within x is arbitrary across series. No paired-row regression or individual counts were inferred. Aggregates assume the plotted series share lead multiplicities. The 38-slot reconstruction agrees with the method count but cannot certify exact superpositions.

The eight filled slots at 4.5–6.5 h and 12 h were left blank because of overlap. All eight were allowed to range independently from 0 to 2.1 h, conservatively spanning the low visible clusters. With a 3 h upper limit and an additional adverse shift of 0.25 h per arm, average shortening remains at least 1.43 h in the late group and 1.91 h in the early group. These conditional checks do not address selective survival or hidden marks outside the envelope.

For the first 19 leads (up to 24 h), the plotted difference in A gives slope −0.442 and r=−0.770, reproducing the published coefficients to two decimals. Across all 38 slots r=−0.630. The reference time enters both variables with opposite signs. Accordingly, the association alone cannot establish that earlier contact caused greater advancement.

## Sensitivity and interpretation

| Lead split (h) | Additional advance with earlier contact (h) | Additional shortening with earlier contact (h) |
|---|---:|---:|
| 10 | 5.65 | −1.71 to 0.00 |
| 15 | 5.94 | −0.82 to 0.58 |
| 20 | 4.81 | −0.54 to 0.45 |
| 24 | 3.88 | −0.96 to −0.07 |

The timing of contact tracks mean advancement. Even late contact coincides with closer hatching. There is no consistent advantage of earlier contact for within-pair shortening. Equivalence is untested. Mean pair intervals do not recover expected squared gaps. The experiment lacks unilateral versus shared forecast refinement, a validated target, and independent manipulation of a common bound. It supports separating observables in PAYOFF and leaves the primary interaction untested.

Run `python analysis.py Tanaka2017.pdf > fresh.json` and `cmp fresh.json results.json` with Python 3, NumPy and PyMuPDF. This checks the PDF digest and ink at the recorded marks, including the open-circle outlines. It cannot establish overlap multiplicities. Omit the PDF argument for a NumPy-only replay.
