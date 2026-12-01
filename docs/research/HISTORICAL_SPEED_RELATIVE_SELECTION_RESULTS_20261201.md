# Historical realized speed versus competitive separation — descriptive results

2026-12-01 JST. [Frozen design](HISTORICAL_SPEED_RELATIVE_SELECTION_PROTOCOL_20261201.md), [encoding correction](HISTORICAL_SPEED_SOURCE_ENCODING_AUDIT_20261201.md), [successful run](https://github.com/zuizui0223/keiba/actions/runs/46582966554), [aggregate receipt](../evidence/historical-speed-relative-selection-20261201.json). Source hashes fixed. Original 1,626,811 records. Cross-tab confirms all 33,309 nonempty secondary surfaces occur in obstacle races; 1,572,791 blank obstacle flag records have valid primary surface and empty secondary surface; no within-race mixed obstacle flags. Classified 1986–2020 flat scope: 1,533,969 runner records, 115,150 races; valid time fraction 0.999998; 111,627 eligible races after complete-classified-rank, context, time and monotonicity gates. Do not equate retained classified finishers with all entrants.

## Primary: 2001–05 versus 2016–20
Equal matched context weights; winner/median change in geometric mean speed (%); gap and IQR change on 100×log scale (not percent change of the gap). Exact winner log change = median log change + gap change. 

| Surface/distance | Contexts | Races early/late | Winner % | Median % | Gap log×100 | IQR log×100 |
|---|---:|---:|---:|---:|---:|---:|
| turf/short | 16 | 594/555 | 1.211 | 1.434 | -0.220 | -0.121 |
| turf/middle | 9 | 239/241 | 0.561 | 0.595 | -0.034 | 0.004 |
| turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| dirt/short | 15 | 645/585 | 0.936 | 1.166 | -0.227 | -0.097 |
| dirt/middle | 28 | 1241/1165 | 0.447 | 0.545 | -0.097 | 0.009 |
| dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |

All four supported cells show positive median and winner changes, negative gap change; both weighting schemes preserve these signs. 68 contexts, 2,719/2,546 races versus 16,066/16,167 eligible races across all six strata in these windows. Thus common support is restricted (about 17%/16%). No long-distance context meets the frozen threshold. Within-field IQR decreases in both short-distance strata, but slightly increases in both middle-distance strata under equal context weights; not universal distribution compression.

## Sensitivity: same source class label and all classified finishers aged 3
Class label is not a verified equal racing level over time; these are selected subsets, not an independent replication.

| Surface/distance, class-matched | Contexts | Races early/late | Winner % | Median % | Gap log×100 | IQR log×100 |
|---|---:|---:|---:|---:|---:|---:|
| turf/short | 3 | 84/70 | 0.752 | 1.004 | -0.250 | -0.177 |
| turf/middle | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| dirt/short | 3 | 78/82 | 1.164 | 1.554 | -0.385 | -0.207 |
| dirt/middle | 6 | 215/160 | 0.585 | 0.659 | -0.074 | 0.021 |
| dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |

| Surface/distance, age 3 | Contexts | Races early/late | Winner % | Median % | Gap log×100 | IQR log×100 |
|---|---:|---:|---:|---:|---:|---:|
| turf/short | 2 | 59/50 | 0.811 | 1.118 | -0.304 | -0.238 |
| turf/middle | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| dirt/short | 3 | 112/99 | 1.164 | 1.571 | -0.401 | -0.234 |
| dirt/middle | 9 | 255/247 | 1.014 | 1.056 | -0.042 | 0.083 |
| dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |

All three supported class-matched and all three supported age-3 cells show positive winner/median change and negative gap change under both weights. They are sparse (3/3/6 and 2/3/9 contexts). No inference from overlapping comparisons.

## Earlier and longest windows
| Surface/distance, 1986–90 vs 1996–2000 | Contexts | Races early/late | Winner % | Median % | Gap log×100 | IQR log×100 |
|---|---:|---:|---:|---:|---:|---:|---:|
| turf/short | 4 | 139/138 | 1.868 | 1.870 | -0.002 | -0.145 |
| turf/middle | 8 | 296/203 | 0.411 | 0.483 | -0.071 | -0.049 |
| turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| dirt/short | 13 | 325/434 | 0.641 | 0.588 | 0.053 | 0.100 |
| dirt/middle | 17 | 556/550 | -0.116 | -0.146 | 0.030 | 0.068 |
| dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |

| Surface/distance, 1986–90 vs 2016–20 | Contexts | Races early/late | Winner % | Median % | Gap log×100 | IQR log×100 |
|---|---:|---:|---:|---:|---:|---:|---:|
| turf/short | 2 | 87/74 | 3.155 | 3.330 | -0.170 | 0.024 |
| turf/middle | 3 | 85/70 | 2.240 | 2.391 | -0.147 | -0.120 |
| turf/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| dirt/short | 1 | 22/63 | 1.484 | 2.181 | -0.684 | -0.478 |
| dirt/middle | 11 | 302/360 | -0.110 | -0.093 | -0.017 | 0.121 |
| dirt/long | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |

Early dirt/middle speed decreases and gap increases; early dirt/short gap increases despite speed gains. Long-window dirt/middle speed decreases. Long-window turf/short +3.155% winner and +3.330% median are based on only two contexts, not the national trend. Preserve all unsupported and negative cells; class-matched longest window entirely HOLD. No formal confidence intervals or universal time trajectory. 

## Manuscript interpretation
Absolute realized performance and winner advantage may change differently over historical time. This adds a descriptive long-timescale axis to the information-value and competitive-assessment paper, but is not evidence for a genetic selection response or feedback from public evaluation to reproduction. Compare Sharman & Wilson (2015, 2023) and distinguish realized speed from pedigree-based genetic trends; the existence of historical speed gains is not novel. Next freeze a broader common-support sensitivity (e.g., season/field size handling, leave-one-context and period-specific race-class crosswalk; report selection and all signs) before looking at new estimates. To test selection, audit direct-parent ID namespace and names, fixed birth/age cohorts, pre-parent performance and equal follow-up observed offspring representation. Observed classified racing offspring count is not actual fertility, genetic fitness or a selection gradient without verified reproductive records. Keep causal evolution, independent confirmation and time-resolved public information feedback on HOLD.

Source rights unresolved; no raw or per-race/runner outputs. PR141/142 remain unmerged. No prospective forecasts or wagering claims.
