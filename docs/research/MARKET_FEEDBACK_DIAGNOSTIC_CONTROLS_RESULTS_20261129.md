# Conditional feedback timing diagnostics: positive controls and competing explanations

29 November 2026 JST. [Frozen protocol](MARKET_FEEDBACK_DIAGNOSTIC_CONTROLS_PROTOCOL_20261129.md) · [successful run](https://github.com/zuizui0223/keiba/actions/runs/46274240149) · [aggregate receipt](../evidence/market-feedback-diagnostic-controls-20261129.json).

Same exact GroupLens MovieLens 100K source and previous PR130 48-item, 26-week panel; prior observed totals, null means and central intervals reproduced. No independent experiment or new real data. Conditional timing risk set comprises each user's ultimately rated items not yet rated; it is not a real exposure or availability set. Movable events 2847/13967, movable user-weeks 299/1152; only partially assigned groups carry timing variation. Conditional finite-population score variance matrix [[36.75666484294585,30.53885082571935],[30.53885082571935,30.36753739463357]]; orthogonal residual variance 6.045534149801512.

| Statistic | Observed | Null mean | Central 95% null range | Upper tail MC p | Lower tail MC p |
|---|---:|---:|---|---:|---:|
| current_stock_score | 8.416683 | -0.005244 | [-1.867421, 1.877011] | 0.002000 | 1.000000 |
| baseline_stock_score | 7.187582 | -0.010146 | [-1.966744, 1.841161] | 0.002000 | 1.000000 |
| dynamic_orthogonal_score | 4.553576 | 0.007537 | [-2.097955, 2.056799] | 0.002000 | 1.000000 |
| rank_reversal_fraction | 0.193210 | 0.193073 | [0.188070, 0.197766] | 0.472000 | 0.530000 |
| absolute_gap_nonalignment_fraction | 0.038598 | 0.037838 | [0.035374, 0.040492] | 0.278000 | 0.742000 |

## Artificial controls

All 128 replicates/condition preserve actual user-item multiset and weekly counts. Fixed baseline and exogenous persistent news are non-endogenous alternatives. Conditional rejection frequencies refer to empirical uniform-order null limits, not independent real-world causal tests or estimated population power.

| Condition | alpha | Current score mean | Dynamic residual score mean | Current upper/lower rejection | Dynamic upper/lower rejection | Reversal upper/lower rejection | Nonalignment upper/lower rejection |
|---|---:|---:|---:|---|---|---|---|
| feedback | -1 | -8.702771 | -3.513954 | 0.000000/1.000000 | 0.000000/0.937500 | 0.031250/0.007813 | 0.000000/0.132813 |
| feedback | 0 | -0.076050 | -0.062428 | 0.023438/0.046875 | 0.015625/0.007813 | 0.015625/0.023438 | 0.023438/0.015625 |
| feedback | 0.5 | 4.450448 | 1.819791 | 0.984375/0.000000 | 0.421875/0.000000 | 0.031250/0.007813 | 0.054688/0.000000 |
| feedback | 1 | 8.884779 | 3.715043 | 1.000000/0.000000 | 0.960938/0.000000 | 0.078125/0.023438 | 0.132813/0.000000 |
| feedback | 2 | 16.604808 | 7.106903 | 1.000000/0.000000 | 1.000000/0.000000 | 0.156250/0.000000 | 0.398438/0.000000 |
| fixed_baseline | 1 | 7.358318 | 0.005051 | 1.000000/0.000000 | 0.015625/0.000000 | 0.062500/0.007813 | 0.140625/0.007813 |
| exogenous_news | 1 | 1.683599 | 4.453137 | 0.500000/0.101563 | 0.859375/0.000000 | 0.625000/0.000000 | 0.085938/0.015625 |

Dynamic residual removes linear covariance with baseline score, not every exogenous driver. All conditions, both tails and paired contrasts saved; no selected thresholds. Real observed deviations, if present, indicate conditional ordering nonexchangeability only. No observed exposure, display intervention, independent source or actual horse-market behavioral estimate. No inference from dependent pairs or weeks as independent replicates, no causal claims or wagering advice. MovieLens reference GroupLens Research, https://grouplens.org/datasets/movielens/100k/ ; Harper & Konstan (2015), doi:10.1145/2827872. Raw source deleted by workflow; only aggregates archived. Main and frozen ledgers unchanged. Artifact 15315208617, sha256:d1bb87122cf020a8d037618e054497d623253a1cfecf0b64a58405c4d8b37607; ZIP bytes not independently extracted.
