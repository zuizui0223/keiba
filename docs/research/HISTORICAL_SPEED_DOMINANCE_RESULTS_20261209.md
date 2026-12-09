# Threshold-free historical competitive benchmark contrast: results

2026-12-09 JST. [Frozen protocol](HISTORICAL_SPEED_DOMINANCE_PROTOCOL_20261209.md); [successful run](https://github.com/zuizui0223/keiba/actions/runs/48306489205); [complete receipt](../evidence/historical-speed-dominance-20261209.json). Both original analyses (PR142, PR167) replayed all 42 entries before new statistics; three self-test suites passed. No source change or support expansion. Full job stdout parsed; artifact metadata and upload-log digest agree. ZIP bytes not independently extracted.

## Primary comparison
Within each common context, D is the empirical probability that a later race-winning speed exceeds an earlier one, with ties counted half. Equal-context average primary; early-race-count weights and occupied-year-balanced D are separate sensitivities. All 25 combinations deleting one early and one late calendar year keep the original context set and weights. The range is descriptive, not a confidence interval. Pair counts are computational comparisons, not independent observations or individual race winning probabilities.

| Category | Contexts | Early / late races | Winner D | Equal-year D | Deletion min–max | Median D | Winner-positive contexts |
|---|---:|---:|---:|---:|---:|---:|---:|
| turf/short | 16 | 594 / 555 | 0.741565 | 0.755268 | 0.713645–0.770402 | 0.744977 | 16/16 |
| turf/middle | 9 | 239 / 241 | 0.620343 | 0.607082 | 0.591837–0.672155 | 0.625567 | 7/9 |
| dirt/short | 15 | 645 / 585 | 0.685924 | 0.699256 | 0.665901–0.715386 | 0.691594 | 13/15 |
| dirt/middle | 28 | 1241 / 1165 | 0.582121 | 0.563312 | 0.568479–0.595690 | 0.593163 | 18/28 |

The primary 68 contexts contain 2,719 / 2,546 races and 112,098 cross-period pairs. Winner D exceeds 0.5 in 54/68 contexts, median D in 58/68. All four supported primary category averages exceed 0.5 for winner and median, both frozen weights, occupied-year balancing, and all 25 paired-year deletions. No support for long-distance categories. Not first-order stochastic dominance or evidence for universal acceleration. D=0.5 is pairwise balance, not proof that two distributions are identical. Earlier q90 in-sample estimation is not part of D; under independent identically distributed draws the expected tie-adjusted D is 0.5 even at finite sample sizes. Time and horse dependence remain unmodeled.

## All frozen lanes
Entries are D (minimum–maximum across paired year deletions; number of deletions above .5). Early=1986–90 vs 1996–2000; long=1986–90 vs 2016–20; primary=2001–05 vs 2016–20. All 42 entries retained; 19 supported, 23 HOLD. Full receipt also preserves strict/tie rates, year-balanced estimates, direction counts and every deletion.

| Panel | Category | Contexts | Winner equal | Winner early-count | Median equal | Median early-count |
|---|---|---:|---|---|---|---|
| primary/all | turf/short | 16 | 0.741565 (0.713645–0.770402; 25/25) | 0.727670 (0.698197–0.757372; 25/25) | 0.744977 (0.719925–0.773272; 25/25) | 0.732178 (0.704512–0.758668; 25/25) |
| primary/all | turf/middle | 9 | 0.620343 (0.591837–0.672155; 25/25) | 0.611091 (0.582096–0.659361; 25/25) | 0.625567 (0.597520–0.671247; 25/25) | 0.616921 (0.589290–0.660250; 25/25) |
| primary/all | turf/long | 0 | HOLD | HOLD | HOLD | HOLD |
| primary/all | dirt/short | 15 | 0.685924 (0.665901–0.715386; 25/25) | 0.701606 (0.681689–0.725208; 25/25) | 0.691594 (0.677218–0.709940; 25/25) | 0.706822 (0.692026–0.723113; 25/25) |
| primary/all | dirt/middle | 28 | 0.582121 (0.568479–0.595690; 25/25) | 0.601919 (0.586928–0.613882; 25/25) | 0.593163 (0.578741–0.607874; 25/25) | 0.612651 (0.598211–0.626373; 25/25) |
| primary/all | dirt/long | 0 | HOLD | HOLD | HOLD | HOLD |
| primary/class_matched | turf/short | 3 | 0.716159 (0.648076–0.801294; 25/25) | 0.727041 (0.650446–0.807419; 25/25) | 0.764382 (0.719158–0.811106; 25/25) | 0.774259 (0.719304–0.819178; 25/25) |
| primary/class_matched | turf/middle | 0 | HOLD | HOLD | HOLD | HOLD |
| primary/class_matched | turf/long | 0 | HOLD | HOLD | HOLD | HOLD |
| primary/class_matched | dirt/short | 3 | 0.822020 (0.745111–0.855272; 25/25) | 0.831165 (0.760961–0.861278; 25/25) | 0.926929 (0.889530–0.947421; 25/25) | 0.930197 (0.895989–0.948611; 25/25) |
| primary/class_matched | dirt/middle | 6 | 0.668745 (0.611015–0.710970; 25/25) | 0.667926 (0.603587–0.707314; 25/25) | 0.708880 (0.650082–0.754691; 25/25) | 0.724418 (0.664281–0.764903; 25/25) |
| primary/class_matched | dirt/long | 0 | HOLD | HOLD | HOLD | HOLD |
| primary/age3 | turf/short | 2 | 0.711555 (0.636420–0.850436; 25/25) | 0.713660 (0.638777–0.850830; 25/25) | 0.760838 (0.691474–0.859528; 25/25) | 0.763143 (0.694187–0.860518; 25/25) |
| primary/age3 | turf/middle | 0 | HOLD | HOLD | HOLD | HOLD |
| primary/age3 | turf/long | 0 | HOLD | HOLD | HOLD | HOLD |
| primary/age3 | dirt/short | 3 | 0.798568 (0.741561–0.829307; 25/25) | 0.791232 (0.731496–0.822383; 25/25) | 0.879176 (0.845175–0.906866; 25/25) | 0.873742 (0.838494–0.903547; 25/25) |
| primary/age3 | dirt/middle | 9 | 0.772460 (0.746121–0.801153; 25/25) | 0.776117 (0.750954–0.807241; 25/25) | 0.766232 (0.749450–0.786750; 25/25) | 0.773726 (0.758468–0.795493; 25/25) |
| primary/age3 | dirt/long | 0 | HOLD | HOLD | HOLD | HOLD |
| early/all | turf/short | 4 | 0.834405 (0.802806–0.869372; 25/25) | 0.840851 (0.808469–0.869944; 25/25) | 0.778544 (0.741705–0.821449; 25/25) | 0.789731 (0.751510–0.825494; 25/25) |
| early/all | turf/middle | 8 | 0.609386 (0.570650–0.640596; 25/25) | 0.565076 (0.507200–0.623125; 25/25) | 0.612813 (0.571925–0.641983; 25/25) | 0.569143 (0.511101–0.619684; 25/25) |
| early/all | turf/long | 0 | HOLD | HOLD | HOLD | HOLD |
| early/all | dirt/short | 13 | 0.626588 (0.583523–0.666394; 25/25) | 0.629843 (0.591394–0.665787; 25/25) | 0.604667 (0.569153–0.625631; 25/25) | 0.609990 (0.578048–0.630465; 25/25) |
| early/all | dirt/middle | 17 | 0.478172 (0.452388–0.499307; 0/25) | 0.482081 (0.450920–0.502693; 3/25) | 0.482279 (0.451232–0.507113; 2/25) | 0.487309 (0.455621–0.512682; 6/25) |
| early/all | dirt/long | 0 | HOLD | HOLD | HOLD | HOLD |
| early/class_matched | turf/short | 0 | HOLD | HOLD | HOLD | HOLD |
| early/class_matched | turf/middle | 0 | HOLD | HOLD | HOLD | HOLD |
| early/class_matched | turf/long | 0 | HOLD | HOLD | HOLD | HOLD |
| early/class_matched | dirt/short | 0 | HOLD | HOLD | HOLD | HOLD |
| early/class_matched | dirt/middle | 1 | 0.618421 (0.511364–0.807692; 25/25) | 0.618421 (0.511364–0.807692; 25/25) | 0.566886 (0.423445–0.807692; 18/25) | 0.566886 (0.423445–0.807692; 18/25) |
| early/class_matched | dirt/long | 0 | HOLD | HOLD | HOLD | HOLD |
| long/all | turf/short | 2 | 0.955555 (0.929679–0.983108; 25/25) | 0.955486 (0.929291–0.983691; 25/25) | 0.930988 (0.899676–0.968468; 25/25) | 0.930956 (0.899309–0.969439; 25/25) |
| long/all | turf/middle | 3 | 0.862610 (0.845492–0.882237; 25/25) | 0.871260 (0.853009–0.886756; 25/25) | 0.866872 (0.849093–0.883412; 25/25) | 0.876754 (0.858933–0.889745; 25/25) |
| long/all | turf/long | 0 | HOLD | HOLD | HOLD | HOLD |
| long/all | dirt/short | 1 | 0.831169 (0.777778–0.868650; 25/25) | 0.831169 (0.777778–0.868650; 25/25) | 0.884199 (0.872327–0.898669; 25/25) | 0.884199 (0.872327–0.898669; 25/25) |
| long/all | dirt/middle | 11 | 0.480958 (0.442233–0.500041; 1/25) | 0.488849 (0.450722–0.505946; 6/25) | 0.488787 (0.441731–0.513109; 7/25) | 0.496928 (0.450176–0.521349; 13/25) |
| long/all | dirt/long | 0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | turf/short | 0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | turf/middle | 0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | turf/long | 0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | dirt/short | 0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | dirt/middle | 0 | HOLD | HOLD | HOLD | HOLD |
| long/class_matched | dirt/long | 0 | HOLD | HOLD | HOLD | HOLD |

Earlier and long-history dirt-middle are exceptions: winner D=.478172 and .480958; median D=.482279 and .488787. Earlier winner equal-context deletion values all below .5; long-history winner 1/25 above .5. This is consistent with the original mean-speed and q50 discordance, even though early q90 forward displacement was negative. It rules out the claim that all periods and contexts shifted uniformly toward higher speed. Long-history turf short D=.955555 has only two contexts, not a national trend. Earlier class-matched dirt-middle uses one context; median deletion range crosses .5. Primary class/age sensitivity is restricted and does not restore generalizability.

## Interpretation and decision
H1 is strengthened descriptively: threshold-free superiority and year deletion are consistent with benchmark displacement in the primary matched categories, without requiring a selected early upper quantile. This is a same-source secondary robustness check, not independent replication, randomization, causal inference, or formal significance. The shared sample covers only about 16–17% of eligible races; labels do not control all management and field changes. No inference of intrinsic physiological or genetic gain, individual rank, registered fitness or reciprocal adaptation. H2 is a separate modest female observed-entry association; both H3 audits remain HOLD. Stop historical threshold variants as specified. Preserve primary family placement, existing figures and submission/rights gates. No main merge.
