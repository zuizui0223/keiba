# Recorded sire-group entry association transfers across held-out birth cohorts

2026-12-02 JST. [Frozen protocol](LINEAGE_ENTRY_COHORT_TRANSFER_PROTOCOL_20261202.md); [execution-only correction](LINEAGE_ENTRY_COHORT_TRANSFER_EXECUTION_AUDIT_20261202.md); [successful run](https://github.com/zuizui0223/keiba/actions/runs/46816878411); [receipt](../evidence/lineage-entry-cohort-transfer-20261202.json). All source/aggregate parity gates passed. Same logistic objective solved via L-BFGS-B or damped Newton refinement, all gradient gates and synthetic QA passed.

## Fold-level common support
| Lane | Role | Held-out cohort | Source parent grouping | Candidates | Positive | Groups | Log-loss gain lambda2 | Log-loss gain lambda10 |
|---|---|---|---|---:|---:|---:|---:|---:|
| all | male | 2008 | sire | 1477 | 11 | 66 | 0.000798 | 0.000461 |
| all | male | 2008 | dam | 86 | 0 | 86 | HOLD | HOLD |
| all | male | 2009 | sire | 1420 | 12 | 71 | 0.001541 | 0.000664 |
| all | male | 2009 | dam | 86 | 1 | 86 | HOLD | HOLD |
| all | male | 2010 | sire | 1248 | 4 | 76 | HOLD | HOLD |
| all | male | 2010 | dam | 86 | 1 | 86 | HOLD | HOLD |
| all | female | 2008 | sire | 1232 | 473 | 57 | 0.038668 | 0.031871 |
| all | female | 2008 | dam | 81 | 41 | 81 | HOLD | HOLD |
| all | female | 2009 | sire | 1181 | 459 | 65 | 0.051241 | 0.039658 |
| all | female | 2009 | dam | 81 | 36 | 81 | HOLD | HOLD |
| all | female | 2010 | sire | 1092 | 430 | 64 | 0.038954 | 0.034447 |
| all | female | 2010 | dam | 81 | 38 | 81 | HOLD | HOLD |
| full | male | 2008 | sire | 1382 | 11 | 65 | 0.000878 | 0.000479 |
| full | male | 2008 | dam | 71 | 0 | 71 | HOLD | HOLD |
| full | male | 2009 | sire | 1365 | 12 | 68 | 0.001529 | 0.000665 |
| full | male | 2009 | dam | 71 | 1 | 71 | HOLD | HOLD |
| full | male | 2010 | sire | 1212 | 4 | 72 | HOLD | HOLD |
| full | male | 2010 | dam | 71 | 1 | 71 | HOLD | HOLD |
| full | female | 2008 | sire | 1157 | 443 | 57 | 0.023398 | 0.019713 |
| full | female | 2008 | dam | 68 | 35 | 68 | HOLD | HOLD |
| full | female | 2009 | sire | 1144 | 443 | 64 | 0.034047 | 0.027138 |
| full | female | 2009 | dam | 68 | 27 | 68 | HOLD | HOLD |
| full | female | 2010 | sire | 1076 | 423 | 62 | 0.024726 | 0.023233 |
| full | female | 2010 | dam | 68 | 31 | 68 | HOLD | HOLD |
| partial80 | male | 2008 | sire | 1470 | 11 | 65 | 0.000813 | 0.000446 |
| partial80 | male | 2008 | dam | 83 | 0 | 83 | HOLD | HOLD |
| partial80 | male | 2009 | sire | 1408 | 12 | 70 | 0.001580 | 0.000677 |
| partial80 | male | 2009 | dam | 83 | 1 | 83 | HOLD | HOLD |
| partial80 | male | 2010 | sire | 1242 | 4 | 76 | HOLD | HOLD |
| partial80 | male | 2010 | dam | 83 | 1 | 83 | HOLD | HOLD |
| partial80 | female | 2008 | sire | 1222 | 470 | 57 | 0.021550 | 0.019066 |
| partial80 | female | 2008 | dam | 76 | 38 | 76 | HOLD | HOLD |
| partial80 | female | 2009 | sire | 1177 | 457 | 64 | 0.033408 | 0.026870 |
| partial80 | female | 2009 | dam | 76 | 32 | 76 | HOLD | HOLD |
| partial80 | female | 2010 | sire | 1089 | 429 | 63 | 0.023693 | 0.022859 |
| partial80 | female | 2010 | dam | 76 | 35 | 76 | HOLD | HOLD |

## Pooled fixed-estimator evaluation
| Lane | Role | Group/penalty | Candidates | Positive | Log-loss gain | Conditional sire-cluster 95% | Brier gain |
|---|---|---|---:|---:|---:|---|---:|
| all | male | sire/2 | HOLD (2/3 folds) | — | — | — | — |
| all | male | sire/10 | HOLD (2/3 folds) | — | — | — | — |
| all | male | dam/2 | HOLD (0/3 folds) | — | — | — | — |
| all | male | dam/10 | HOLD (0/3 folds) | — | — | — | — |
| all | female | sire/2 | 3505 | 1362 | 0.042993 | [0.019812, 0.069315] | 0.018554 |
| all | female | sire/10 | 3505 | 1362 | 0.035298 | [0.015376, 0.058342] | 0.015178 |
| all | female | dam/2 | HOLD (0/3 folds) | — | — | — | — |
| all | female | dam/10 | HOLD (0/3 folds) | — | — | — | — |
| full | male | sire/2 | HOLD (2/3 folds) | — | — | — | — |
| full | male | sire/10 | HOLD (2/3 folds) | — | — | — | — |
| full | male | dam/2 | HOLD (0/3 folds) | — | — | — | — |
| full | male | dam/10 | HOLD (0/3 folds) | — | — | — | — |
| full | female | sire/2 | 3377 | 1309 | 0.027429 | [0.009993, 0.047096] | 0.011718 |
| full | female | sire/10 | 3377 | 1309 | 0.023350 | [0.008821, 0.040055] | 0.009741 |
| full | female | dam/2 | HOLD (0/3 folds) | — | — | — | — |
| full | female | dam/10 | HOLD (0/3 folds) | — | — | — | — |
| partial80 | male | sire/2 | HOLD (2/3 folds) | — | — | — | — |
| partial80 | male | sire/10 | HOLD (2/3 folds) | — | — | — | — |
| partial80 | male | dam/2 | HOLD (0/3 folds) | — | — | — | — |
| partial80 | male | dam/10 | HOLD (0/3 folds) | — | — | — | — |
| partial80 | female | sire/2 | 3488 | 1356 | 0.026221 | [0.008518, 0.044318] | 0.011228 |
| partial80 | female | sire/10 | 3488 | 1356 | 0.022884 | [0.008453, 0.038626] | 0.009554 |
| partial80 | female | dam/2 | HOLD (0/3 folds) | — | — | — | — |
| partial80 | female | dam/10 | HOLD (0/3 folds) | — | — | — | — |

Female primary all-candidate sire group lane, lambda2: 3505 supported candidates/1362 positive, 69 source sire groups, log loss .597954→.554961 (7.19% lower); gain .042993, sire-cluster conditional 95% [.019812,.069315], dam-cluster [.033785,.052228]. All three held-out birth cohorts have positive gains, including stronger shrinkage. Female quote-complete lane: 3377/1309, gain .027429, relative reduction 4.75%, sire-cluster [.009993,.047096]. Partial80 lane similar. These are different coverage supports and cannot be subtracted to quantify information redundancy. Male sire lanes positive in two folds, 2010 only four supported positives, hence all pooled male lanes HOLD. Dam groups insufficient in every fold for both sexes. Not a direct sex/parent-role effect comparison. Retrospective leave-one-cohort-out, not chronological forecasting or independent replication, and candidate cohorts previously inspected in aggregate. Conditional bootstrap of fixed predictions does not include refitting or joint crossed-family dependence. E=observed racing offspring, not actual breeding participation. Source sire group effect may reflect management, bloodline reputation, unobserved class/phenotype, mating and ascertainment; no evidence of causal genetic effect or social selection mechanism. 

## Decision
This is useful evidence that source-sire group entry structure is repeatable across birth cohorts in females, above fixed rank/effort and archived assessment models. Retain all male/dam HOLDs. Next prioritize a held-out common-support diagnostic for actual speed/class/assessment plus source-group offsets, and the independently frozen absolute-versus-relative context-switch analysis. No additional claim of actual neutral drift, heritability, or population-wide fitness. No raw export, main merge or forecasts.
