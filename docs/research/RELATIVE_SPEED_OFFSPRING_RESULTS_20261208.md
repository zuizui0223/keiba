# H2 absolute versus relative speed and observed offspring: results

2026-12-08 JST review of successful 2026-12-07 run [47736873327](https://github.com/zuizui0223/keiba/actions/runs/47736873327). Frozen secondary test [protocol](RELATIVE_SPEED_OFFSPRING_PROTOCOL_20261207.md). All PR143/145/146/151 replay gates and synthetic oracles passed; 96,515 identity/rank-matched starts from the original 99,987 candidate starts, fixed 10,827 candidates. No registered offspring data. Full aggregate: [receipt](../evidence/relative-speed-offspring-20261207.json), blob 2ee8d6be7743419272e3bee85948b4a04106a4dc. Job stdout parsed and artifact metadata/upload-log digest agree; ZIP bytes not independently extracted. All pooled loss contrasts and fold weighted identities agree to 1.4211e-14.

## Frozen primary
Female full-history leave-one-birth-cohort-out: 4,643 candidates, 1,690 observed-positive and 3,149 child links; 273 recorded sire groups. A=class/context-adjusted realized log speed; R=log speed minus other classified finishers' median log speed, identical starts; both averaged per horse. B=effort and class-shift features; K=rank. Primary log loss B+A minus B+R = +0.003625740 (conditional sire bootstrap 95% [0.000848578,0.006545620], dam [0.000721457,0.006529876]). This equals a 0.6195% reduction relative to B+A loss, not a percent increase in fitness. Cohort contrasts 2008 +0.007211942, 2009 +0.004396443, 2010 -0.000616438; preserve adverse fold. Brier gain +0.001592686 [0.000475241,0.002733734]; count deviance gain +0.010579749 [0.003235239,0.018295152], secondary. A and R correlated .923891; rank and R .891699. The primary is a modest model-specific advantage for same-race relative speed, not causal relative selection.

| Model (all include B) | Log loss | Brier | Count deviance |
|---|---:|---:|---:|
| B | 0.605218 | 0.207982 | 1.406020 |
| A | 0.585261 | 0.199461 | 1.366164 |
| R | 0.581635 | 0.197869 | 1.355584 |
| AR | 0.581951 | 0.197950 | 1.356830 |
| K | 0.575165 | 0.194792 | 1.350710 |
| KA | 0.575404 | 0.194900 | 1.351676 |
| KR | 0.575165 | 0.194792 | 1.349682 |
| KAR | 0.575583 | 0.194933 | 1.351032 |

Adding R to A improves entry loss +.003309198 [ .001068787,.005968735 ]; adding A to R changes loss gain -.000316542 [-.000953790,.000313380]. K alone has lower point log loss than both A and R; adding R to K is essentially neutral in point loss, not an equivalence test. The prespecified comparison KA vs KR is +.000238470 [-.000113660,.000573586], unresolved. Adding R to KA is -.000179286 [-.000468362,.000101224], unresolved. This supports a narrower relative-performance interpretation, not evidence that rank causally mediates speed selection.

## All fixed contrasts
Positive gains favor R. Conditional sire-cluster intervals; secondary tests are unadjusted. Counts refer to pooled test candidates and observed positives; earlier-cohort-only is not chronological outcome validation.

| Coverage | Sex | Split | Test N / E | Entry A−R | Entry KA−KR | Count A−R | Count KA−KR |
|---|---|---|---:|---|---|---|---|
| full | male | leave_one_cohort | 5286 / 24 | -0.000135 [-0.000868, 0.000764] | 0.000234 [0.000042, 0.000485] | 0.092005 [-0.213012, 0.420816] | -18.076200 [-57.320939, 0.190510] |
| full | male | earlier_cohort_only | 3620 / 16 | -0.000163 [-0.000689, 0.000439] | 0.000100 [0.000020, 0.000193] | -0.068493 [-0.319436, 0.175574] | 0.159027 [0.037622, 0.287782] |
| full | female | leave_one_cohort | 4643 / 1690 | 0.003626 [0.000849, 0.006546] | 0.000238 [-0.000114, 0.000574] | 0.010580 [0.003235, 0.018295] | 0.001994 [-0.000042, 0.003978] |
| full | female | earlier_cohort_only | 3140 / 1167 | 0.002021 [-0.001878, 0.006275] | 0.000368 [-0.000251, 0.000906] | 0.007861 [-0.001505, 0.018358] | 0.002371 [-0.000150, 0.004924] |
| partial80 | male | leave_one_cohort | 5611 / 31 | 0.000180 [-0.000718, 0.001452] | 0.000298 [0.000158, 0.000459] | 0.168618 [-0.169438, 0.525122] | -17.886697 [-58.542289, 0.197678] |
| partial80 | male | earlier_cohort_only | 3749 / 19 | 0.000021 [-0.000556, 0.000677] | 0.000131 [-0.000013, 0.000293] | -0.050396 [-0.316192, 0.228739] | 0.243154 [0.051643, 0.458353] |
| partial80 | female | leave_one_cohort | 4828 / 1764 | 0.003347 [0.000749, 0.006172] | 0.000236 [-0.000129, 0.000592] | 0.009851 [0.002662, 0.017401] | 0.001754 [-0.000056, 0.003586] |
| partial80 | female | earlier_cohort_only | 3224 / 1200 | 0.001643 [-0.001944, 0.005560] | 0.000375 [-0.000181, 0.000946] | 0.006846 [-0.002174, 0.016314] | 0.002059 [-0.000228, 0.004325] |

Female partial80 reproduces the primary direction with intervals excluding zero; earlier-birth-only female entry and count intervals cross zero under both coverage definitions. Male primary comparison does not support a direction; male secondary rank-conditioned entry gain positive in full-history splits and partial80 leave-one-cohort, but partial80 earlier-only interval crosses zero. Male counts are rare and highly concentrated: full-history leave-one-cohort KR count deviance 20.2444 vs KA 2.1682, driven by adverse 2008 fold (KA−KR −57.6239); partial80 similar. Preserve these severe transfer failures, not optimizer evidence, no rescue or sex-interaction inference.

## Descriptive representation differential
Within common birth/effort cells, female full A total +.254567 = entry +.283781 + intensity −.029214; R total +.283868 = entry +.308306 + intensity −.024438. Both positive; the R−A difference is descriptive without paired inference. Full male supported-cell total A +1.087596 vs R +1.058701, 3,094 candidates/24 positives, not all 5,286 full-history candidates. Partial80 and all other values in receipt. This is observed racing-descendant representation, not reproductive fitness. Candidate and speed/quote complete-history coverage are selective.

## Interpretation and decision
H1 (PR167): earlier q90 winner speeds occupy lower percentiles in later distributions, descriptive, restricted support, not inferred genetic change. H2: female observed entry on identical early starts is somewhat better described by same-race relative speed than context-adjusted absolute speed under the fixed models; count loss points and Brier sensitivity agree in the primary sample, but the earlier-only result is uncertain and rank-conditioning does not establish additional relative-speed value. Neither H1 nor H2 demonstrates competitor-induced adaptation or reciprocal response. The outcomes are recorded racing children, not births or lifetime reproduction. Other-date-fold speed references use retrospective information; leave-one-birth-cohort-out does not guarantee time-ordered availability of outcomes. Fixed-prediction cluster intervals omit refit, crossed-family and race dependence. No independent validation, genetic inference, causal mediation, sex effect or main merge.

Keep original manuscript's primary family-placement claims and report H1/H2 as linked secondary descriptive/model-dependent evidence, not an evolutionary arms-race test. Do not fit more penalties or endpoints to find significance. H3 requires a strictly prior opponent quality measure excluding focal horse and family, independent outcome measurement, and distinction between management response and heritable change. The current analysis does not measure this feedback.
