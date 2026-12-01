# Repeated context switches and conditional offspring representation: first empirical diagnostics

2026-12-01 JST. [Protocol](CONTEXT_DIRECTIONAL_SELECTION_PROTOCOL_20261201.md), [successful run](https://github.com/zuizui0223/keiba/actions/runs/46584096950), [aggregate receipt](../evidence/context-directional-representation-20261201.json). First attempt 46583973237 stopped in synthetic test due to str/NaN comparison; fix only missing trailing-window label comparison before reading actual outcomes. No endpoints changed.

## Repeated environmental/partner responses
550,062 classified JRA starts, 62,199 source horse IDs. Fixed opposite-order four-start pattern ABBA or BAAB, no shared starts, one sequence per horse.

| Axis | Main selected horses | Strict selected horses | Main supported test horses | Strict supported test horses |
|---|---:|---:|---:|---:|
| Course | 987 | 177 | 0 | 0 |
| Weather | 189 | 33 | 0 | 0 |
| Rider | 31 | 10 | 0 | 0 |

All six lanes HOLD_SWITCH_SUPPORT. Exact training cell threshold (10 horses with same fixed context and treatment labels) yielded zero cells. No correlation, gain or model estimate exists; this does not show absence of horse×environment or horse×rider response. Individual records are numerous, but exact shared crossover cells are sparse. Next freeze a partially pooled baseline across horse-independent contexts and then a disjoint-sequence residual test, or use chronological held-out repeated contexts rather than exact four-event sequences. Never present nonrandom race assignment as randomized causal treatment.

## Observed offspring representation
Exact ID/name agreement 17,289/17,289 sire and 20,368/20,368 dam comparable links. Verified child/parent name-birth links 16,844 / 19,890; no self links or reversed birth chronology. Source consistency is not independent studbook validation. 89,226 consistent unique name-birth horse IDs. Candidate horses born 2008–10, classified JRA starts at ages 2–4, >=3 starts, consistent intact sex. Offspring born at candidate parent age 6–8, observed classified racing at offspring age 2–3 in source. Source age convention and left truncation remain limitations.

| Sex | Eligible | Observed positive | Child links | Common-support parents | Cells | Standardized representation differential | Conditional permutation central 95% | MC p positive/two-sided |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Male | 5846 | 37 | 2726 | 4102 | 6 | 1.870715 | [-.520690,.556623] | .001/.001 |
| Female | 4981 | 1863 | 3460 | 4981 | 9 | .317546 | [-.042211,.045106] | .001/.001 |

Male/female positive observed fractions 0.633%/37.402%. Not the fraction breeding or surviving. The differentials average within cohort × early-start-bin standardized relative-rank performance weighted by observed offspring representation relative to the cell mean, with cells weighted by eligible parent count. Three male cells lacked positive counts or variance/support; estimand conditional on six eligible cells. No direct test of sex difference, no genetic drift null and no inference from pedigree inheritance. Null permutes W within cells, preserving observed concentration and zeros. Raw birth-cohort weighted minus unweighted performance differences positive in all three cohorts, male .391/.374/.359, female .082/.080/.069. No absolute speed or actual reproductive success claim. Not an independent source replication.

## Next falsification
Separate zero versus positive observed representation (entry) from positive-count concentration (intensity). A few represented sires can dominate; diagnose leave-one-parent influence, finite exchangeability null, and parent-age/offspring observation windows. Build absolute-speed and relative-rank traits on identical early source starts before comparing representation. In parallel, use additive partially pooled context controls and chronological held-out repeated outcomes to distinguish predictable individual and partner response from residual. No neutral-evolution inference from unpredictable variation.
