# Independent observed rating-count evidence: MovieLens 100K

29 November 2026 JST. [Pre-run protocol](MARKET_MOVIELENS_EXTERNAL_COUNTS_PROTOCOL_20261129.md) · [execution corrections](MARKET_MOVIELENS_EXTERNAL_COUNTS_EXECUTION_AUDIT_20261129.md) · [successful run](https://github.com/zuizui0223/keiba/actions/runs/46272858544) · [aggregate receipt](../evidence/market-movielens-external-counts-20261129.json).

Actual independent GroupLens rating records: 100000 events, 943 anonymized users, 1682 movies, original source SHA256 06416e597f82b7342361e41163890c81036900f418ad91315590814211dca490. Fixed 48-item roster selected on 28 baseline days only; subsequent 26 complete weeks. Archive observation dates 1997-09-20T03:05:10+00:00–1998-04-22T23:10:38+00:00. Counts measure submitted ratings, not exposure, viewing or purchases. No horse-market or social-influence causal replication.

| Panel | Baseline events | Later events | Stable order pair-intervals with positive pair flow | Incoming rank reversals | Absolute gap opposite directions |
|---|---:|---:|---:|---:|---:|
| all_ratings | 2632 | 13967 | 28262 | 5473 | 1132/29328 |
| ratings_4_or_5 | 1840 | 9345 | 28436 | 5711 | 1563/29328 |

## Within-user timing permutation (499 repetitions)

| Equal-week metric | Observed | Null mean | Central 95% null range | Upper tail MC p | Lower tail MC p |
|---|---:|---:|---:|---:|---:|
| equal_week_rank_reversal_fraction | 0.193210 | 0.193073 | [0.188070, 0.197766] | 0.472000 | 0.530000 |
| equal_week_absolute_gap_nonalignment_fraction | 0.038598 | 0.037838 | [0.035374, 0.040492] | 0.278000 | 0.742000 |

Within-user selected-item multiset, post-baseline timestamp activity, weekly totals and full heldout item totals are preserved. Null evaluates timing exchangeability conditional on users and selected roster, not causal conformity. Cumulative stocks and pairs are dependent. Report both tails and both metrics, no multiplicity adjustment.

## Artificial measurement mask on actual counts

36/36 eligible four-week octet intervals, 6624 actual-count coverage checks across both models. HOLD counts {}. Unbounded h cases {"floor":1,"widened":12}; finite upper bound on h is not required when the share boxes overlap. Prior PR129 unchanged, source-specific repair recorded. All known-stock bounds lie within blind bounds and all tested actual values covered. This is artificial price masking, not observed horse prices.

| Model | Metric | Blind mean width | Known mean width | Truth checks |
|---|---|---:|---:|---:|
| floor | individual_share | 0.185106 | 0.019888 | 288 |
| floor | pair_mass | 0.299129 | 0.039487 | 1008 |
| floor | pair_signed_difference | 0.337706 | 0.039776 | 1008 |
| floor | pair_relative | 1.128364 | 0.156002 | 1008 |
| widened | individual_share | 0.471501 | 0.039783 | 288 |
| widened | pair_mass | 0.609984 | 0.079567 | 1008 |
| widened | pair_signed_difference | 0.918174 | 0.079567 | 1008 |
| widened | pair_relative | 1.607542 | 0.312345 | 1008 |

No raw data redistributed; only aggregate output. Source attribution: GroupLens Research, MovieLens 100K, https://grouplens.org/datasets/movielens/100k/ . Harper, F. M. & Konstan, J. A. (2015). The MovieLens Datasets: History and Context. ACM TiiS 5(4), Article 19. DOI 10.1145/2827872. MovieLens is an observational platform with selected users, unknown exposure and archive-start left truncation. MusicLab remains inaccessible, real independent horse pool and publication timestamps still unavailable. No betting advice, real market causality, raw-data upload, main merge or ledger changes. Artifact 15315001106, sha256:3b972e2be4d09d4abb6bd1fd2a99a5f541b69d6bba34fe06dee839162620272b; ZIP not independently extracted.
