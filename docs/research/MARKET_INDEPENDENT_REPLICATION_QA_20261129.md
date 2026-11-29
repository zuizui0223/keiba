# Independent replication source audit and fictional intake verification

29 November 2026 JST. [Frozen source/validation protocol](MARKET_INDEPENDENT_REPLICATION_PROTOCOL_20261129.md) · [CI run](https://github.com/zuizui0223/keiba/actions/runs/46268710880) · [fictional QA receipt](../evidence/market-independent-replication-qa-20261129.json).

No independent race, pool or cultural-choice records acquired. HK archive metadata exists but no verified source rights; JRA-VAN export absent; NAR monthly data lack interim odds; Princeton MusicLab archive access not completed. No change in empirical evidence beyond PR128. CI uses fictional fixtures only, not a reproduction of external markets.

Two routes implemented: exact observed counts with artificially floor-masked quotes and comparison to true increments; documented quote-plus-total with no individual-count truth. Both compare stock-blind versus fixed known-stock marginal LP bounds; all fixed-stock intervals must lie inside blind intervals. Clock/roster/input provenance flags checked, with source-specific selection rule and provenance requiring separate audit. No causal inference.

## Fictional exact_counts

Declared 4, valid 3, bound-eligible 2, synthetic clusters 2. HOLD counts: {"HOLD_ZERO_STOCK_FOR_PRICE_MASK":1,"HOLD_DECREASING_COUNT":1}. Exact observed (fictional only) count diagnostics: {"runner_intervals":11,"pair_intervals":15,"pair_positive_all_three":15,"absolute_gap_opposite":0,"stock_order_stable":8,"observed_incoming_rank_reversal":3,"observed_pair_attention_vs_internal_opposite":4,"individual_direction_nonzero":11}.

| Mask/model | Metric | Blind mean width | Known mean width | Truth checks |
|---|---|---:|---:|---:|
| floor | individual_share | 0.224738 | 0.038971 | 8 |
| floor | pair_mass | 0.265152 | 0.056124 | 12 |
| floor | pair_signed_difference | 0.388387 | 0.077941 | 12 |
| floor | pair_relative | 0.817382 | 0.200565 | 12 |
| widened | individual_share | 0.292246 | 0.120069 | 8 |
| widened | pair_mass | 0.348844 | 0.160951 | 12 |
| widened | pair_signed_difference | 0.505477 | 0.240139 | 12 |
| widened | pair_relative | 1.041179 | 0.561577 | 12 |

## Fictional quoted_totals

Declared 1, valid 1, bound-eligible 1, synthetic clusters 1. HOLD counts: {}. Exact observed (fictional only) count diagnostics: {}.

| Mask/model | Metric | Blind mean width | Known mean width | Truth checks |
|---|---|---:|---:|---:|
| floor | individual_share | 0.270687 | 0.038808 | 0 |
| floor | pair_mass | 0.304208 | 0.053906 | 0 |
| floor | pair_signed_difference | 0.460790 | 0.077617 | 0 |
| floor | pair_relative | 0.956476 | 0.227717 | 0 |
| widened | individual_share | 0.304530 | 0.106854 | 0 |
| widened | pair_mass | 0.356031 | 0.147437 | 0 |
| widened | pair_signed_difference | 0.528635 | 0.213707 | 0 |
| widened | pair_relative | 1.062834 | 0.587813 | 0 |

All comparisons and coverage assertions passed on these deliberately constructed fixtures. Width reduction is a code/measurement sanity check, not an empirical estimate of information gained in actual races. Zero initial counts hold the artificial masking route but remain eligible for exact-count descriptors; decreasing counts rejected. No raw external data or identifiers uploaded. Artifact 15313321005, sha256:240f74f65d195e8de299c4388ab29169def4a572f5ede6e2d3afc1e9180bc275; ZIP bytes not independently extracted. No main merge or score ledger change.
