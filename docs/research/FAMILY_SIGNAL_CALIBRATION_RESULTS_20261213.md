# Common synthetic family-score calibration: strong differences in weak-signal sensitivity

2026-12-13 JST. [Frozen protocol](FAMILY_SIGNAL_CALIBRATION_PROTOCOL_20261213.md), [successful run](https://github.com/zuizui0223/keiba/actions/runs/49045453924), [full aggregate receipt](../evidence/family-signal-calibration-20261213.json). Analysis commit fd4189f4b4da05d4f5cf3b0065b685690294348e. All PR180 original-support aggregates replayed including earlier PR143/151/175/179 parity; synthetic fixed-margin, uniform null, empty/full and singleton invariance checks passed. Independent arithmetic audit across 15 evaluation lanes and three calibration panels: 27645 total simulated allocations, max checked identity discrepancy 2.70617e-16. Complete job stdout archived; artifact metadata matches upload-log SHA256 digest, ZIP not independently extracted. No source rows, family labels or real scores exported.

## Fixed-reference calibration

| Panel | Null n | Mean T/V | Null SD | Upper reference threshold T/V | Equivalent K threshold |
|---|---:|---:|---:|---:|---:|
| horse_female_rank20 | 4095 | 0.998668 | 0.083204 | 1.143411 | 0.004121 |
| bird_exact_clutch | 4095 | 0.999640 | 0.022727 | 1.037804 | 0.050530 |
| bird_exact_clutch_hatch | 4095 | 1.000014 | 0.023435 | 1.038903 | 0.067012 |

All mean checks passed. Independent sigma=0 exceedance fractions 4.49%, 4.69%, 4.79%, consistent with nominal upper reference at the achieved Monte Carlo precision. These thresholds concern residual T, not the earlier empirical G reference tests. No new observed tail or p-value calculated.

## Simulated sensitivity

| Panel | sigma | Exceedances/trials | Fraction (%) | Wilson MC 95% (%) | Mean T/V | Mean K |
|---|---:|---:|---:|---:|---:|---:|
| horse_female_rank20 | 0 | 46/1024 | 4.49 | 3.38–5.94 | 0.99565 | -0.000125 |
| horse_female_rank20 | 0.25 | 894/1024 | 87.30 | 85.13–89.21 | 1.34354 | 0.009873 |
| horse_female_rank20 | 0.5 | 1024/1024 | 100.00 | 99.63–100.00 | 2.19561 | 0.034361 |
| horse_female_rank20 | 1 | 1024/1024 | 100.00 | 99.63–100.00 | 4.36944 | 0.096835 |
| horse_female_rank20 | 2 | 1024/1024 | 100.00 | 99.63–100.00 | 7.25874 | 0.179870 |
| bird_exact_clutch | 0 | 48/1024 | 4.69 | 3.55–6.16 | 0.99983 | -0.000230 |
| bird_exact_clutch | 0.25 | 132/1024 | 12.89 | 10.98–15.08 | 1.01113 | 0.014875 |
| bird_exact_clutch | 0.5 | 447/1024 | 43.65 | 40.64–46.71 | 1.03436 | 0.045932 |
| bird_exact_clutch | 1 | 1019/1024 | 99.51 | 98.86–99.79 | 1.10697 | 0.142979 |
| bird_exact_clutch | 2 | 1024/1024 | 100.00 | 99.63–100.00 | 1.21595 | 0.288649 |
| bird_exact_clutch_hatch | 0 | 49/1024 | 4.79 | 3.64–6.27 | 0.99988 | -0.000213 |
| bird_exact_clutch_hatch | 0.25 | 98/1024 | 9.57 | 7.92–11.53 | 1.00780 | 0.013441 |
| bird_exact_clutch_hatch | 0.5 | 322/1024 | 31.45 | 28.68–34.35 | 1.02666 | 0.045916 |
| bird_exact_clutch_hatch | 1 | 938/1024 | 91.60 | 89.74–93.15 | 1.07540 | 0.129872 |
| bird_exact_clutch_hatch | 2 | 1024/1024 | 100.00 | 99.63–100.00 | 1.14403 | 0.248098 |

At sigma=.25 the horse panel exceeds its reference in 87.30% versus 12.89% bird and 9.57% hatch-conditioned bird trials. At sigma=.5 the fractions are 100%, 43.65%, 31.45%. At sigma=1 they reach 100%, 99.51%, 91.60%. All sigma=2 trials exceed; 1024/1024 does not mean a guaranteed 100% underlying probability. Monte Carlo intervals concern simulated trials conditional on a finite calibration cutoff, not sampling uncertainty over real populations. The common score model imposes identical marginal latent utility amplitudes, not equal K or biological effects. For instance sigma=.5 yields mean K .03436 horse versus .04593 bird, yet the horse exceedance rate is larger. This distinguishes structure-dependent amplification from sensitivity.

## Deterministic transport of the observed horse K

Using the previously measured horse K=.1154246203, the identity 1+L*K gives 5.016304 horse, 1.086355 bird, 1.067008 hatch-conditioned bird. These are scalar substitutions, not actual feasible allocations, estimated alternative effects, or a simulation of a shared K. The bird cutoffs of 1.037804 and 1.038903 are below those substituted ratios. This only gives scale context; it does not establish the probability of detecting a hypothetical fixed K or test the real bird data against a horse effect. Do not invert the synthetic sensitivity curve to estimate a real sigma. The original T/V ceiling and observed PR179 G null remain intact.

## Interpretation

Family architecture and fixed allocation margins can make weak family-associated signals much more visible in the managed horse data than in the independent recorded bird nesting data. In this specific synthetic mechanism, strong hypothetical score amplitudes remain detectable on the bird designs. Therefore structural limitation is not a universal explanation for all non-detections. Real stage effects, spatial and family dependence, recruitment ascertainment, group labels, inclusion, and alternative mechanisms differ across studies; neither a species/management effect nor absence of real bird family selection has been tested. Do not present synthetic sensitivities as empirical confidence intervals, estimated genetic effects, or the power of the original G test. Keep the empirical bird null (PR179), descriptive structural result (PR180), and Japanese registry/rights and H3 HOLD. Close this calibration at the frozen amplitudes; no tuning to the observed K or additional simulated mechanisms to seek a favorable conclusion. Manuscript v0.20 and main unchanged; no submission.
