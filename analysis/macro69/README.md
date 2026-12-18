# Replicated partner dates under unequal error variance

Proposed addendum to Macro68 §2.1 and Supplement S1.2. Synthetic checks only. The primary realized squared-gap contrast stays visible. The additional estimand concerns the repeatable component of timing separation. A noisy realized gap can matter biologically even when its repeatable component vanishes.

## Suggested manuscript insertion

A positive separation contrast alone cannot establish which partner responded. In a prospective experiment, replicate each treatment with independent pairs exposed to the same cue realization and target conditions. For the signed lag-adjusted difference A minus B, average products across distinct pairs within each treatment and cue block. Under conditionally uncorrelated, centered deviations, this estimates the squared conditional mean difference even when execution variance varies across treatments. Repeat the contrast on those products and compare the signed responses with predictions fixed by independent calibration. Report realized squared differences alongside these estimates. A shared disturbance can bias both estimates, and a response common to both partners is invisible to their difference. Measure each partner's target error separately.

## Identification

Within a fixed scenario and cell write D_i = mu + e_i. Assume a common conditional mean and finite second moments. For k >= 2 let

    Q = sum(D_i²)/k
    P = [(sum D_i)² - sum(D_i²)]/[k(k-1)]
    R = P - 2 d mean(D_i) + d²

Here d is max(b,n) minus max(b,m) in U and zero in N and S. Predictions must be fixed outside the outcome sample. E[Q] equals mu² plus mean error variance. E[P] equals mu² plus mean covariance over distinct pairs by expansion. With zero covariance, E[R] = (mu-d)². In a sample Q-P equals the usual sample variance. Retain negative estimates of P and R. Shared calibration errors and block-wide disturbances cannot be removed by increasing k within one affected batch.

Apply J(X) = (X_rU - X_rS) - (X_tU - X_tS) within each block, then average equally over blocks sampled from the intended scenario distribution. P targets squared conditional means. It recovers the paper's latent contrast only if those means equal the specified optimal gaps. Heterogeneous genuine responses can contribute to Q-P. Pooling opposite cue realizations before forming products can erase the signal. A squared-gap match alone cannot distinguish a gap from its negative. Even R cannot distinguish two mechanisms with the same signed gap.

## Finite checks

The two equally likely target dates are 110 and 130. A symmetric binary signal of accuracy q gives posterior dates 120 ± 10(2q−1). Bounds are 110 and 125. Enumerate both signals and all equiprobable sign vectors. Only A in relaxed S receives additive recording error ±a, independently by pair or with a common sign. In the swap control B alone receives the refinement in U. All contrasts and residuals below are in days².

| q | scenario | predicted J | J(Q) | J(P) | R relaxed U | R relaxed S |
|---|---|---:|---:|---:|---:|---:|
| .9 | clean | 59.5 | 59.5 | 59.5 | 0 | 0 |
| .9 | independent a=8 | 59.5 | −4.5 | 59.5 | 0 | 0 |
| .6 | independent a=3 | 4 | −5 | 4 | 0 | 0 |
| .6 | common a=3 | 4 | −5 | −5 | 0 | 9 |
| .9 | swap | 59.5 | 59.5 | 59.5 | 256 | 0 |

In this one-cell perturbation J(Q) crosses zero when a exceeds the square root of predicted J. The chosen amplitudes illustrate failure and have no empirical calibration. Enumeration verifies expectations, without assessing power or field error rates.

## Prospective use

1. Freeze lags, prior m, posterior n, bounds, target and scenario sampling independently. Record n as the scenario's potential refined forecast even in N. Deliver it to neither partner (N), A only (U), or both (S).
2. Within each scenario randomize at least two independent pairs per cell across six cells, with separate measurement batches where possible. Two permits estimation only. Determine precision from independent blocks. Ensure common counterfactual cues within a block and no spillover.
3. Run `python macro69.py` for the frozen synthetic report or `python macro69.py complete_blocks.csv` for descriptive estimates. CSV header follows.

    block,bound,arm,unit,date_a,date_b,m,n,b

Use r/t for relaxed/tight and N/U/S for arm. Each unit is a globally unique pair ID. All dates are numeric days on one lag-adjusted scale. The program checks replication, forecast and bound matching, finite values and unique IDs. Verify against the assignment roster before analysis. It cannot detect an omitted block or every missing unit. No complete-case causal inference is authorized by these checks.

4. Report all six cells and each J. The SE is the sample SD of block statistics divided by the square root of the block count, valid as an estimated standard error for independent identically distributed blocks. Ignore it for enumerated fixtures. Shared batches, unequal scenario sampling, missing outcomes, calibration uncertainty and repeated subjects require design-specific inference. No significance test or biological validation is claimed.
