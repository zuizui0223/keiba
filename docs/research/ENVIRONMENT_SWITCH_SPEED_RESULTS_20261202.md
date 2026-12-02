# Absolute and relative speed in matched consecutive environmental switches

2026-12-02 JST. [Frozen protocol](ENVIRONMENT_SWITCH_SPEED_PROTOCOL_20261202.md), [successful run](https://github.com/zuizui0223/keiba/actions/runs/46817231079), [aggregate receipt](../evidence/environment-switch-speed-20261202.json). PR148 source/parent/child join parity and synthetic leave-one-out median/adjacency/additive-identity oracles passed. No source hashes or outcome-dependent gates changed.

## Coverage
2010–20 historical source: 504,756 valid starts in 35,439 races. Original JRA 505,459 classified starts; 505,458 eligible age-range rows, 504,600 event/runner matches, 488,259 identity/rank agreements (zero post-identity rank disagreement), 488,255 field-count/minimum-size and control gates passed. 55,748 adjacent pairs with base controls. Pair counts are not independent sample sizes; endpoints share horses and races. Further axis-specific controls and first eligible pair per horse per contrast applied.

## All primary comparison cells
Values are 100 times order-balanced log-speed changes, or 100 times normalized-rank-score change for rank. This is an exact additive decomposition on the log scale, not exactly percentage changes in speed. Each row has its own common support. All HOLD cells remain below; era/course sensitivities and both order-specific estimates are in the receipt.

| Axis | Surface/A/B | Horses | Forward/reverse | Absolute | Other-finisher median | Relative | Rank score |
|---|---|---:|---:|---:|---:|---:|---:|
| going | turf/良/稍重 | 436 | 212/224 | -0.76382 | -0.77786 | 0.01404 | -0.94578 |
| going | turf/良/重 | 76 | 43/33 | HOLD | HOLD | HOLD | HOLD |
| going | turf/良/不良 | 5 | 1/4 | HOLD | HOLD | HOLD | HOLD |
| going | dirt/良/稍重 | 1195 | 666/529 | 0.27705 | 0.30743 | -0.03037 | -1.11495 |
| going | dirt/良/重 | 749 | 420/329 | 1.00589 | 1.12107 | -0.11518 | -1.31816 |
| going | dirt/良/不良 | 246 | 113/133 | 1.73901 | 1.73596 | 0.00306 | 0.53186 |
| weather | turf/晴/雨 | 85 | 41/44 | HOLD | HOLD | HOLD | HOLD |
| weather | turf/晴/曇 | 1189 | 657/532 | -0.16676 | -0.20585 | 0.03909 | 2.06510 |
| weather | turf/曇/雨 | 41 | 24/17 | HOLD | HOLD | HOLD | HOLD |
| weather | dirt/晴/雨 | 120 | 49/71 | 0.06961 | 0.16747 | -0.09786 | 2.74176 |
| weather | dirt/晴/曇 | 1606 | 840/766 | -0.05390 | -0.01958 | -0.03432 | -0.79782 |
| weather | dirt/曇/雨 | 53 | 30/23 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中京/中山 | 27 | 9/18 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中京/京都 | 52 | 16/36 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中京/函館 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中京/小倉 | 110 | 81/29 | 1.43113 | 1.29938 | 0.13175 | 7.18840 |
| course | turf/中京/新潟 | 23 | 19/4 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中京/札幌 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中京/東京 | 11 | 4/7 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中京/福島 | 62 | 32/30 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中京/阪神 | 65 | 32/33 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中山/京都 | 39 | 26/13 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中山/函館 | 2 | 1/1 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中山/小倉 | 10 | 5/5 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中山/新潟 | 74 | 16/58 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中山/札幌 | 13 | 0/13 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中山/東京 | 208 | 123/85 | 0.57286 | 0.59249 | -0.01963 | -4.45422 |
| course | turf/中山/福島 | 43 | 24/19 | HOLD | HOLD | HOLD | HOLD |
| course | turf/中山/阪神 | 23 | 12/11 | HOLD | HOLD | HOLD | HOLD |
| course | turf/京都/函館 | 8 | 8/0 | HOLD | HOLD | HOLD | HOLD |
| course | turf/京都/小倉 | 37 | 25/12 | HOLD | HOLD | HOLD | HOLD |
| course | turf/京都/新潟 | 23 | 6/17 | HOLD | HOLD | HOLD | HOLD |
| course | turf/京都/札幌 | 5 | 0/5 | HOLD | HOLD | HOLD | HOLD |
| course | turf/京都/東京 | 22 | 12/10 | HOLD | HOLD | HOLD | HOLD |
| course | turf/京都/福島 | 9 | 0/9 | HOLD | HOLD | HOLD | HOLD |
| course | turf/京都/阪神 | 259 | 136/123 | -0.38471 | -0.27964 | -0.10507 | -2.70725 |
| course | turf/函館/小倉 | 2 | 2/0 | HOLD | HOLD | HOLD | HOLD |
| course | turf/函館/新潟 | 8 | 3/5 | HOLD | HOLD | HOLD | HOLD |
| course | turf/函館/札幌 | 102 | 102/0 | HOLD | HOLD | HOLD | HOLD |
| course | turf/函館/東京 | 5 | 0/5 | HOLD | HOLD | HOLD | HOLD |
| course | turf/函館/福島 | 8 | 0/8 | HOLD | HOLD | HOLD | HOLD |
| course | turf/函館/阪神 | 6 | 1/5 | HOLD | HOLD | HOLD | HOLD |
| course | turf/小倉/新潟 | 27 | 25/2 | HOLD | HOLD | HOLD | HOLD |
| course | turf/小倉/札幌 | 1 | 0/1 | HOLD | HOLD | HOLD | HOLD |
| course | turf/小倉/東京 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | turf/小倉/福島 | 50 | 41/9 | HOLD | HOLD | HOLD | HOLD |
| course | turf/小倉/阪神 | 113 | 89/24 | -0.92536 | -0.82730 | -0.09806 | -6.48585 |
| course | turf/新潟/札幌 | 6 | 2/4 | HOLD | HOLD | HOLD | HOLD |
| course | turf/新潟/東京 | 54 | 38/16 | HOLD | HOLD | HOLD | HOLD |
| course | turf/新潟/福島 | 145 | 39/106 | -0.30287 | -0.40364 | 0.10076 | 0.39152 |
| course | turf/新潟/阪神 | 16 | 3/13 | HOLD | HOLD | HOLD | HOLD |
| course | turf/札幌/東京 | 8 | 8/0 | HOLD | HOLD | HOLD | HOLD |
| course | turf/札幌/福島 | 16 | 13/3 | HOLD | HOLD | HOLD | HOLD |
| course | turf/札幌/阪神 | 4 | 1/3 | HOLD | HOLD | HOLD | HOLD |
| course | turf/東京/福島 | 22 | 16/6 | HOLD | HOLD | HOLD | HOLD |
| course | turf/東京/阪神 | 37 | 13/24 | HOLD | HOLD | HOLD | HOLD |
| course | turf/福島/阪神 | 6 | 1/5 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中京/中山 | 25 | 17/8 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中京/京都 | 64 | 14/50 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中京/函館 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中京/小倉 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中京/新潟 | 4 | 3/1 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中京/札幌 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中京/東京 | 25 | 9/16 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中京/福島 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中京/阪神 | 103 | 37/66 | 0.55153 | 0.35856 | 0.19296 | 5.16861 |
| course | dirt/中山/京都 | 16 | 8/8 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中山/函館 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中山/小倉 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中山/新潟 | 98 | 25/73 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中山/札幌 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中山/東京 | 6 | 3/3 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中山/福島 | 1 | 1/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/中山/阪神 | 17 | 14/3 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/京都/函館 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/京都/小倉 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/京都/新潟 | 22 | 12/10 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/京都/札幌 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/京都/東京 | 6 | 4/2 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/京都/福島 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/京都/阪神 | 426 | 203/223 | -0.24971 | -0.25595 | 0.00624 | -0.43893 |
| course | dirt/函館/小倉 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/函館/新潟 | 1 | 0/1 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/函館/札幌 | 127 | 127/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/函館/東京 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/函館/福島 | 2 | 0/2 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/函館/阪神 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/小倉/新潟 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/小倉/札幌 | 1 | 0/1 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/小倉/東京 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/小倉/福島 | 6 | 5/1 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/小倉/阪神 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/新潟/札幌 | 2 | 2/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/新潟/東京 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/新潟/福島 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/新潟/阪神 | 10 | 6/4 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/札幌/東京 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/札幌/福島 | 6 | 5/1 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/札幌/阪神 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/東京/福島 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/東京/阪神 | 12 | 9/3 | HOLD | HOLD | HOLD | HOLD |
| course | dirt/福島/阪神 | 0 | 0/0 | HOLD | HOLD | HOLD | HOLD |

Going: four of six primary cells meet the fixed gate: turf good→slightly heavy, dirt good→slightly heavy/heavy/bad. Absolute change -0.7638,+0.2771,+1.0059,+1.7390 log-percent respectively; other-finisher median -0.7779,+0.3074,+1.1211,+1.7360; residual relative +.0140,-.0304,-.1152,+.0031. Absolute signs agree in all three eras for each supported primary contrast. Both order-specific absolute signs agree within these four contrasts; relative and rank responses frequently reverse with switch order, underscoring temporal/assignment confounding. No confidence interval, equivalence test or causal surface effect. Turf heavy/bad HOLD, not zero effect. 
Weather conditional on same recorded going: three supported cells, turf clear→cloudy, dirt clear→rain and clear→cloudy. Clear→rain on turf and cloudy→rain both surfaces HOLD. Weather absolute/relative estimates smaller and more order-sensitive; no claim of universal weather direction. Venue: seven of 90 cells supported; some order/era signs disagree. No ranking of courses, no causal course effects.
Rider support: dirt 2,316 pairs from 2,090 horses, 1,653 unordered rider pairs; turf 1,689 pairs from 1,553 horses, 1,260 unordered rider pairs. No rider pair meets 100-horse support. No individual rider effects estimated.

## Interpretation
The observed change in focal log speed decomposes exactly into change in the other classified finishers' median log speed and change in focal speed relative to that median. For these matched going comparisons, shared-field changes dominate the order-balanced mean. They do not demonstrate invariant individual relative responses or absence of compatibility. Changing opponents, pace, conditions not captured by class labels, nonrandom assignments and temporal state can contribute to both components. This connects the historical absolute-versus-relative performance distinction (PR142) to repeated within-horse environmental comparisons, without treating observational switches as randomized experiments. 
Next: test whether horse×context and horse×rider terms improve strictly held-out absolute and relative outcomes on common support, with other-finisher median as a separate modeled target and fixed linear-estimator decomposition. Retain prior negative relative-rank transfer (PR144); no neutral genetic interpretation of residuals. No raw export, actual race forecasting, wagering or main merge.
