# Competitive benchmark shift: aggregate derivation and frozen next analysis

2026-12-06 JST. Secondary, post-result derivation of PR142, not an independent replication. Base manuscript v0.15 remains frozen. Source receipt [historical-speed-relative-selection-20261201.json](../evidence/historical-speed-relative-selection-20261201.json), blob SHA 52b762126b7955a5a54516ea28f094d0d766985e, source run 46582966554. No raw data acquired or re-fitted.

## Derived fixed-speed benchmark erosion

For the same hypothetical absolute speed s in a matched context, define R_t=s/M_t where M_t is the geometric mean of race median speeds. Its percentage change is 100*expm1(-delta log median). Likewise, the change relative to the geometric mean winning speed is 100*expm1(-delta log winner). Across contexts, these are changes in weighted geometric ratios, not mean runner percentiles, win probabilities, absolute physiological ability, or reproductive fitness. A positive median change raises the competitive benchmark irrespective of its cause. Winner-gap change = delta log winner - delta log median. The ratio of positive log winner gain to positive log median gain is descriptive only (not the percentage of an individual's adaptation offset by competitors). Both weights retained, exact source identity checked in all supported lanes; maximum discrepancy 4.5970e-16.

| Panel | Surface/distance | Matched contexts | Races early/late | Fixed vs median % (equal) | Fixed vs winner % (equal) | Gap change x100 log (equal) | Fixed vs median % (baseline race weight) |
|---|---|---:|---:|---:|---:|---:|---:|
| primary/all | turf/short | 16 | 594/555 | -1.413 | -1.196 | -0.220 | -1.305 |
| primary/all | turf/middle | 9 | 239/241 | -0.591 | -0.558 | -0.034 | -0.549 |
| primary/all | turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| primary/all | dirt/short | 15 | 645/585 | -1.152 | -0.928 | -0.227 | -1.263 |
| primary/all | dirt/middle | 28 | 1241/1165 | -0.542 | -0.445 | -0.097 | -0.631 |
| primary/all | dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| primary/class_matched | turf/short | 3 | 84/70 | -0.994 | -0.746 | -0.250 | -1.029 |
| primary/class_matched | turf/middle | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| primary/class_matched | turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| primary/class_matched | dirt/short | 3 | 78/82 | -1.530 | -1.150 | -0.385 | -1.552 |
| primary/class_matched | dirt/middle | 6 | 215/160 | -0.655 | -0.582 | -0.074 | -0.675 |
| primary/class_matched | dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| primary/age3 | turf/short | 2 | 59/50 | -1.106 | -0.805 | -0.304 | -1.116 |
| primary/age3 | turf/middle | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| primary/age3 | turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| primary/age3 | dirt/short | 3 | 112/99 | -1.547 | -1.151 | -0.401 | -1.534 |
| primary/age3 | dirt/middle | 9 | 255/247 | -1.045 | -1.003 | -0.042 | -1.063 |
| primary/age3 | dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| early/all | turf/short | 4 | 139/138 | -1.836 | -1.834 | -0.002 | -1.860 |
| early/all | turf/middle | 8 | 296/203 | -0.481 | -0.409 | -0.071 | -0.270 |
| early/all | turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| early/all | dirt/short | 13 | 325/434 | -0.584 | -0.637 | 0.053 | -0.620 |
| early/all | dirt/middle | 17 | 556/550 | 0.146 | 0.116 | 0.030 | 0.138 |
| early/all | dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| early/class_matched | turf/short | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| early/class_matched | turf/middle | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| early/class_matched | turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| early/class_matched | dirt/short | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| early/class_matched | dirt/middle | 1 | 24/57 | -0.250 | -0.361 | 0.111 | -0.250 |
| early/class_matched | dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| long/all | turf/short | 2 | 87/74 | -3.223 | -3.058 | -0.170 | -3.233 |
| long/all | turf/middle | 3 | 85/70 | -2.335 | -2.191 | -0.147 | -2.449 |
| long/all | turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| long/all | dirt/short | 1 | 22/63 | -2.134 | -1.463 | -0.684 | -2.134 |
| long/all | dirt/middle | 11 | 302/360 | 0.093 | 0.110 | -0.017 | 0.055 |
| long/all | dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | turf/short | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | turf/middle | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | dirt/short | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | dirt/middle | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |

Primary four supported strata exhibit negative fixed-speed benchmark change for both weights. Earlier dirt/middle and longest dirt/middle instead show improvement against the median. Earlier dirt/short winner gap increases. Long-distance support is absent. No confidence interval, temporal monotonicity, or independent ecological confirmation; all windows and sensitivities overlap or have restricted support. The primary window covers about 16–17% of eligible races. The derived benchmark changes are algebraically determined by existing aggregate speed changes and add no independent evidence. Machine-readable full rows are in the accompanying receipt.

## Freeze before inspecting race-level distributions

H1: historical benchmark displacement. Keep PR142 exact source hash, eligibility gates, years, context keys, modes and strata, all common-support gates (>=20 classified races, >=3 years per period/context), and both weights. Replay the original PR142 aggregate receipt including context counts and means before evaluating any new statistic. No new support rescue or model tuning.

Primary metric: for each matched context, define the early-period 90th percentile of race-winner log speeds using the inverse empirical CDF (order statistic, no interpolation). Compute the mid-CDF percentile at that fixed threshold in the early and late winner distributions. Report late minus early percentile in percentage points, with early and late absolute percentiles and the opposite direction (late threshold evaluated on early sample) as sensitivity. Define mid-CDF = (number below + 0.5 * number equal)/n to handle timing ties. Equal context averaging primary; early race-count weights sensitivity. Also report q90 log-speed threshold shift. Secondary: q50 and race median distributions, all preexisting era/class/age strata. Do not pool contexts into a global rank. This tests whether an early fast winning performance becomes less exceptional among later winning performances, not the percentile of individual horses. Individual classified-start or horse-equal percentile transport requires separately validated within-race records, repeated-horse weighting and age/class support. No runner-level claim from race summaries.

H2: relative selection. On the original fixed candidate census (PR143/157), compare measured absolute and relative speed on exactly the same support against observed offspring entry/count. Use prior performance only, blocked birth-cohort evaluation, report both directions and nonappearance limitations; do not treat observed racing offspring as reproductive fitness. Existing results motivate, not establish a relative-speed mechanism.

H3: arms-race feedback. A rising benchmark is necessary for a specific escalation narrative but insufficient for reciprocal adaptation. Independent common improvements in tracks, training, timing and composition can reproduce it. Compare a common-era/context trend model without competitor-induced response to a lagged, independently estimated opponent-quality model with own prior ability, trainer, exposure composition, age, race class, birth cohort and within-race exclusion of the focal horse and its own family. Use strictly prior, non-overlapping periods and prospective or truly held-out cohorts; define response and counter-response at the family level and test temporal ordering and falsification by common shocks/assignment selection. Without verified pedigree, genetic merit, reproductive denominator, and credible identification, label only descriptive opponent-associated change. Do not interpret residuals as genetic neutrality or race rankings as fitness. No causal feedback test is executed here.

## Literature and scope

Dawkins & Krebs (1979), Arms races between and within species, https://doi.org/10.1098/rspb.1979.0081; Sharman & Wilson (2023), Genetic improvement of speed across distance categories in thoroughbred racehorses in Great Britain, https://doi.org/10.1038/s41437-023-00623-8. Existing evidence of speed improvement does not establish the reciprocal competition mechanism in these Japanese archives. Red Queen-like benchmark motion is an interpretive analogy, not measured coevolution. No main merge, new raw acquisition, manuscript claim promotion, or rights clearance.
