# Cross-source speed, stability and collective evaluation: first representation bridge

2026-12-01 JST. [Protocol](SELECTION_SPEED_STABILITY_BRIDGE_PROTOCOL_20261201.md), [successful run](https://github.com/zuizui0223/keiba/actions/runs/46618558033), [receipt](../evidence/selection-speed-stability-bridge-20261201.json). Synthetic tests and PR143 representation parity passed.

## Matching and support
99,987 early candidate starts, 10,827 candidates, complete event keys, zero ambiguous old keys. Exact event/runner match 99,596; identity/context match 96,515; no sex or rank disagreement among eligible comparisons; all 96,515 matched rows have archived quote assessment. New archive reference: 231,036 valid rows, 16,053 races, all with complete classified-runner quotes. Exact month reference 41,665 supported rows; no-month 162,239. Strict requirement that every early start of a candidate passes reference support and identity excludes most candidates, especially represented males (zero in both speed lanes). This is an important selection-on-coverage problem, not an absence of male speed effects.

| Mode | Sex | Panel | Candidates | Positive | Supported candidates | Status |
|---|---|---|---:|---:|---:|---|
| speed_primary | male | mean | 15 | 0 | 0 | HOLD_COMMON_SUPPORT |
| speed_primary | male | stability | 0 | 0 | 0 | HOLD_COMMON_SUPPORT |
| speed_primary | male | evaluation | 15 | 0 | 0 | HOLD_COMMON_SUPPORT |
| speed_primary | female | mean | 18 | 3 | 0 | HOLD_COMMON_SUPPORT |
| speed_primary | female | stability | 2 | 0 | 0 | HOLD_COMMON_SUPPORT |
| speed_primary | female | evaluation | 18 | 3 | 0 | HOLD_COMMON_SUPPORT |
| speed_no_month | male | mean | 815 | 0 | 0 | HOLD_COMMON_SUPPORT |
| speed_no_month | male | stability | 367 | 0 | 0 | HOLD_COMMON_SUPPORT |
| speed_no_month | male | evaluation | 815 | 0 | 0 | HOLD_COMMON_SUPPORT |
| speed_no_month | female | mean | 1024 | 299 | 1005 | OBSERVED_CONDITIONAL_REPRESENTATION |
| speed_no_month | female | stability | 471 | 155 | 452 | OBSERVED_CONDITIONAL_REPRESENTATION |
| speed_no_month | female | evaluation | 1024 | 299 | 1005 | OBSERVED_CONDITIONAL_REPRESENTATION |

## Secondary no-month female results
| Panel | Trait | Total | Entry | Intensity | Conditional permutation p two-sided |
|---|---|---:|---:|---:|---:|
| mean | rank | 0.362089 | 0.360164 | 0.001925 | 0.001 |
| mean | speed | 0.338267 | 0.340867 | -0.002600 | 0.001 |
| mean | speed_given_rank | 0.103180 | 0.106170 | -0.002990 | 0.078 |
| mean | rank_given_speed | 0.160151 | 0.156823 | 0.003328 | 0.006 |
| stability | rank | 0.264614 | 0.293845 | -0.029231 | 0.001 |
| stability | speed | 0.205576 | 0.215243 | -0.009667 | 0.008 |
| stability | stability | 0.172516 | 0.172315 | 0.000201 | 0.038 |
| stability | stability_given_rank_speed | 0.139811 | 0.143472 | -0.003662 | 0.078 |
| evaluation | rank | 0.362089 | 0.360164 | 0.001925 | 0.001 |
| evaluation | speed | 0.338267 | 0.340867 | -0.002600 | 0.001 |
| evaluation | evaluation | 0.516742 | 0.500003 | 0.016739 | 0.001 |
| evaluation | evaluation_given_rank_speed | 0.377695 | 0.352390 | 0.025305 | 0.001 |

Mean/evaluation support 1,005 candidates, 289 observed-positive, seven cells. Stability 452 candidates, 145 observed-positive, seven cells. Speed and rank marginal positive, rank conditional on speed .160151 (p=.006), speed conditional on rank .103180 (p=.078); not a direct comparison of causal selection gradients. Stability marginal .172516 (p=.038), conditional on rank/speed .139811 (p=.078); not evidence of causal selection on generalism. Archived quote assessment conditional on rank and speed .377695 (p=.001), positive in three birth cohorts (.306426/.266243/.563508), leave-one-positive range [.363302,.395783]. Rank/quote joint model has not been fit to an independent period. Unadjusted permutation tests on a restricted secondary support; quote semantics and timing not independently established. Assessment may proxy class, management, pedigree, health and other unmeasured traits; no causal social influence or breeder preference. Observed offspring representation is not true fertility.

## Decision
Do not headline this as a fully supported joint selection mechanism. Preserve strict primary HOLD and every male HOLD. Next freeze a quote-only comparison independent of speed support, and a continuous partial-pooling speed reference trained on other dates, with complete early-history match and a declared partial-history sensitivity. Quantify phenotype and representation selection on coverage, match reasons, same-support comparisons, and do not relabel a conditional association as adaptive genetic response. No main merge or raw export.
