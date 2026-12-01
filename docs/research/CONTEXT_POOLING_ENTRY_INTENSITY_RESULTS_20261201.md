# Context pooling and observed offspring entry/intensity — results

2026-12-01 JST. [Frozen protocol](CONTEXT_POOLING_ENTRY_INTENSITY_PROTOCOL_20261201.md); [successful run](https://github.com/zuizui0223/keiba/actions/runs/46616640962); [receipt](../evidence/context-pooling-entry-intensity-20261201.json). Exact PR143 candidate, namespace, total differential and conditional-null parity passed. Both synthetic tests and all solver gates passed.

## Representation decomposition

| Sex | Supported candidates | Observed-positive | Total | Entry | Intensity | Entry null central95 | Intensity null central95 |
|---|---:|---:|---:|---:|---:|---|---|
| Male | 4102 | 37 | 1.870715 | 1.453204 | .417511 | [-.374727,.371388] | [-.297868,.298200] |
| Female | 4981 | 1863 | .317546 | .345382 | -.027836 | [-.039597,.041159] | [-.020697,.017468] |

Entry positive-tail and two-sided p=.001 in both sexes. Intensity male positive-tail .003, two-sided .005; female positive-tail .997, two-sided .005. All three birth cohorts have positive entry for both sexes, positive intensity for males and negative intensity for females. No direct sex-interaction inference. Exact identity D=E+I on fixed within-cell standardization/candidate weights. Entry is observation of >=1 early-racing offspring, not breeding probability. Positive W conditional on observation is not fertility. Both nulls concern exchangeability conditional on support and do not model genetic drift.

Male top-five observed-offspring count share .506603, largest .122157, inverse-HHI effective number 13.936. Female .004335, .000867, 1611.252. Setting one positive parent's W to zero gives total ranges [1.732724,2.018518] and [.313918,.320026] respectively, no undefined cases. Male concentration is strong but total direction is not driven by one parent. Counts conditional on source and age windows, sex-specific management and selection into classified racing. No causal claim.

## Context response

| Year | Axis | Supported starts | Horses | Horse-equal MSE gain ×1e6 | Conditional horse 95% ×1e6 | Conditional day 95% ×1e6 | Race-equal gain ×1e6 |
|---|---|---:|---:|---:|---|---|---:|
| 2019 | course | 11842 | 3640 | -52.9 | [-207.1, 117.1] | [-219.5, 129.6] | 29.1 |
| 2019 | weather | 17146 | 4131 | -168.7 | [-305.3, -24.0] | [-307.7, -33.8] | -133.3 |
| 2019 | rider | 5870 | 2363 | -482.2 | [-767.1, -208.6] | [-748.4, -227.3] | 107.8 |
| 2020 | course | 11749 | 3670 | 28.9 | [-148.9, 207.0] | [-152.5, 213.4] | 34.5 |
| 2020 | weather | 17473 | 4261 | -228.5 | [-375.9, -87.2] | [-373.7, -80.5] | -146.2 |
| 2020 | rider | 5781 | 2324 | -528.9 | [-819.7, -218.4] | [-877.9, -220.2] | 56.6 |
| 2021 | course | 10525 | 3473 | -241.1 | [-461.3, -29.4] | [-445.2, -22.9] | -21.3 |
| 2021 | weather | 16994 | 4216 | -159.2 | [-320.2, -10.9] | [-305.5, -2.6] | -97.8 |
| 2021 | rider | 5583 | 2290 | -408.3 | [-721.9, -89.9] | [-756.1, -40.8] | -35.9 |

Primary 2021: all three horse×context additions degrade fixed-baseline horse-equal performance; each conditional interval is below zero, but no multiplicity or crossed-dependence control. Weather and rider horse-equal degradation in all 3 years. Course 2020 small positive point, intervals span zero. Race-equal gains for rider in 2019/20 positive, so do not claim identical signs across weighting schemes. Baseline outperforms constant .5 in all nine supported panels. Exact PR143 crossover still HOLD. These results concern one fixed partially pooled estimator, training depth and relative-rank support; they do not establish absence of genuine reaction norms or neutral residuals. Context-common additive effects are projected out; not a test of weather's effect on absolute speed. Nonrandom assignments and opponent quality remain.

## Manuscript and next step

Prioritize controlled realized speed, relative rank, repeatable performance and observed offspring representation on the same early-career cohort. Separate mean performance from within-horse variability and distinguish environment correction from a reaction norm; retain the failed interaction generalization in the evidence matrix. No main merge, no new data licensing or true reproductive census.
