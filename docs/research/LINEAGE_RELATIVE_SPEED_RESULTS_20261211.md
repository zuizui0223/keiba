# Recorded family association beyond absolute and relative speed

2026-12-11 JST. [Frozen protocol](LINEAGE_RELATIVE_SPEED_PROTOCOL_20261211.md); [successful run](https://github.com/zuizui0223/keiba/actions/runs/48704951412); [full aggregate receipt](../evidence/lineage-relative-speed-20261211.json). Both original PR157 and PR168 scientific summaries replayed on all four sex/coverage lanes before new models. Synthetic tests passed. The complete job stdout was parsed, and artifact metadata and upload-log digest agree (ZIP bytes not independently extracted). Independent aggregate audit: 48 pooled lanes (24 male HOLD), maximum loss identity error 1.2143e-16, maximum original pooled metrics difference 0.0000e+0.

## Frozen primary result
On exactly the PR157 complete-history female supported test candidates (3330; 1296 observed-positive; 66 recorded sire groups), all models include the original rank, effort, archived assessment and class-shift feature set. A is the exact original absolute-speed model; R replaces A with relative speed in the same feature columns; AR adds the frozen relative-speed columns to A. At offset penalty 2, gain from adding a recorded sire-group offset is .027100114 for A, .026288204 for R, and .026632313 for AR. AR loss .572530321 to .545898007; conditional sire-cluster interval [.008174090,.045621869], dam [.018378663,.035129120]. Brier gain .011891459. AR retains 98.274% of original A point gain; relative error reduction 4.652%. A-minus-AR group gain difference .000467801, conditional sire interval [-.000107042,.001067164]. This does not establish equivalence, zero attenuation or a causal fraction of family effects. The point gain is essentially retained in the fixed models. All three birth-cohort AR gains positive (.024117092/.033098661/.022521370); fixed-prediction leave-one-sire range [.021075418,.029368351]. R substitution modestly reduces gain (.000811910, interval [.000101471,.001615460]) but does not remove association. AR is not a better prediction model by default: primary A-minus-AR group-model loss is -.000009495, and earlier-cohort-only AR baseline and group losses are worse than A. No model selection based on these outcomes.

## All supported pooled lanes
All entries are conditional fixed-prediction comparisons on identical supported candidates within lane and split. Penalty values refer to the recorded sire offsets, not the baseline ridge. Intervals are sire-cluster 95%, not full refitting or crossed-family uncertainty.

| Coverage | Sex | Split | Model/penalty | Test N/E-positive | Baseline loss | Group loss | Gain [95%] | Brier gain |
|---|---|---|---|---:|---:|---:|---|---:|
| full | female | leave_one_cohort | A/2 | 3330/1296 | 0.572989 | 0.545889 | 0.027100 [0.008468, 0.046521] | 0.011952 |
| full | female | leave_one_cohort | A/10 | 3330/1296 | 0.572989 | 0.550109 | 0.022880 [0.007748, 0.039464] | 0.009870 |
| full | female | leave_one_cohort | R/2 | 3330/1296 | 0.571415 | 0.545126 | 0.026288 [0.007968, 0.045157] | 0.011701 |
| full | female | leave_one_cohort | R/10 | 3330/1296 | 0.571415 | 0.549121 | 0.022293 [0.007513, 0.038533] | 0.009695 |
| full | female | leave_one_cohort | AR/2 | 3330/1296 | 0.572530 | 0.545898 | 0.026632 [0.008174, 0.045622] | 0.011891 |
| full | female | leave_one_cohort | AR/10 | 3330/1296 | 0.572530 | 0.550037 | 0.022494 [0.007612, 0.038695] | 0.009805 |
| full | female | earlier_cohort_only | A/2 | 2079/838 | 0.582693 | 0.554756 | 0.027937 [0.006915, 0.051390] | 0.013114 |
| full | female | earlier_cohort_only | A/10 | 2079/838 | 0.582693 | 0.560263 | 0.022430 [0.006926, 0.039933] | 0.010101 |
| full | female | earlier_cohort_only | R/2 | 2079/838 | 0.580409 | 0.553505 | 0.026904 [0.007047, 0.049078] | 0.012698 |
| full | female | earlier_cohort_only | R/10 | 2079/838 | 0.580409 | 0.558698 | 0.021711 [0.006794, 0.038293] | 0.009860 |
| full | female | earlier_cohort_only | AR/2 | 2079/838 | 0.582900 | 0.555820 | 0.027081 [0.006557, 0.049868] | 0.012784 |
| full | female | earlier_cohort_only | AR/10 | 2079/838 | 0.582900 | 0.561095 | 0.021806 [0.006648, 0.038789] | 0.009854 |
| partial80 | female | leave_one_cohort | A/2 | 3484/1355 | 0.573377 | 0.547242 | 0.026136 [0.008824, 0.045653] | 0.011525 |
| partial80 | female | leave_one_cohort | A/10 | 3484/1355 | 0.573377 | 0.550810 | 0.022567 [0.008189, 0.038751] | 0.009710 |
| partial80 | female | leave_one_cohort | R/2 | 3484/1355 | 0.571985 | 0.546710 | 0.025275 [0.008528, 0.044264] | 0.011277 |
| partial80 | female | leave_one_cohort | R/10 | 3484/1355 | 0.571985 | 0.550034 | 0.021950 [0.007853, 0.037720] | 0.009531 |
| partial80 | female | leave_one_cohort | AR/2 | 3484/1355 | 0.573174 | 0.547549 | 0.025625 [0.008799, 0.044630] | 0.011458 |
| partial80 | female | leave_one_cohort | AR/10 | 3484/1355 | 0.573174 | 0.551017 | 0.022157 [0.008011, 0.037976] | 0.009637 |
| partial80 | female | earlier_cohort_only | A/2 | 2135/860 | 0.584878 | 0.556415 | 0.028463 [0.007706, 0.051948] | 0.013338 |
| partial80 | female | earlier_cohort_only | A/10 | 2135/860 | 0.584878 | 0.562004 | 0.022874 [0.006688, 0.040507] | 0.010260 |
| partial80 | female | earlier_cohort_only | R/2 | 2135/860 | 0.582990 | 0.555659 | 0.027331 [0.007323, 0.049515] | 0.012895 |
| partial80 | female | earlier_cohort_only | R/10 | 2135/860 | 0.582990 | 0.560902 | 0.022088 [0.006519, 0.038701] | 0.009988 |
| partial80 | female | earlier_cohort_only | AR/2 | 2135/860 | 0.585523 | 0.557949 | 0.027574 [0.007363, 0.050413] | 0.012988 |
| partial80 | female | earlier_cohort_only | AR/10 | 2135/860 | 0.585523 | 0.563301 | 0.022222 [0.006366, 0.039217] | 0.009993 |

Male full and partial80 pools all HOLD, both splits and both penalties, because only 3 or 4 supported positive observations remain in the 2010 fold. Earlier supported-fold gains are in the full receipt, not pooled evidence. No direct sex comparison.

## Paired secondary comparisons
Positive gain difference means a smaller group gain after substitution/addition; descriptive fraction is the difference divided by A gain. Baseline and group loss differences use A minus the comparison model. Intervals are unadjusted secondary sensitivities, not causal mediation estimates.

| Coverage | Split | Contrast | Gain difference [sire interval] | Attenuation of point gain | Baseline loss difference | Group loss difference |
|---|---|---|---|---:|---:|---:|
| full | leave_one_cohort | A_minus_R/2 | 0.000812 [0.000101, 0.001615] | 2.996% | 0.001574 | 0.000762 |
| full | leave_one_cohort | A_minus_AR/2 | 0.000468 [-0.000107, 0.001067] | 1.726% | 0.000458 | -0.000009 |
| full | leave_one_cohort | A_minus_R/10 | 0.000586 [0.000062, 0.001246] | 2.562% | 0.001574 | 0.000988 |
| full | leave_one_cohort | A_minus_AR/10 | 0.000386 [-0.000054, 0.000911] | 1.687% | 0.000458 | 0.000072 |
| full | earlier_cohort_only | A_minus_R/2 | 0.001034 [-0.000213, 0.002465] | 3.700% | 0.002284 | 0.001250 |
| full | earlier_cohort_only | A_minus_AR/2 | 0.000857 [0.000188, 0.001606] | 3.067% | -0.000207 | -0.001064 |
| full | earlier_cohort_only | A_minus_R/10 | 0.000719 [-0.000123, 0.001748] | 3.206% | 0.002284 | 0.001565 |
| full | earlier_cohort_only | A_minus_AR/10 | 0.000625 [0.000140, 0.001238] | 2.785% | -0.000207 | -0.000832 |
| partial80 | leave_one_cohort | A_minus_R/2 | 0.000861 [0.000202, 0.001608] | 3.293% | 0.001393 | 0.000532 |
| partial80 | leave_one_cohort | A_minus_AR/2 | 0.000510 [-0.000072, 0.001148] | 1.953% | 0.000203 | -0.000307 |
| partial80 | leave_one_cohort | A_minus_R/10 | 0.000617 [0.000099, 0.001229] | 2.734% | 0.001393 | 0.000776 |
| partial80 | leave_one_cohort | A_minus_AR/10 | 0.000410 [-0.000051, 0.000952] | 1.818% | 0.000203 | -0.000207 |
| partial80 | earlier_cohort_only | A_minus_R/2 | 0.001132 [-0.000011, 0.002388] | 3.977% | 0.001888 | 0.000756 |
| partial80 | earlier_cohort_only | A_minus_AR/2 | 0.000889 [0.000210, 0.001679] | 3.124% | -0.000645 | -0.001534 |
| partial80 | earlier_cohort_only | A_minus_R/10 | 0.000786 [-0.000023, 0.001721] | 3.435% | 0.001888 | 0.001102 |
| partial80 | earlier_cohort_only | A_minus_AR/10 | 0.000652 [0.000154, 0.001270] | 2.851% | -0.000645 | -0.001297 |

Female AR gains persist at penalty 10 and in both coverage and earlier-cohort-only sensitivities. Earlier-only primary-coverage AR gain .027080550 [.006557149,.049867570] on 2079/838; point attenuation 3.067%, paired difference interval positive, while primary pooled attenuation interval crosses zero. Earlier-only is not a chronological outcome holdout; do not claim unchanged gain in every split. Partial80 and complete-history are overlapping observations. Prior PR157 archived assessment attenuated group gain more substantially (about 39% descriptively on its same support); this is not a causal comparative mediation test.

## Decision
Support the narrower conclusion: measured within-race relative speed does not eliminate the held-out recorded sire-group association with observed racing-descendant entry in females under the frozen model and support. This complements conditional family placement, not an independent replication. Does not imply family selection, genetic superiority, reproductive fitness, actual breeder cue use, causal preference, or a residual percentage attributable to genes. Race assignment, effort, field composition, class and management are endogenous. The reference uses retrospective dates, and birth-cohort holdout is not prospective. Candidate coverage and recorded descendant participation are selected. Preserve all male HOLDs, H3 feasibility failures, and registry/rights gates. Freeze this series without further feature or penalty searches; no main merge or submission.
