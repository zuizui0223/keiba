# Independent randomized network experiment: early diversity and conditional history prediction

1 December 2026 JST. [Frozen protocol](MARKET_NETWORK_EXPERIMENT_PROTOCOL_20261201.md) · [Execution audit](MARKET_NETWORK_EXPERIMENT_EXECUTION_AUDIT_20261201.md) · [Successful run](https://github.com/zuizui0223/keiba/actions/runs/46543479055) · [Aggregate receipt](../evidence/market-network-experiment-20261201.json).

Source: Brackbill D, Centola D (2020) Impact of network structure on collective learning: An experimental study in a data science competition. PLOS ONE 15(9): e0237978, doi:10.1371/journal.pone.0237978. S1 Dataset, doi:10.1371/journal.pone.0237978.s012, CC BY. Independent experiment on static global top-four versus local four-neighbor sharing packages; not horse racing, actual vote stocks, a randomized network-order comparison or memory intervention. Authors already reported faster early diffusion, exploration/diversity tradeoff and better final solutions in local networks. Our distinct contributions are missing-state HHI bounds, normalized solution-space distance, and out-of-trial history prediction with sensitivity.

Pinned 2,566 observed participant-round records out of nominal 2,880 (314 missing), 180 initial roster members, eight equal initial solution multisets, 16 groups, 28 complete paired rounds and four complete group trajectories. No entire round missing, no unknown initial-roster IDs, no BIC increases among 2,386 adjacent observed comparisons. One of 589 adjacent copy-coded rows preserves the same observed solution; not recoded. Missing records not imputed.

## Paired trial differences (local/inefficient minus global/efficient)

Equal trial weight, available-case round means. HHI lower implies less concentration; Hamming higher implies greater distance among adopted solution strings. BIC gap lower implies better solution, normalized by trial pooled initial BIC range. Counts of observed distinct adopted strings are lower bounds, not all attempted solutions.

| Window | HHI | Hamming | Mean BIC gap | Best BIC gap | Cumulative distinct adopted | Copy-coded rate | E/R-coded rate | HHI robust lower despite missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| early | -0.337347 | 0.214603 | 0.049240 | -0.055429 | 2.625000 | 0.009345 | 0.050090 | 8/8 |
| late | -0.312204 | 0.087335 | -0.083574 | -0.113735 | 6.575000 | 0.053923 | -0.042108 | 5/8 |
| final | -0.144464 | 0.051053 | -0.105173 | -0.125750 | 6.875000 | 0.009906 | -0.007621 | 2/8 |

Early rounds 1–5: all 8 trial differences HHI negative and Hamming positive (two-sided sign p=.0078125 each, descriptive, unadjusted). HHI lower under local sharing in all 8 even with arbitrary missing roster-state categories. Late 11–15 lower observed HHI 8/8, missingness-robust in 5/8; final lower HHI 6/8 (one tie), missingness-robust 2/8. Final observed mean and best BIC gaps lower 8/8 (sign p=.0078125 each), reproducing direction of authors' result, not independent novel discovery; no BIC bounds for missing cases. Complete paired-round sensitivity only 3 early trials and 1 late/final trial. Copy and exploration-coded rate differences not consistent. Exploration-coded R is rejected attempted solution, not verified independent exploration.

## History-conditioned next observed copy action

Fixed ridge logistic models, leave one entire paired trial out, training-only feature scaling. State-only includes current own BIC/rank/action, round, group concentration, frequency and observed coverage; history adds prior own and group summaries. No actual displayed choices or randomized memory. Equal-trial log loss, improvement = state minus state+history.

| Lane | Eligible rows | Copy-coded | Trials | State loss | State+history loss | Gain | Positive folds |
|---|---:|---:|---:|---:|---:|---:|---:|
| all | 2048 | 460 | 8 | 0.461334 | 0.439507 | 0.021827 | 5/8 |
| exclude_forced | 1952 | 460 | 8 | 0.467944 | 0.443884 | 0.024060 | 5/8 |
| complete_current | 696 | 127 | 6 | 0.683614 | 0.782616 | -0.099002 | 2/6 |

All observed-prefix lane gain +.021827 (5/8 folds), excluding forced target +.024060 (5/8). Largest improvement trial1 +.139188; removing that fold from reported equal-trial average (post hoc diagnostic, no refit) leaves +0.005062. Complete current group lane reverses mean gain to -.099002 (2/6 positive; some test folds small, post-treatment selection). Thus history benefit is NOT robust across coverage sensitivities. No causal memory or evidence for PR137 trace; prior history may proxy latent ability, observed coverage or current unobserved opportunities. LOTO fits overlap; no independent fold p-values. Do not interpret missingness sensitivity as proof of absence.

The most defensible experimental result is early concentration/diversity difference under randomized static network packages, with conservative missing-HHI bounds. No temporal order or three-layer memory identification. Next pursue a controlled network switch or repeated advice task with exact displays and randomized information order; do not stack more synthetic grids as empirical evidence.

Initial serialization-only failure fixed without changing protocol. [Full aggregate artifact](https://github.com/zuizui0223/keiba/actions/runs/46543479055/artifacts/15438305492), sha256:49d5fd71a3bdd16a99b4ab19efc41ca1dc1b50ce001ee8064edd0e1318db789f; digest metadata and upload log agree, ZIP bytes not independently extracted. No raw data redistributed, no main merge or frozen-ledger changes.
