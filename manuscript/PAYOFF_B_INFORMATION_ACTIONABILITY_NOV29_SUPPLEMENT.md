# Supplement S1 — conditional extensions and evidence limits (development, 29 November 2026)

The original dynamic controller and binary strategy model are retained here for provenance, not coequal headlines. The following sections are reproduced from the November 25 candidate (#425); the qualification below controls their use.

### 2.2 Interaction mismatch is generated as well as inherited

Write a signed error relative to an explicitly defined seasonal target as \(e_{i,t}\). After action \(u_{i,t}\), a local model is \(e_{i,t+1}=\phi_{i,t}(e_{i,t}-u_{i,t})+w_{i,t}\), where \(w\) is a change or innovation in the target and \(\phi\) represents passive propagation. With a linear, unclipped action \(u=h\hat e\) and a centered linear observation model with conditional-mean gain \(K\), the conditional-mean retention is \(\lambda=\phi(1-hK)\). This coefficient is not generally equal to a feedback gain, nor is it a full variance-propagation coefficient.

For two actors measured on a common phase coordinate (including any required optimal lag offset), suppose their conditional mean recursions have no unaccounted intercept and constant retentions \(\lambda_1,\lambda_2\). For \(m_t=(e_{1,t}+e_{2,t})/2\), \(\Delta_t=e_{1,t}-e_{2,t}\),

\[
\Delta_{t+1}=(\lambda_1-\lambda_2)m_t+
\frac{\lambda_1+\lambda_2}{2}\Delta_t+(w_{1,t}-w_{2,t}).
\]

Even if \(\Delta_t=0\), a common nonzero phase error and unequal retention can generate divergence when innovations are shared. Under shared constant additive forcing \(w\) and \(|\lambda_i|<1\),

\[
\Delta^*=w\,\frac{\lambda_1-\lambda_2}{(1-\lambda_1)(1-\lambda_2)}.
\]

Thus an actor that improves its tracking relative to a common reference can become less synchronized with a slower-adjusting partner. This does not imply that every timing difference reduces interaction fitness; the resource or interaction window and payoff must be measured separately.

### 2.3 A strategic barrier is distinct from loss of opportunity

The existing PAYOFF-B perfect-information coordination game shows that both an obsolete and an informed convention can be strict equilibria under specified individual gains and mismatch penalties, despite higher joint payoff in the latter. Consequently, restored environmental predictability need not restore coordination in the model. In the explicit synthetic moving-landscape study at mutation step 0.1, 22 of 24 declared positive-interaction design cells contained a coordination barrier and 21 of 24 changed from local extinction to persistence at a coordinated strategy. These are sampled model conditions, not estimated probabilities in nature. The model does not establish natural hysteresis or show that the same parameters govern the empirical systems.


### S1.3 Continuous response robustness (Wave 26)

The historical anchored binary witness had payoff changes (+0.07,-0.23), summed -0.16. With smooth linear-cost continuous response and the same endpoint payoff, the unique Nash equilibrium yielded (+0.226317,+0.051794), sum +0.278110. Anchored quadratic cost sum +0.338518. Fixed fee can restore a local activation barrier and partner loss, but the anchored witness's sum remains positive (+0.151217). Centered continuous linear/quadratic costs still permit B losses in 6/12 contexts each despite no negative summed payoff in those settings. Centered fixed cost yields negative summed payoff in 6/12 settings, and multiple pure equilibria in 1/12. These are results for declared models, not universal statements or sampled natural populations. Smooth convex cost gives strict potential concavity in the stated model; a fixed activation fee creates discontinuity. The potential is not summed welfare. Wave27–30 genetics and reachability are deferred; Wave29 receipt missing and Wave30 unresolved/residual failures remain unpromoted. No claim of natural hysteresis.

Source: https://github.com/zuizui0223/payoff/blob/1745559f301720051058e386191467a3e71fe760/theory/PAYOFF_B_CONTINUOUS_REACTION_NORM_WAVE26_20261126.md

### S1.4 Provisional comparator and non-admitted evidence

The provisional source-restricted E6 comparator finds a long-minus-short migration temperature-response contrast of +0.525253 days/degree C (444 published effects, 269 species, 13 crossed studies; study/species two-way clustered 95% interval +0.224283 to +0.826223). All 13 study-omission estimates are positive. The positive contrast is consistent with weaker advance in long-distance migrants; cue location, physiology, photoperiod and species composition remain possible explanations. This post-open comparison is not direct evidence for information distance and is pending full provenance review before main-text use.


The provisional E6 comparator is not included as main new evidence. The source-conditioned V8 and pooled E6 remain quarantined. The V7 and factorial recruitment #427 contracts are distinct HOLDs, not redefined by the Wave31 identity. The separate exact Theoretical Ecology paper remains separate.
