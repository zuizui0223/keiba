# Historical percentile transport: completed H1 results

2026-12-06 JST. Secondary descriptive analysis for [PR167](https://github.com/zuizui0223/keiba/pull/167).

## Finding and scope

Within the supported primary comparison (2001–2005 versus 2016–2020), early-period high winning speeds become less exceptional in the later distribution of winning speeds. The context-averaged percentile of the early winner q90 falls by **31.446 points for turf short, 15.192 for turf middle, 17.908 for dirt short, and 7.967 for dirt middle**. The corresponding late percentiles are 57.916, 74.300, 72.607 and 81.507.

This establishes a descriptive displacement of the competitive performance benchmark in these matched samples. It does not estimate individual horse ranks, reproductive fitness, genetic change, or reciprocal competitor-induced adaptation. No confidence intervals or calibrated null tests were fitted.

The earlier [benchmark-shift protocol](COMPETITIVE_BENCHMARK_SHIFT_20261206.md) described an algebraic derivation from existing means and froze the distribution analysis. Its statements about no new acquisition or fit refer to that initial stage. The present run subsequently downloaded the identical hash-pinned source archive and calculated the frozen distribution statistics. It adds a new distributional description on the same records, not an independent replication.

## Executed estimand

The frozen analysis uses the original PR142 eligibility filters, source hashes, period definitions, and context keys: course, exact distance, surface, going, calendar month, direction, layout, and field-size bin. A context must contain at least 20 eligible races in at least three years in **each** period. The primary panel does not match race-class labels; class-label and all-classified-runners-aged-three sensitivities are retained separately.

Within each common context c, let x_c be the early winner log-speed order statistic with rank ceil(0.9 n_E,c). There is no interpolation. For each sample, mid-CDF assigns half weight to speeds equal to that threshold:

F_mid(x) = (number of speeds below x + 0.5 × number equal to x) / n.

The primary contrast is the equal-context average of 100 × [F_L,mid(x_c) − F_E,mid(x_c)]. Early-period race-count weighting is the frozen sensitivity. Each context has its own threshold: the estimates are averages of conditional percentiles, not one percentile in a pooled race population. Nominal q90 need not have an early mid-CDF percentile of exactly 90, especially with finite samples and timing ties.

Reverse transport uses the **late** q90 threshold and evaluates its early minus late percentile. It is a different contrast and need not be the negative of forward transport. Winner q50 and race-median q90/q50 are secondary descriptions. “Race median” means the within-race median of classified-runner log speeds, with a distribution then formed across races.

The q90 threshold change in the table is 100 × expm1(mean context log-threshold change), a geometric ratio. It is not the arithmetic mean of context-specific percentage changes.

## Primary results

| Surface / distance | Contexts | Races early / late | Early q90: early percentile | Same q90: late percentile | Change (pp) | q90 speed threshold change (%) |
|---|---:|---:|---:|---:|---:|---:|
| Turf / 1000–1400 m | 16 | 594 / 555 | 89.362 | 57.916 | -31.446 | +1.110 |
| Turf / 1401–2000 m | 9 | 239 / 241 | 89.492 | 74.300 | -15.192 | +0.705 |
| Dirt / 1000–1400 m | 15 | 645 / 585 | 90.515 | 72.607 | -17.908 | +0.669 |
| Dirt / 1401–2000 m | 28 | 1241 / 1165 | 89.474 | 81.507 | -7.967 | +0.353 |

There are 68 matched contexts and 2,719 early / 2,546 late races. They cover **16.924% / 15.748%** of the 16,066 / 16,167 eligible primary-period races. Both long-distance categories lack common support. Counts are not horse counts, and the same horse can contribute to multiple race summaries.

![Historical winner-percentile transport](../figures/historical-percentile-transport-20261206.png)

Figure: the same context-specific early winning-speed threshold is evaluated in each period. Hollow points show its percentile among early winning speeds; filled points show its percentile among later winning speeds. The values are averaged across contexts with equal weights. No uncertainty interval is implied.

Early-race-count weighting yields q90 forward changes of **−28.781, −14.465, −19.784 and −9.290 pp**, respectively. Thus the primary direction is not dependent on the choice between the two frozen weights. This is a sensitivity comparison on overlapping data.

All four primary winner q50 changes are also negative (−29.178, −15.719, −22.733 and −9.558 pp), as are race-median q90 changes (−33.158, −17.878, −24.481 and −9.775 pp). Their agreement describes both central and upper-threshold displacement in the primary samples, but does not establish first-order stochastic dominance of the whole distributions.

### Relation to the original speed results

The original aggregates were replayed before any new percentile was computed:

| Surface / distance | Mean winning speed (%) | Mean race-median speed (%) | Winner–median log gap change ×100 |
|---|---:|---:|---:|
| Turf / 1000–1400 m | +1.211 | +1.434 | -0.220 |
| Turf / 1401–2000 m | +0.561 | +0.595 | -0.034 |
| Dirt / 1000–1400 m | +0.936 | +1.166 | -0.227 |
| Dirt / 1401–2000 m | +0.447 | +0.545 | -0.097 |

Here “mean” is based on context means of log speed and then converted to a geometric percentage change. Both winning and within-race median speeds increased in the supported primary contexts, while the winning-speed advantage over the race median narrowed. The new percentile comparison gives the older means a more interpretable competitive benchmark: a formerly exceptional speed is less exceptional against later race winners. These observations share the same data and are not independent evidence items.

## Sensitivities, exceptions and unsupported comparisons

The periods are primary = 2001–2005 versus 2016–2020; early = 1986–1990 versus 1996–2000; long = 1986–1990 versus 2016–2020. The word “long” in a panel denotes the long historical comparison, while a category ending in /long denotes race distance 2001–3600 m.

All **42** frozen panel/category entries are retained below: **19** supported and **23** with no common support. A HOLD row is unavailable under the frozen matching gates, not an estimate of zero change.

| Panel | Category | Contexts | Races early / late | Winner q90 change (equal, pp) | Winner q90 change (early-count, pp) |
|---|---|---:|---:|---:|---:|
| primary/all | turf/short | 16 | 594 / 555 | -31.446 | -28.781 |
| primary/all | turf/middle | 9 | 239 / 241 | -15.192 | -14.465 |
| primary/all | turf/long | 0 | 0 / 0 | HOLD | HOLD |
| primary/all | dirt/short | 15 | 645 / 585 | -17.908 | -19.784 |
| primary/all | dirt/middle | 28 | 1241 / 1165 | -7.967 | -9.290 |
| primary/all | dirt/long | 0 | 0 / 0 | HOLD | HOLD |
| primary/class_matched | turf/short | 3 | 84 / 70 | -22.740 | -24.253 |
| primary/class_matched | turf/middle | 0 | 0 / 0 | HOLD | HOLD |
| primary/class_matched | turf/long | 0 | 0 / 0 | HOLD | HOLD |
| primary/class_matched | dirt/short | 3 | 78 / 82 | -38.194 | -38.999 |
| primary/class_matched | dirt/middle | 6 | 215 / 160 | -26.550 | -24.129 |
| primary/class_matched | dirt/long | 0 | 0 / 0 | HOLD | HOLD |
| primary/age3 | turf/short | 2 | 59 / 50 | -12.147 | -12.470 |
| primary/age3 | turf/middle | 0 | 0 / 0 | HOLD | HOLD |
| primary/age3 | turf/long | 0 | 0 / 0 | HOLD | HOLD |
| primary/age3 | dirt/short | 3 | 112 / 99 | -32.455 | -31.547 |
| primary/age3 | dirt/middle | 9 | 255 / 247 | -32.421 | -33.461 |
| primary/age3 | dirt/long | 0 | 0 / 0 | HOLD | HOLD |
| early/all | turf/short | 4 | 139 / 138 | -44.831 | -46.501 |
| early/all | turf/middle | 8 | 296 / 203 | -14.795 | -9.119 |
| early/all | turf/long | 0 | 0 / 0 | HOLD | HOLD |
| early/all | dirt/short | 13 | 325 / 434 | -12.554 | -12.633 |
| early/all | dirt/middle | 17 | 556 / 550 | -2.409 | -2.241 |
| early/all | dirt/long | 0 | 0 / 0 | HOLD | HOLD |
| early/class_matched | turf/short | 0 | 0 / 0 | HOLD | HOLD |
| early/class_matched | turf/middle | 0 | 0 / 0 | HOLD | HOLD |
| early/class_matched | turf/long | 0 | 0 / 0 | HOLD | HOLD |
| early/class_matched | dirt/short | 0 | 0 / 0 | HOLD | HOLD |
| early/class_matched | dirt/middle | 1 | 24 / 57 | -5.921 | -5.921 |
| early/class_matched | dirt/long | 0 | 0 / 0 | HOLD | HOLD |
| long/all | turf/short | 2 | 87 / 74 | -76.414 | -76.408 |
| long/all | turf/middle | 3 | 85 / 70 | -60.643 | -62.590 |
| long/all | turf/long | 0 | 0 / 0 | HOLD | HOLD |
| long/all | dirt/short | 1 | 22 / 63 | -42.605 | -42.605 |
| long/all | dirt/middle | 11 | 302 / 360 | -8.149 | -9.143 |
| long/all | dirt/long | 0 | 0 / 0 | HOLD | HOLD |
| long/class_matched | turf/short | 0 | 0 / 0 | HOLD | HOLD |
| long/class_matched | turf/middle | 0 | 0 / 0 | HOLD | HOLD |
| long/class_matched | turf/long | 0 | 0 / 0 | HOLD | HOLD |
| long/class_matched | dirt/short | 0 | 0 / 0 | HOLD | HOLD |
| long/class_matched | dirt/middle | 0 | 0 / 0 | HOLD | HOLD |
| long/class_matched | dirt/long | 0 | 0 / 0 | HOLD | HOLD |

All supported forward winner-q90 contrasts are negative under both weights. **This sign count is not a test**: panels overlap, matching differs by period, and the estimator has a finite-sample self-evaluation effect described below.

Class-matched primary results retain only 3 turf-short, 3 dirt-short and 6 dirt-middle contexts. The age-three primary sensitivity retains 2, 3 and 9 contexts. Their negative forward q90 contrasts extend the descriptive pattern within these restricted subsets; they do not restore representativeness. A common recorded class label need not retain an identical underlying competitive meaning across eras.

The longer historical comparison has only 1–3 supported contexts in the turf and dirt-short categories. Large drops there should not be promoted as population-wide historical trends.

### Secondary directions and discordance

The following are equal-context results; the complete receipt also retains early-count weights, all early/late percentile values, threshold shifts, race-median q50, and unsupported entries.

| Panel | Category | Winner q50 forward (pp) | Race-median q90 forward (pp) | Winner q90 reverse (pp) |
|---|---|---:|---:|---:|
| primary/all | turf/short | -29.178 | -33.158 | +7.651 |
| primary/all | turf/middle | -15.719 | -17.878 | +5.379 |
| primary/all | dirt/short | -22.733 | -24.481 | +6.553 |
| primary/all | dirt/middle | -9.558 | -9.775 | +0.855 |
| primary/class_matched | turf/short | -28.249 | -36.303 | +7.944 |
| primary/class_matched | dirt/short | -38.748 | -67.999 | +11.000 |
| primary/class_matched | dirt/middle | -16.509 | -30.656 | -4.265 |
| primary/age3 | turf/short | -29.516 | -31.933 | +4.228 |
| primary/age3 | dirt/short | -36.436 | -59.514 | +10.274 |
| primary/age3 | dirt/middle | -34.178 | -28.276 | +6.721 |
| early/all | turf/short | -42.343 | -33.802 | +8.525 |
| early/all | turf/middle | -13.749 | -19.462 | +4.596 |
| early/all | dirt/short | -18.281 | -13.895 | +2.939 |
| early/all | dirt/middle | +4.841 | -3.384 | -3.818 |
| early/class_matched | dirt/middle | -19.298 | +1.316 | +6.360 |
| long/all | turf/short | -45.707 | -70.000 | +10.947 |
| long/all | turf/middle | -38.245 | -59.480 | +9.987 |
| long/all | dirt/short | -39.791 | -62.446 | +10.317 |
| long/all | dirt/middle | +3.128 | -7.274 | -1.794 |

Three exceptions are especially relevant to interpretation:

- **Earlier dirt-middle:** forward winner q90 decreases by 2.409 pp, but winner q50 increases by 4.841 pp and reverse q90 decreases by 3.818 pp. The mean winning speed in the original analysis also decreased. A negative forward q90 alone therefore does not mean that the entire performance distribution moved upward.
- **Long-history dirt-middle:** forward winner q90 decreases by 8.149 pp, while q50 increases by 3.128 pp and reverse q90 decreases by 1.794 pp. Historical context support differs from the primary period.
- **Primary class-matched dirt-middle:** forward winner q90 decreases by 26.550 pp, yet reverse q90 decreases by 4.265 pp. The different thresholds sample different parts of the distributions; the pair cannot be presented as one uniform location shift. Earlier class-matched dirt-middle also has a positive race-median q90 forward change (+1.316 pp) on just one context.

## Finite-sample and inferential limits

The early threshold is estimated and evaluated on the same early sample. Even if both periods were iid samples from an identical continuous distribution, the expected forward change would not be exactly zero.

With n early races and k = ceil(0.9 n), the own-sample mid-CDF equals (k − 0.5)/n, whereas the expected population CDF at that order statistic is k/(n + 1). Consequently the expected forward change under these illustrative assumptions is:

100 × [k/(n + 1) − (k − 0.5)/n] percentage points.

At n = 20, this equals **−1.786 pp** (87.5 in-sample versus 85.714 expected out-of-sample). This calculation is neither a correction nor a sampling-error bound for the tied and dependent racing observations. It does not supply a confidence interval, and exceeding this expected effect does not establish significance. The frozen estimator has not been changed or bias-corrected after seeing the results.

The present run includes no race/year/horse-cluster uncertainty analysis, permutation null, or out-of-sample threshold calibration. Repeated horses, shared race conditions and time dependence are not modeled as independent replicates. All numerical claims in this report are descriptive sample summaries.

Other limits are substantive. Course labels do not measure all track alterations, going labels are coarse, and management, training, timing, race assignment, participant composition and class meaning can change. Exact label matching does not isolate intrinsic physiological ability. The windows do not establish a monotonic time trajectory. This protocol was frozen after inspection of the earlier mean-speed results, before this new distribution run, so it is a secondary analysis rather than a prospectively preregistered or independently replicated test.

## Ecological interpretation

| Question | Current result | What remains unmeasured |
|---|---|---|
| Does an earlier fast race-winning performance lose relative standing? | Yes, descriptively in all four supported primary categories, with the actual percentile changes shown above. | Population-wide generalization and sampling uncertainty. |
| Is relative reproductive fitness measured? | No. H1 measures race performance percentiles. | Reproductive contribution and its appropriate population denominator; normalized counts of recorded racing offspring would remain an observation-process measure. |
| Is the pattern compatible with a Red Queen analogy? | A moving performance benchmark is compatible with the idea that maintaining relative standing can require absolute improvement. | Competitor-induced adaptation and feedback; Red Queen dynamics need not imply monotonically rising absolute speed. |
| Is an evolutionary arms race demonstrated? | No reciprocal-response model was fitted. | A response that changes competitors’ selection pressures, followed by counter-response, distinguished from common environmental and management changes. |

Van Valen’s Red Queen hypothesis concerns biotically driven deterioration of the effective environment and continuing evolutionary responses. Dawkins and Krebs describe arms races through reciprocal adaptation and counter-adaptation. The present historical distributions quantify a performance benchmark but do not identify those mechanisms. [1,2]

Nor is “racehorses became faster” itself a novel mechanism. Sharman and Wilson used pedigree-based models to investigate genetic speed improvement in Great Britain. Their evidence and design are distinct from this Japanese archive comparison and cannot establish a genetic or reciprocal-feedback explanation here. [3]

For the integrated manuscript, the useful contribution is the separation of three measurements: changing performance benchmarks (H1, now described), the translation of relative performance into observed descendant entry (H2, not fitted here), and competitor-response feedback (H3, not fitted here). Existing family-alignment results do not bridge those steps automatically.

### Candidate manuscript wording

> In a secondary historical comparison, high early-period winning speeds occupied lower percentiles among later winning speeds within matched race contexts. Between 2001–2005 and 2016–2020, the context-averaged percentile of the early winner-speed q90 declined by 31.4 points in short turf races, 15.2 in middle-distance turf races, 17.9 in short dirt races, and 8.0 in middle-distance dirt races. These descriptive shifts quantify changing competitive performance benchmarks on restricted common support. They do not establish reproductive fitness effects, genetic change, or reciprocal evolutionary escalation.

This wording is an integration candidate. The base manuscript v0.15 has not been revised by this results commit.

## Provenance and verification

- Executed source commit: `67b33629a7406882e675273d7501835721ad70c1`.
- [Successful run 47630278888](https://github.com/zuizui0223/keiba/actions/runs/47630278888), job 146020997908, attempt 1. Workflow completed 2026-12-06 17:55 JST.
- Original and new self-tests passed. Every original audit value and all 42 original result entries replayed before the new statistics; float tolerance was 1e−12.
- Source ZIP SHA256: `39c429f8dcb864664029d53b046ddc75200bfb8f43bcb1381eb9f2a5288e23ed`.
- Source CSV SHA256: `f3f585bf3ed7822e6a0a8d7d4bc6cb41c08c1026c17b210aaaba12e810c03f4e`.
- Artifact ID 15979735629, 12,518-byte ZIP. SHA256 `f56eb57807dd3cc16bdf326fd94c57cf76f92ba0eac243a034f87e5454c06d84` matched the downloaded bytes, artifact metadata and upload log.
- The sole extracted member, `percentile-transport-aggregate.json`, contains 90,930 bytes; SHA256 `0ad0ebce0a43ab040e2641a57d9202262b60639901268840eaa2d74dbb1dccee`. Its parsed JSON exactly matches the job’s printed aggregate.
- Independent aggregate checks found 42 entries, 19 supported and 23 HOLD, all percentile values in [0,100], finite values and the expected primary counts. Maximum forward/reverse arithmetic identity discrepancies were 1.954e−14 / 2.931e−14 pp.
- A separate code review found no bug affecting the fixed q90/q50 estimand and identified the finite-sample limitation above. The implementation and matching gates were left unchanged.
- Full aggregate data, source blob hashes and verification record: [historical-percentile-transport-20261206.json](../evidence/historical-percentile-transport-20261206.json). No raw race, horse-name or identifier rows are included.
- Figure source: [plot_historical_percentile_transport.py](../../scripts/plot_historical_percentile_transport.py). Figures are generated from the saved aggregate receipt.

## References

1. Van Valen, L. (1973). A new evolutionary law. Evolutionary Theory 1: 1–30. [Original paper](https://www.mn.uio.no/ibv/english/research/sections/ebe/van-valen/evolutionary-theory/volume-1/vol-1-no-1-pages-1-30-l-van-valen-a-new-evolutionary-law.pdf).
2. Dawkins, R. & Krebs, J. R. (1979). Arms races between and within species. Proceedings of the Royal Society B 205: 489–511. https://doi.org/10.1098/rspb.1979.0081.
3. Sharman, P. & Wilson, A. J. (2023). Genetic improvement of speed across distance categories in thoroughbred racehorses in Great Britain. Heredity 131: 79–85. https://doi.org/10.1038/s41437-023-00623-8.
