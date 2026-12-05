# Joint-fit sensitivity of same-support lineage associations
2026-12-04 JST. [Frozen protocol](JOINT_LINEAGE_CROSS_ENDPOINT_PROTOCOL_20261204.md); [successful run](https://github.com/zuizui0223/keiba/actions/runs/47276908247); [aggregate receipt](../evidence/joint-lineage-cross-endpoint-20261204.json). Exact PR160 fold and pooled loss/gain replay, all earlier input gates and group-encoding/convex-objective/ratio oracles passed.

Same recorded sire-group support, identical individual/context/history features and held-out cohorts. Joint Gaussian ridge for assessment and Bernoulli ridge for observed racing-offspring entry replace sequential offsets. Fractional squared-error gain expressed in percent; paired difference (entry minus assessment) in percentage points. Conditional cluster intervals resample the same fixed fitted test losses, not refitting or crossed-family dependence.

| Prior depth | Role | Group penalty | Features | N | Assessment (%) | Entry (%) | Difference (pp) | Conditional sire 95% difference (pp) | Entry conditional sire 95% (%) |
|---|---|---|---|---:|---:|---:|---:|---|---|
| 2 | male | 2 | all | HOLD 2/3 | — | — | — | — | — |
| 2 | male | 10 | all | HOLD 2/3 | — | — | — | — | — |
| 2 | male | 50 | all | HOLD 2/3 | — | — | — | — | — |
| 2 | female | 2 | C | 2870 | 2.081 | 7.009 | 4.928 | [0.910, 9.238] | [2.142, 12.472] |
| 2 | female | 2 | CP | 2870 | 1.504 | 5.909 | 4.405 | [0.478, 8.256] | [1.655, 10.693] |
| 2 | female | 2 | CQ | 2870 | -1.557 | 3.718 | 5.275 | [2.164, 8.890] | [0.581, 7.464] |
| 2 | female | 2 | CPQ | 2870 | -1.016 | 3.629 | 4.646 | [1.545, 8.152] | [0.458, 7.326] |
| 2 | female | 10 | C | 2870 | 2.965 | 6.063 | 3.098 | [-0.042, 6.462] | [2.307, 10.499] |
| 2 | female | 10 | CP | 2870 | 2.342 | 5.004 | 2.662 | [-0.322, 5.582] | [1.828, 8.779] |
| 2 | female | 10 | CQ | 2870 | -0.514 | 3.304 | 3.817 | [1.553, 6.452] | [0.942, 6.031] |
| 2 | female | 10 | CPQ | 2870 | -0.073 | 3.197 | 3.270 | [1.055, 5.670] | [0.956, 5.814] |
| 2 | female | 50 | C | 2870 | 3.010 | 2.858 | -0.151 | [-1.880, 1.613] | [0.999, 5.030] |
| 2 | female | 50 | CP | 2870 | 2.507 | 2.254 | -0.254 | [-1.880, 1.375] | [0.800, 3.971] |
| 2 | female | 50 | CQ | 2870 | 0.339 | 1.480 | 1.141 | [0.165, 2.247] | [0.488, 2.653] |
| 2 | female | 50 | CPQ | 2870 | 0.633 | 1.411 | 0.778 | [-0.165, 1.781] | [0.459, 2.519] |
| 3 | male | 2 | all | HOLD 2/3 | — | — | — | — | — |
| 3 | male | 10 | all | HOLD 2/3 | — | — | — | — | — |
| 3 | male | 50 | all | HOLD 2/3 | — | — | — | — | — |
| 3 | female | 2 | C | 1943 | 2.548 | 6.021 | 3.474 | [0.067, 6.854] | [1.476, 10.870] |
| 3 | female | 2 | CP | 1943 | -0.563 | 4.209 | 4.772 | [1.048, 8.313] | [0.445, 8.281] |
| 3 | female | 2 | CQ | 1943 | -3.783 | 2.466 | 6.248 | [3.680, 9.388] | [-0.488, 5.758] |
| 3 | female | 2 | CPQ | 1943 | -3.101 | 2.484 | 5.586 | [2.551, 8.704] | [-0.329, 5.605] |
| 3 | female | 10 | C | 1943 | 3.489 | 5.062 | 1.574 | [-1.218, 4.185] | [1.741, 8.669] |
| 3 | female | 10 | CP | 1943 | 0.815 | 3.594 | 2.779 | [-0.060, 5.412] | [1.071, 6.401] |
| 3 | female | 10 | CQ | 1943 | -2.028 | 2.363 | 4.392 | [2.690, 6.485] | [0.520, 4.522] |
| 3 | female | 10 | CPQ | 1943 | -1.438 | 2.328 | 3.766 | [1.592, 5.995] | [0.515, 4.370] |
| 3 | female | 50 | C | 1943 | 3.139 | 2.141 | -0.998 | [-2.751, 0.676] | [0.765, 3.638] |
| 3 | female | 50 | CP | 1943 | 1.436 | 1.470 | 0.033 | [-1.481, 1.412] | [0.506, 2.534] |
| 3 | female | 50 | CQ | 1943 | -0.344 | 0.982 | 1.326 | [0.514, 2.271] | [0.281, 1.786] |
| 3 | female | 50 | CPQ | 1943 | -0.046 | 0.948 | 0.994 | [-0.064, 2.070] | [0.293, 1.676] |

Primary female k=3, CP, lambda2: 1,943 candidates, 943 observed positives, 51 recorded sire groups. Joint assessment gain -.005629, entry .042094, paired difference .047724 [.010483,.083131] conditional sire and [.013068,.082338] conditional dam. All three cohort point contrasts positive (.060935,.061740,.014604); 2010 conditional sire interval includes zero. Entry alone .042094 [.004453,.082807]; assessment alone unresolved. Sequential contrast .035336; paired joint-minus-sequential .012387 [−.007130,.035872] unresolved; not evidence of equivalence or superiority of joint fit. At lambda10 joint CP difference .027792 [−.000598,.054123]; lambda50 .000332 [−.014810,.014116]. Entry CP fractional gains at 2/10/50 all have positive conditional sire intervals. Shorter depth k=2 CP: .044051 [.004780,.082556] at lambda2, .026617 [−.003222,.055818] at lambda10, −.002537 [−.018799,.013754] at lambda50. Thus primary result survives joint fitting, but contrast is penalty-sensitive.

CPQ k3: paired joint differences .055858 [.025508,.087038], .037662 [.015920,.059954], .009943 [−.000641,.020704] for penalties 2/10/50. Entry gain alone is unresolved at lambda2, positive at 10/50. k2 CPQ difference positive at 2/10 but interval crosses zero at 50. Male pooled all HOLD: four supported entry positives in 2010. No direct sex contrast.

## Interpretation
The central female CP contrast is robust to switching from sequential to joint estimation at lambda2, not to arbitrary shrinkage. A common numeric penalty does not imply equal shrinkage in Gaussian and Bernoulli objectives. For a single group offset conditional on fixed other coefficients, Gaussian curvature is n_g while Bernoulli curvature is sum p_i(1-p_i), <=n_g/4. At the same lambda, logistic offsets generally receive stronger relative local shrinkage. Joint feature collinearity, fitted outcomes and training support also matter. Therefore the lambda50 result cannot establish equality of underlying family association. Retain all lanes and distinguish model-dependent fractional gain from information quantities or genetic effects. A separately frozen curvature-scaled sensitivity can calibrate nominal local shrinkage on training-only baseline probabilities, without tuning on test outcomes; this is not exact joint effective degrees-of-freedom matching. No independent replication, verified quote timing, actual reproductive census, or permission clearance. No main merge or submission.
