# History-dependent information-source reweighting and accuracy–consensus nonalignment after an experimental shock

1 December 2026 JST. [Intake](MARKET_ADAPTIVE_SHOCK_INTAKE_20261201.md) · [Frozen analysis](MARKET_ADAPTIVE_SHOCK_PROTOCOL_20261201.md) · [Design audit](../evidence/market-adaptive-shock-design-20261201.json) · [Successful analysis](https://github.com/zuizui0223/keiba/actions/runs/46547240194) · [Aggregate receipt](../evidence/market-adaptive-shock-20261201.json).

Almaatouq A, Noriega-Campero A, Alotaibi A, Krafft PM, Moussaid M, Pentland A (2020). Adaptive social networks promote the wisdom of crowds. PNAS 117:11379–11386. https://doi.org/10.1073/pnas.1917687117. Replication data https://doi.org/10.7910/DVN/EOYZKH, V7.1 CC0, original file 10620361, SHA256 531eb85b4af7a462962244deb059b4eb5a6788d7fcb51f4ebf1cd7c49b635797. The source already reports adaptive-network and feedback performance effects, and post-shock decentralization. This reanalysis adds fixed assigned-quality alignment (old/new labels), its recovery contrast, and exact decomposition of social revision into individual squared error, group mean squared error, and within-group variance. No claims of novelty of general post-shock adaptation or causal mental memory.

## Source and eligibility

28,460 rows originally; excluded both solo conditions (8,060 rows, E1 solo has 40 duplicate keys at game-round-person grain). All five network conditions retained, 85 games (E1 dynamic/static 20 each, E2 full/self/no feedback 15 each), 1,020 distinct participants, no participant across multiple games, 20,400 rows, no duplicated keys. Complete 12-person by 20-round rosters. Four each easy/medium/hard per game in each half; all 1,020 participants switch assigned difficulty at round11. 20,400 reconstructed indegree checks agree exactly, 39,980 available reported-error checks agree, no static edge changes. 36/85 networks unchanged from round10 to round11 (includes 20 static). Paired independent/revised values 19,902/20,400, 1,700 eligible game-rounds, 1,308 fully observed game-rounds. No use of prior mislabeled alter guesses. Missing data not imputed.

## Old versus new information-source alignment

Quality q = easy 1, medium 0, hard -1. A(q) = mean q over directed edge targets minus mean q over all group members. Old/new quality labels are from halves 1/2, with new labels before shock used only retrospectively. This measures objective assigned signal-quality association, not actual cognitive weighting. Static graph is balanced in-degree and has alignment zero under both labels by design. Prior alignment can become negative under new labels because the actual quality reshuffle changes the meaning of an unchanged tie.

| Condition | Old A pre (6–10) | New A shock (11) | Old A shock | New A late (16–20) | Old A late | D recovery (new−old, late minus shock) | 95% interval | Positive games |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| 1/dynamic | 0.321359 | -0.276349 | 0.364008 | 0.005459 | 0.102139 | 0.543677 | [0.355993, 0.731362] | 20/20 |
| 1/static | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | [0.000000, 0.000000] | 0/20 |
| 2/dynamic_full_feedback | 0.377066 | -0.258456 | 0.421908 | 0.036603 | 0.249556 | 0.467412 | [0.312905, 0.621919] | 14/15 |
| 2/dynamic_self_feedback | 0.092858 | -0.063313 | 0.112421 | -0.002982 | 0.058348 | 0.114404 | [0.026492, 0.202317] | 12/15 |
| 2/dynamic_no_feedback | 0.118995 | -0.058367 | 0.139021 | 0.039789 | 0.026629 | 0.210548 | [0.117638, 0.303458] | 14/15 |

Primary late-minus-shock contrast of D across randomized packages, descriptive Welch95 on game averages:

| Comparison | Difference | 95% interval |
|---|---:|---|
| 1: dynamic − static | 0.543677 | [0.355993, 0.731362] |
| 2: dynamic_full_feedback − dynamic_no_feedback | 0.256864 | [0.082953, 0.430774] |
| 2: dynamic_full_feedback − dynamic_self_feedback | 0.353008 | [0.181211, 0.524805] |

All three recovery contrasts positive. However **new-quality alignment itself is not distinguishable from zero at late phase in any of the five conditions**; full feedback starts from worse postshock alignment, and larger recovery does not establish higher final alignment or optimal choice of information source. All participants switch quality, old/new labels not independent. No unshocked treatment; temporal changes may also reflect changing tasks and learning. No causal mediation.

## Same-person accuracy/consensus decomposition

Exact reduction in individual mean squared error = reduction in squared error of group mean + reduction in within-group variance. Matched observed people, 1,700 verified identities; not independent pair statistics. Below are equal-game mean estimates and descriptive game-level intervals.

| Condition | Phase | Group squared error gain | Dispersion reduction | Individual MSE gain | Contraction but accuracy worsened / contraction game-rounds |
|---|---|---:|---:|---:|---:|
| 1/dynamic | pre | 0.024752 | 0.029315 | 0.054067 | 16/96 |
| 1/dynamic | shock | -0.009372 | 0.027015 | 0.017643 | 9/17 |
| 1/dynamic | early | 0.016872 | 0.023754 | 0.040626 | 19/65 |
| 1/dynamic | late | 0.027802 | 0.030434 | 0.058236 | 13/97 |
| 1/static | pre | 0.015549 | 0.020062 | 0.035610 | 16/93 |
| 1/static | shock | -0.002586 | 0.026635 | 0.024049 | 7/18 |
| 1/static | early | 0.010727 | 0.020759 | 0.031486 | 17/68 |
| 1/static | late | 0.020698 | 0.018568 | 0.039266 | 17/93 |
| 2/dynamic_full_feedback | pre | 0.026616 | 0.031108 | 0.057723 | 10/74 |
| 2/dynamic_full_feedback | shock | -0.017807 | 0.023072 | 0.005265 | 2/12 |
| 2/dynamic_full_feedback | early | 0.002846 | 0.027277 | 0.030123 | 22/53 |
| 2/dynamic_full_feedback | late | 0.029321 | 0.031259 | 0.060580 | 13/69 |
| 2/dynamic_self_feedback | pre | 0.015213 | 0.021485 | 0.036698 | 15/72 |
| 2/dynamic_self_feedback | shock | -0.027018 | 0.019311 | -0.007708 | 4/13 |
| 2/dynamic_self_feedback | early | 0.020136 | 0.023469 | 0.043605 | 13/54 |
| 2/dynamic_self_feedback | late | 0.020388 | 0.019831 | 0.040219 | 8/70 |
| 2/dynamic_no_feedback | pre | 0.010496 | 0.016181 | 0.026677 | 16/65 |
| 2/dynamic_no_feedback | shock | 0.011372 | 0.017396 | 0.028768 | 1/13 |
| 2/dynamic_no_feedback | early | 0.007745 | 0.025351 | 0.033096 | 20/57 |
| 2/dynamic_no_feedback | late | 0.009149 | 0.015223 | 0.024372 | 15/67 |

E1 dynamic: at shock mean dispersion reduction +.027015 while group squared error gain −.009372 (95% includes zero); 9/17 contraction game-rounds worsened group accuracy, versus 16/96 pre and 13/97 late. E2 full feedback: 22/53 contraction game-rounds in early phase worsen group accuracy, versus 10/74 pre and 13/69 late. These proportions are descriptive and dependent within games, not a tested temporal contrast or causal harm. In E1 dynamic the late-minus-shock improvement in collective squared error gain is +.037174, but dynamic minus static change contrast +.013890 [−.028869,.056649] unresolved. E2 full minus no feedback +.049352 [−.005304,.104008], full minus self −.000278 [−.079041,.078486] also unresolved. Hence the alignment recovery contrasts cannot be promoted into confirmed differences in the speed of group accuracy recovery. Complete-roster sensitivity and all endpoints retained; post-treatment selection, sparse complete windows. Game-level descriptive intervals not multiplicity adjusted; no general causal memory effect, no true market, betting, or prediction. No main merge or frozen-ledger edits.

Artifact 15438399287, sha256:b3b2c655c09d921f584f1e9e9ed1ec67caa7141eceb25c6d8dc3c9ed42ab2385; upload-log and metadata digest agree; ZIP not independently extracted.
