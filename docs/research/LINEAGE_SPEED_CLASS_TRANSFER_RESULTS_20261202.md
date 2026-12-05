# Same-support sire-group entry transfer after context-adjusted speed and class shift

2026-12-02 JST. [Protocol](LINEAGE_SPEED_CLASS_TRANSFER_PROTOCOL_20261202.md); [successful run](https://github.com/zuizui0223/keiba/actions/runs/46855674856); [receipt](../evidence/lineage-speed-class-transfer-20261202.json). All PR143/145/146/151/152 replay gates and original/nested baseline oracles passed. No new external records.

| Coverage | Candidate role | Split | Baseline/offset penalty | Supported test | Positive | Baseline log loss | Sire-group gain | Conditional sire-cluster 95% | Brier gain |
|---|---|---|---|---:|---:|---:|---:|---|---:|
| full | male | leave_one_cohort | R/2 | HOLD 2/3 | — | — | — | — | — |
| full | male | leave_one_cohort | R/10 | HOLD 2/3 | — | — | — | — | — |
| full | male | leave_one_cohort | RQ/2 | HOLD 2/3 | — | — | — | — | — |
| full | male | leave_one_cohort | RQ/10 | HOLD 2/3 | — | — | — | — | — |
| full | male | leave_one_cohort | RSC/2 | HOLD 2/3 | — | — | — | — | — |
| full | male | leave_one_cohort | RSC/10 | HOLD 2/3 | — | — | — | — | — |
| full | male | leave_one_cohort | RQSC/2 | HOLD 2/3 | — | — | — | — | — |
| full | male | leave_one_cohort | RQSC/10 | HOLD 2/3 | — | — | — | — | — |
| full | male | earlier_cohort_only | R/2 | HOLD 1/2 | — | — | — | — | — |
| full | male | earlier_cohort_only | R/10 | HOLD 1/2 | — | — | — | — | — |
| full | male | earlier_cohort_only | RQ/2 | HOLD 1/2 | — | — | — | — | — |
| full | male | earlier_cohort_only | RQ/10 | HOLD 1/2 | — | — | — | — | — |
| full | male | earlier_cohort_only | RSC/2 | HOLD 1/2 | — | — | — | — | — |
| full | male | earlier_cohort_only | RSC/10 | HOLD 1/2 | — | — | — | — | — |
| full | male | earlier_cohort_only | RQSC/2 | HOLD 1/2 | — | — | — | — | — |
| full | male | earlier_cohort_only | RQSC/10 | HOLD 1/2 | — | — | — | — | — |
| full | female | leave_one_cohort | R/2 | 3330 | 1296 | 0.599949 | 0.044410 | [0.018842, 0.070955] | 0.019184 |
| full | female | leave_one_cohort | R/10 | 3330 | 1296 | 0.599949 | 0.036341 | [0.014708, 0.059492] | 0.015572 |
| full | female | leave_one_cohort | RQ/2 | 3330 | 1296 | 0.579810 | 0.027023 | [0.008460, 0.046971] | 0.011607 |
| full | female | leave_one_cohort | RQ/10 | 3330 | 1296 | 0.579810 | 0.023006 | [0.007669, 0.039910] | 0.009631 |
| full | female | leave_one_cohort | RSC/2 | 3330 | 1296 | 0.593965 | 0.044496 | [0.019094, 0.071777] | 0.019694 |
| full | female | leave_one_cohort | RSC/10 | 3330 | 1296 | 0.593965 | 0.036288 | [0.014448, 0.059259] | 0.015987 |
| full | female | leave_one_cohort | RQSC/2 | 3330 | 1296 | 0.572989 | 0.027100 | [0.008468, 0.046521] | 0.011952 |
| full | female | leave_one_cohort | RQSC/10 | 3330 | 1296 | 0.572989 | 0.022880 | [0.007748, 0.039464] | 0.009870 |
| full | female | earlier_cohort_only | R/2 | 2079 | 838 | 0.606827 | 0.044354 | [0.016741, 0.076043] | 0.019191 |
| full | female | earlier_cohort_only | R/10 | 2079 | 838 | 0.606827 | 0.034534 | [0.012571, 0.059249] | 0.014756 |
| full | female | earlier_cohort_only | RQ/2 | 2079 | 838 | 0.586662 | 0.029054 | [0.007845, 0.052740] | 0.012887 |
| full | female | earlier_cohort_only | RQ/10 | 2079 | 838 | 0.586662 | 0.023212 | [0.007192, 0.040999] | 0.010019 |
| full | female | earlier_cohort_only | RSC/2 | 2079 | 838 | 0.603496 | 0.043043 | [0.015345, 0.075400] | 0.019562 |
| full | female | earlier_cohort_only | RSC/10 | 2079 | 838 | 0.603496 | 0.033691 | [0.012057, 0.058890] | 0.014980 |
| full | female | earlier_cohort_only | RQSC/2 | 2079 | 838 | 0.582693 | 0.027937 | [0.006915, 0.051390] | 0.013114 |
| full | female | earlier_cohort_only | RQSC/10 | 2079 | 838 | 0.582693 | 0.022430 | [0.006926, 0.039933] | 0.010101 |
| partial80 | male | leave_one_cohort | R/2 | HOLD 2/3 | — | — | — | — | — |
| partial80 | male | leave_one_cohort | R/10 | HOLD 2/3 | — | — | — | — | — |
| partial80 | male | leave_one_cohort | RQ/2 | HOLD 2/3 | — | — | — | — | — |
| partial80 | male | leave_one_cohort | RQ/10 | HOLD 2/3 | — | — | — | — | — |
| partial80 | male | leave_one_cohort | RSC/2 | HOLD 2/3 | — | — | — | — | — |
| partial80 | male | leave_one_cohort | RSC/10 | HOLD 2/3 | — | — | — | — | — |
| partial80 | male | leave_one_cohort | RQSC/2 | HOLD 2/3 | — | — | — | — | — |
| partial80 | male | leave_one_cohort | RQSC/10 | HOLD 2/3 | — | — | — | — | — |
| partial80 | male | earlier_cohort_only | R/2 | HOLD 1/2 | — | — | — | — | — |
| partial80 | male | earlier_cohort_only | R/10 | HOLD 1/2 | — | — | — | — | — |
| partial80 | male | earlier_cohort_only | RQ/2 | HOLD 1/2 | — | — | — | — | — |
| partial80 | male | earlier_cohort_only | RQ/10 | HOLD 1/2 | — | — | — | — | — |
| partial80 | male | earlier_cohort_only | RSC/2 | HOLD 1/2 | — | — | — | — | — |
| partial80 | male | earlier_cohort_only | RSC/10 | HOLD 1/2 | — | — | — | — | — |
| partial80 | male | earlier_cohort_only | RQSC/2 | HOLD 1/2 | — | — | — | — | — |
| partial80 | male | earlier_cohort_only | RQSC/10 | HOLD 1/2 | — | — | — | — | — |
| partial80 | female | leave_one_cohort | R/2 | 3484 | 1355 | 0.598794 | 0.042588 | [0.018555, 0.069869] | 0.018324 |
| partial80 | female | leave_one_cohort | R/10 | 3484 | 1355 | 0.598794 | 0.035532 | [0.014806, 0.058620] | 0.015181 |
| partial80 | female | leave_one_cohort | RQ/2 | 3484 | 1355 | 0.579833 | 0.025847 | [0.008204, 0.045317] | 0.011100 |
| partial80 | female | leave_one_cohort | RQ/10 | 3484 | 1355 | 0.579833 | 0.022589 | [0.007727, 0.039146] | 0.009455 |
| partial80 | female | leave_one_cohort | RSC/2 | 3484 | 1355 | 0.593167 | 0.042956 | [0.018968, 0.070055] | 0.018956 |
| partial80 | female | leave_one_cohort | RSC/10 | 3484 | 1355 | 0.593167 | 0.035636 | [0.014767, 0.058623] | 0.015627 |
| partial80 | female | leave_one_cohort | RQSC/2 | 3484 | 1355 | 0.573377 | 0.026136 | [0.008824, 0.045653] | 0.011525 |
| partial80 | female | leave_one_cohort | RQSC/10 | 3484 | 1355 | 0.573377 | 0.022567 | [0.008189, 0.038751] | 0.009710 |
| partial80 | female | earlier_cohort_only | R/2 | 2135 | 860 | 0.608618 | 0.044205 | [0.017530, 0.073424] | 0.019239 |
| partial80 | female | earlier_cohort_only | R/10 | 2135 | 860 | 0.608618 | 0.034638 | [0.012576, 0.058792] | 0.014833 |
| partial80 | female | earlier_cohort_only | RQ/2 | 2135 | 860 | 0.589149 | 0.029189 | [0.007908, 0.052757] | 0.013099 |
| partial80 | female | earlier_cohort_only | RQ/10 | 2135 | 860 | 0.589149 | 0.023463 | [0.007042, 0.041395] | 0.010189 |
| partial80 | female | earlier_cohort_only | RSC/2 | 2135 | 860 | 0.604927 | 0.043496 | [0.016107, 0.073563] | 0.019733 |
| partial80 | female | earlier_cohort_only | RSC/10 | 2135 | 860 | 0.604927 | 0.034160 | [0.011879, 0.058895] | 0.015131 |
| partial80 | female | earlier_cohort_only | RQSC/2 | 2135 | 860 | 0.584878 | 0.028463 | [0.007706, 0.051948] | 0.013338 |
| partial80 | female | earlier_cohort_only | RQSC/10 | 2135 | 860 | 0.584878 | 0.022874 | [0.006688, 0.040507] | 0.010260 |

Primary full-history female leave-one-cohort-out: same 3330 test candidates, 1296 observed positives across all four baselines and both offset penalties. R, RQ, RSC, RQSC denote original rank/effort, plus archived assessment, plus context-adjusted speed and scalar class shift, or all features. At penalty 2: group gains .044410, .027023, .044496, .027100; RQSC conditional sire-cluster interval [.008468,.046521], dam-cluster [.018932,.035629]. All three folds positive (.023846,.033883,.023440). RQSC loss .572989→.545889, Brier gain .011952, fixed-prediction leave-one-sire gain range [.021309,.029878]. At penalty 10 gain .022880 with positive conditional intervals. Partial80 analogous (3484, 1355 positive, RQSC gain .026136, sire [.008824,.045653]). Earlier-birth-cohort-only full history: 2079 supported/838 positives, RQSC gain .027937 [.006915,.051390]. Both test cohorts positive; partial80 .028463 [.007706,.051948]. Earlier birth does not guarantee earlier outcome observation, and speed reference uses other date folds rather than real-time-only training. This is not prospective validation.

RQ compared to RQSC on identical support, penalty2 paired difference in group gain = -.000077 (conditional sire-cluster [-.001789,.001512]); partial80 -.000288 [-.002268,.001419]. No material attenuation in these fixed models when adding speed/class-shift to RQ; uncertainty includes both directions, not an equivalence test. R→RQ group gain decreases descriptively by ~39.2% in full primary lane; RSC→RQSC likewise ~39.1%. These are model-dependent differences, not a causal overlap fraction or a direct test of the assessment attenuation. Archived assessment may reflect pedigree, class, management and other unmeasured information; unverified clock. Scalar class-associated speed shift is not complete control for race class, quality or breeder decisions.

Male full/partial folds with held-out 2010 contain 3/4 supported positives, so all pooled male estimates remain HOLD, with positive gains on supported earlier folds. No sex comparison. Complete-history retained male 5286/24 positive, excluded 560/13 positive; female 4643/1690 positive, excluded 338/173 positive. Fixed support is selective. Positive entry refers to observed racing offspring, not reproduction or registered foals. Recorded common sire groups (not deep pedigrees) may capture shared opportunity and management as well as genetics. Fixed-prediction bootstrap omits estimation and crossed-family uncertainty; same archive, no independent replication. No raw export, main merge or submission. Retain permissions and registration verification HOLD.
