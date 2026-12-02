# Same-support model-loss overlap arithmetic
2026-12-02 JST. Derived from [PR157 aggregate receipt](../evidence/lineage-speed-class-transfer-20261202.json), blob 9a514c4ceed266675aa44429990641c91bd1c1f8; no additional data or fitted models. Let L0, LQ, LG, LQG be held-out mean log loss for the fixed common-support baseline, baseline plus archived assessment, baseline with source sire offset, and both. Define Q=L0-LQ, G=L0-LG, B=L0-LQG. O=Q+G-B=(L0-LQ)-(LG-LQG)=(L0-LG)-(LQ-LQG). Positive O means the increments overlap arithmetically for these fitted models. This is not Shannon mutual information, a causal decomposition, an estimate of information use, or the share of real reproductive selection caused by pedigree. The offset models are sequential fixed-estimator fits rather than a fully joint likelihood fit. Uncertainty for O is unavailable from aggregate losses alone. Report all female full/partial and split/penalty sensitivities, male pooled HOLD inherited from PR157.

| Coverage | Split | Baseline | Group penalty | Test N | Q alone | G alone | Both | Q after G | G after Q | O |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| full | leave_one_cohort | R | 2 | 3330 | 0.020139 | 0.044410 | 0.047162 | 0.002752 | 0.027023 | 0.017387 |
| full | leave_one_cohort | RSC | 2 | 3330 | 0.020977 | 0.044496 | 0.048077 | 0.003580 | 0.027100 | 0.017396 |
| full | leave_one_cohort | R | 10 | 3330 | 0.020139 | 0.036341 | 0.043145 | 0.006804 | 0.023006 | 0.013335 |
| full | leave_one_cohort | RSC | 10 | 3330 | 0.020977 | 0.036288 | 0.043856 | 0.007569 | 0.022880 | 0.013408 |
| full | earlier_cohort_only | R | 2 | 2079 | 0.020165 | 0.044354 | 0.049218 | 0.004865 | 0.029054 | 0.015300 |
| full | earlier_cohort_only | RSC | 2 | 2079 | 0.020802 | 0.043043 | 0.048740 | 0.005697 | 0.027937 | 0.015105 |
| full | earlier_cohort_only | R | 10 | 2079 | 0.020165 | 0.034534 | 0.043377 | 0.008843 | 0.023212 | 0.011322 |
| full | earlier_cohort_only | RSC | 10 | 2079 | 0.020802 | 0.033691 | 0.043233 | 0.009541 | 0.022430 | 0.011261 |
| partial80 | leave_one_cohort | R | 2 | 3484 | 0.018960 | 0.042588 | 0.044808 | 0.002220 | 0.025847 | 0.016740 |
| partial80 | leave_one_cohort | RSC | 2 | 3484 | 0.019790 | 0.042956 | 0.045926 | 0.002970 | 0.026136 | 0.016820 |
| partial80 | leave_one_cohort | R | 10 | 3484 | 0.018960 | 0.035532 | 0.041550 | 0.006018 | 0.022589 | 0.012943 |
| partial80 | leave_one_cohort | RSC | 10 | 3484 | 0.019790 | 0.035636 | 0.042357 | 0.006721 | 0.022567 | 0.013069 |
| partial80 | earlier_cohort_only | R | 2 | 2135 | 0.019469 | 0.044205 | 0.048658 | 0.004453 | 0.029189 | 0.015016 |
| partial80 | earlier_cohort_only | RSC | 2 | 2135 | 0.020048 | 0.043496 | 0.048512 | 0.005016 | 0.028463 | 0.015033 |
| partial80 | earlier_cohort_only | R | 10 | 2135 | 0.019469 | 0.034638 | 0.042932 | 0.008294 | 0.023463 | 0.011175 |
| partial80 | earlier_cohort_only | RSC | 10 | 2135 | 0.020048 | 0.034160 | 0.042922 | 0.008763 | 0.022874 | 0.011285 |

Primary full RSC/2 lane: Q=0.020977, G=0.044496, B=0.048077, O=0.017396. O/Q=82.93%; this percentage only describes loss reduction for these specific fitted models, not a measured amount of pedigree content. RQSC and RSC support identical by PR157 construction. The phase-specific PR158 test remains necessary to assess whether this descriptive overlap changes with observed experience. No main merge, new raw acquisition or publication clearance.
