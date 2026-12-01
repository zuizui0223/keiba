# Pooled speed, class sensitivity and archived collective evaluation: coverage robustness

2026-12-01 JST. [Frozen protocol](SELECTION_COVERAGE_ROBUSTNESS_PROTOCOL_20261201.md), [execution correction](SELECTION_COVERAGE_EXECUTION_AUDIT_20261201.md), [successful run](https://github.com/zuizui0223/keiba/actions/runs/46635864968), [receipt](../evidence/selection-coverage-robustness-20261201.json). PR143/145 parity passed, all five reference folds and dense-oracle QA passed after solving identical ridge normal equations directly; relative residual <=3.83e-14. No original outcomes altered.

## Support and coverage
Pooled reference 230,192 supported starts; class reference 230,117, of 231,036 valid source starts. Exact old/new link counts unchanged from PR145. These are fitted retrospective references, not prospective context predictions.

| Lane | Sex | Retained | Observed-positive retained | Common-support candidates | Common-support positive | Retained child links |
|---|---|---:|---:|---:|---:|---:|
| quote_only/full | male | 5438 | 31 | 3768 | 31 | 2626 |
| quote_only/full | female | 4686 | 1705 | 4686 | 1705 | 3174 |
| quote_only/partial80 | male | 5621 | 31 | 3939 | 31 | 2626 |
| quote_only/partial80 | female | 4833 | 1765 | 4833 | 1765 | 3270 |
| pool/full | male | 5303 | 25 | 3111 | 25 | 1888 |
| pool/full | female | 4650 | 1695 | 4650 | 1695 | 3155 |
| pool/partial80 | male | 5611 | 31 | 3937 | 31 | 2626 |
| pool/partial80 | female | 4828 | 1764 | 4828 | 1764 | 3267 |
| pool_class/full | male | 5286 | 24 | 3094 | 24 | 1886 |
| pool_class/full | female | 4643 | 1690 | 4643 | 1690 | 3149 |
| pool_class/partial80 | male | 5611 | 31 | 3937 | 31 | 2626 |
| pool_class/partial80 | female | 4828 | 1764 | 4828 | 1764 | 3267 |

Coverage is selective: excluded complete class-lane males 560 (13 positive, 840 child links), females 338 (173 positive, 311 links), compared with 5,286/4,643 retained. Full vs partial panels overlap. No missing-at-random or population-wide claim. Complete class lane male only 24 positive parents. No direct sex interaction test.

## Joint contrasts

All results below are standardized conditional representation differences, two-sided 999-draw permutation p values (unadjusted). These are model-dependent residualized phenotypic associations, not causal selection gradients, fertility, genetic response, or actual social-feedback effects.

| Lane | Sex | Trait | Total differential | p |
|---|---|---|---:|---:|
| quote_only/full | male | rank | 1.901677 | 0.001 |
| quote_only/full | male | evaluation | 1.641174 | 0.001 |
| quote_only/full | male | evaluation_given_rank | -0.014992 | 0.964 |
| quote_only/full | male | rank_given_evaluation | 0.969218 | 0.001 |
| quote_only/full | female | rank | 0.327161 | 0.001 |
| quote_only/full | female | evaluation | 0.456725 | 0.001 |
| quote_only/full | female | evaluation_given_rank | 0.328467 | 0.001 |
| quote_only/full | female | rank_given_evaluation | -0.069783 | 0.003 |
| quote_only/partial80 | male | rank | 1.910421 | 0.001 |
| quote_only/partial80 | male | evaluation | 1.650848 | 0.001 |
| quote_only/partial80 | male | evaluation_given_rank | -0.002681 | 0.991 |
| quote_only/partial80 | male | rank_given_evaluation | 0.968809 | 0.001 |
| quote_only/partial80 | female | rank | 0.323647 | 0.001 |
| quote_only/partial80 | female | evaluation | 0.451795 | 0.001 |
| quote_only/partial80 | female | evaluation_given_rank | 0.324506 | 0.001 |
| quote_only/partial80 | female | rank_given_evaluation | -0.069357 | 0.002 |
| pool/full | male | rank | 1.796892 | 0.001 |
| pool/full | male | speed | 1.938865 | 0.001 |
| pool/full | male | evaluation | 1.494519 | 0.001 |
| pool/full | male | evaluation_given_rank_speed | -0.150435 | 0.702 |
| pool/full | male | speed_given_rank_evaluation | 0.944983 | 0.021 |
| pool/full | male | rank_given_speed_evaluation | 0.528456 | 0.148 |
| pool/full | male | speed_given_rank | 0.926328 | 0.019 |
| pool/full | male | rank_given_speed | 0.623943 | 0.080 |
| pool/full | female | rank | 0.325584 | 0.001 |
| pool/full | female | speed | 0.284715 | 0.001 |
| pool/full | female | evaluation | 0.456417 | 0.001 |
| pool/full | female | evaluation_given_rank_speed | 0.330334 | 0.001 |
| pool/full | female | speed_given_rank_evaluation | 0.075794 | 0.002 |
| pool/full | female | rank_given_speed_evaluation | -0.099804 | 0.001 |
| pool/full | female | speed_given_rank | 0.065497 | 0.004 |
| pool/full | female | rank_given_speed | 0.171398 | 0.001 |
| pool/partial80 | male | rank | 1.914090 | 0.001 |
| pool/partial80 | male | speed | 1.881443 | 0.001 |
| pool/partial80 | male | evaluation | 1.613603 | 0.001 |
| pool/partial80 | male | evaluation_given_rank_speed | -0.096577 | 0.758 |
| pool/partial80 | male | speed_given_rank_evaluation | 0.735388 | 0.018 |
| pool/partial80 | male | rank_given_speed_evaluation | 0.616321 | 0.036 |
| pool/partial80 | male | speed_given_rank | 0.734301 | 0.020 |
| pool/partial80 | male | rank_given_speed | 0.833290 | 0.007 |
| pool/partial80 | female | rank | 0.323932 | 0.001 |
| pool/partial80 | female | speed | 0.283960 | 0.001 |
| pool/partial80 | female | evaluation | 0.453362 | 0.001 |
| pool/partial80 | female | evaluation_given_rank_speed | 0.326936 | 0.001 |
| pool/partial80 | female | speed_given_rank_evaluation | 0.078080 | 0.002 |
| pool/partial80 | female | rank_given_speed_evaluation | -0.100088 | 0.001 |
| pool/partial80 | female | speed_given_rank | 0.067232 | 0.004 |
| pool/partial80 | female | rank_given_speed | 0.170268 | 0.001 |
| pool_class/full | male | rank | 1.798616 | 0.001 |
| pool_class/full | male | speed | 1.087596 | 0.005 |
| pool_class/full | male | evaluation | 1.493622 | 0.001 |
| pool_class/full | male | class_shift | 1.918008 | 0.001 |
| pool_class/full | male | evaluation_given_rank_speed | -0.108013 | 0.775 |
| pool_class/full | male | speed_given_rank_evaluation | -0.628554 | 0.065 |
| pool_class/full | male | rank_given_speed_evaluation | 1.230957 | 0.002 |
| pool_class/full | male | speed_given_rank | -0.632782 | 0.065 |
| pool_class/full | male | rank_given_speed | 1.592556 | 0.003 |
| pool_class/full | male | evaluation_given_rank_speed_class_shift | -0.126535 | 0.728 |
| pool_class/full | male | speed_given_rank_class_shift | -0.397158 | 0.226 |
| pool_class/full | male | rank_given_speed_class_shift | 1.230359 | 0.003 |
| pool_class/full | female | rank | 0.326844 | 0.001 |
| pool_class/full | female | speed | 0.254567 | 0.001 |
| pool_class/full | female | evaluation | 0.457812 | 0.001 |
| pool_class/full | female | class_shift | 0.101959 | 0.001 |
| pool_class/full | female | evaluation_given_rank_speed | 0.331489 | 0.001 |
| pool_class/full | female | speed_given_rank_evaluation | -0.002204 | 0.921 |
| pool_class/full | female | rank_given_speed_evaluation | -0.055010 | 0.017 |
| pool_class/full | female | speed_given_rank | -0.012088 | 0.632 |
| pool_class/full | female | rank_given_speed | 0.208146 | 0.001 |
| pool_class/full | female | evaluation_given_rank_speed_class_shift | 0.329054 | 0.001 |
| pool_class/full | female | speed_given_rank_class_shift | -0.002741 | 0.905 |
| pool_class/full | female | rank_given_speed_class_shift | 0.196654 | 0.001 |
| pool_class/partial80 | male | rank | 1.913480 | 0.001 |
| pool_class/partial80 | male | speed | 1.055975 | 0.002 |
| pool_class/partial80 | male | evaluation | 1.613090 | 0.001 |
| pool_class/partial80 | male | class_shift | 1.881456 | 0.001 |
| pool_class/partial80 | male | evaluation_given_rank_speed | -0.056221 | 0.863 |
| pool_class/partial80 | male | speed_given_rank_evaluation | -0.827044 | 0.009 |
| pool_class/partial80 | male | rank_given_speed_evaluation | 1.347060 | 0.001 |
| pool_class/partial80 | male | speed_given_rank | -0.825707 | 0.009 |
| pool_class/partial80 | male | rank_given_speed | 1.819176 | 0.001 |
| pool_class/partial80 | male | evaluation_given_rank_speed_class_shift | -0.061229 | 0.848 |
| pool_class/partial80 | male | speed_given_rank_class_shift | -0.617701 | 0.029 |
| pool_class/partial80 | male | rank_given_speed_class_shift | 1.492737 | 0.001 |
| pool_class/partial80 | female | rank | 0.324041 | 0.001 |
| pool_class/partial80 | female | speed | 0.253377 | 0.001 |
| pool_class/partial80 | female | evaluation | 0.453425 | 0.001 |
| pool_class/partial80 | female | class_shift | 0.100136 | 0.002 |
| pool_class/partial80 | female | evaluation_given_rank_speed | 0.327535 | 0.001 |
| pool_class/partial80 | female | speed_given_rank_evaluation | -0.001711 | 0.944 |
| pool_class/partial80 | female | rank_given_speed_evaluation | -0.055050 | 0.016 |
| pool_class/partial80 | female | speed_given_rank | -0.010977 | 0.650 |
| pool_class/partial80 | female | rank_given_speed | 0.204955 | 0.001 |
| pool_class/partial80 | female | evaluation_given_rank_speed_class_shift | 0.326278 | 0.001 |
| pool_class/partial80 | female | speed_given_rank_class_shift | -0.001563 | 0.946 |
| pool_class/partial80 | female | rank_given_speed_class_shift | 0.193776 | 0.001 |

Quote-only: female evaluation conditional on rank +.328467/.324506 (full/partial), p=.001 each; male -.014992/-.002681 (p=.964/.991). Class-adjusted speed + class-shift proxy: female evaluation conditional on rank/speed/class shift +.329054/.326278, both p=.001, positive all three cohorts, leave-one-parent ranges positive; male -.126535/-.061229, p=.728/.848, cohort directions mixed. Rank conditional on speed/class shift positive both sexes. Residual speed positive in unadjusted pooled reference, but after class adjustment male -.397158/-.617701 conditional on rank/class shift (p=.226/.029), female -.002741/-.001563 (p=.905/.946). Marginal speed remains positive in both sexes. Class is not randomized, may encode field quality and advancement (endogenous); sign changes do not imply selection for slower horses. Quote assessment is an archive label, timestamp not independently confirmed; may reflect management, pedigree and perceived class, not a causal information mechanism. Separate male and female associations must not be promoted to a confirmed sex difference.

## Stability

| Lane | Sex | Supported | Marginal stability (p) | Stability given rank/speed (p) |
|---|---|---:|---:|---:|
| pool/full | male | 3111 | -0.448958 (0.125) | -0.827681 (0.022) |
| pool/full | female | 3326 | -0.028303 (0.255) | -0.081186 (0.004) |
| pool/partial80 | male | 3937 | -0.506342 (0.085) | -0.850787 (0.011) |
| pool/partial80 | female | 3490 | -0.029419 (0.220) | -0.081425 (0.001) |
| pool_class/full | male | 3094 | -0.398854 (0.162) | -0.471755 (0.131) |
| pool_class/full | female | 3319 | -0.041159 (0.083) | -0.067732 (0.005) |
| pool_class/partial80 | male | 3937 | -0.236167 (0.363) | -0.242934 (0.379) |
| pool_class/partial80 | female | 3490 | -0.043299 (0.070) | -0.070028 (0.004) |

Conditional stability negative in pooled lanes, but male class sensitivity unresolved; female class full/partial negative (-.067732/-.070028, p=.005/.004). PR145 smaller no-month subset had positive point estimates. Do not claim selection for variability, generalism, canalization, or true reaction norm; within-horse SD is realized residual variation, context and race opportunities remain confounded.

## Decision
A candidate biological result is asymmetric conditional association with archived collective assessment, rather than direct proof of information-mediated directional selection. The conditional role of speed depends on class standardization, and the apparent stability effect depends on reference/support. Prioritize verified parent–offspring trait continuity, same-support direct sex-interaction inference with family-aware uncertainty, actual reproductive census and pedigree-based genetic response. Preserve PR145 exact-month HOLD. No main merge, forecasts, or raw export.
