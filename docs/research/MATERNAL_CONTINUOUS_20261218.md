# Maternal co-entry with continuous performance adjustment

Exploratory follow-up to [the ownership stratification](MATERNAL_MANAGEMENT_20261218.md), 18 December 2026. [Analysis run](https://github.com/zuizui0223/keiba/actions/runs/50257876906) at 4f141b4d72bbd715bca2542de67b21a8c0a37d1a. Uses the same two verified archives and keeps all row and owner information private.

## Question

The rank20 × owner analysis left only four sister pairs with both outcomes movable. The continuous model increases overlap by assuming a shared smooth-scale performance relationship across owners. It cannot establish that this assumption is correct. The rank20 result and the uncertainty about birth farms remain.

The binary outcome is a link to one or more offspring racing at ages 2–3, born when the mare was aged 6–8. The main analysis uses the last matched racing owner at mare ages 2–4 (4,849 mares). Stable retains 4,678 mares with one observed owner label. The two samples overlap.

## Allocation model

For each owner, condition on the recorded number of positive mares. Each possible subset of that size receives weight proportional to exp(sum of selected linear predictors). The common predictor contains birth-year indicators, log qualifying starts and a continuous piecewise linear spline of one minus the mean field-normalized finishing rank. Main knots are the performance quartiles, with nine decile knots for sensitivity. Fit by conditional maximum likelihood. All-zero or all-one owners contribute fixed allocations.

A dynamic program sums the subset weights on a log scale. A reverse recursion gives inclusion probabilities q and the likelihood gradient. Each of 9,999 draws samples a whole allocation independently for each owner, retaining dependence among pairs that reuse mares or owners. The reported upper tails use a plus-one correction and fixed fitted coefficients. They are unadjusted exploratory model checks. They omit coefficient refitting, model uncertainty and unobserved farm heterogeneity.

For maternal sisters with distinct owners and sires and a variable outcome on both sides, the null joint probability is q_i q_j. The decomposition for positive indicators y and residuals r = y − q is

    y_i y_j − q_i q_j = r_i q_j + q_i r_j + r_i r_j.

The first two terms describe marginal deviations among the mares forming these pairs. The last term measures residual concordance, including two negatives. Its mean over this restricted pair set is the main diagnostic. Neither component is a causal fraction. The all-pair reference uses joint simulations because within-owner draws are dependent.

## Findings

| Sample and knots | All pairs observed / simulated mean | Restricted pairs | Restricted double positives / exact fitted mean | Marginal excess | Joint excess | Mean residual product | Upper tail for residual product |
|---|---:|---:|---:|---:|---:|---:|---:|
| last_main | 231 / 176.73 | 360 | 117 / 85.56 | 20.95 | 10.49 | 0.0291 | 0.0015 |
| last_fine | 231 / 176.50 | 360 | 117 / 85.64 | 20.63 | 10.73 | 0.0298 | 0.0009 |
| stable_main | 210 / 160.16 | 322 | 102 / 74.37 | 18.04 | 9.58 | 0.0298 | 0.0022 |
| stable_fine | 210 / 159.96 | 322 | 102 / 74.32 | 17.90 | 9.78 | 0.0304 | 0.0018 |

Of the 31.44 excess double positives in the main restricted set, 20.95 are attributable algebraically to marginal deviations and 10.49 to concordant residuals. The observed mean product 0.0291 exceeds the central 95% fitted reference (−0.0185 to 0.0189). Similar results under the stable-label restriction and denser knots support residual concordance under this model. A common unmodeled risk shift in sister families can also generate positive residual products. This does not identify direct sibling dependence, genetic transmission, or a farm-independent effect.

The model permits comparisons between mares whose performance differs within an owner. It therefore extends overlap by making a functional-form assumption. It does not reverse the sparse exact-stratum finding. Birth-farm linkage, actual breeding ownership and complete reproductive records remain unresolved.

Run scripts/check_maternal_continuous.py for 36 exhaustive small likelihood, derivative and shift checks plus simulation checks. Run scripts/ecology_maternal_continuous.py with the two verified archives as in PR184. All four shared identities for the excess and residual mean were independently recomputed from the logged aggregates.

<details><summary>Aggregate run output</summary>

```json
{
  "last_main": {
    "gradient": 0.000002139690744360322,
    "movable": 3680,
    "owners_movable": 422,
    "all_pairs": 953,
    "both": {
      "observed": 231,
      "mean": 176.73087308730874,
      "interval": [
        159,
        195
      ],
      "upper": 0.0001
    },
    "different_pairs": 360,
    "different_both": {
      "observed": 117,
      "mean": 85.52885288528853,
      "interval": [
        72,
        100
      ],
      "upper": 0.0001
    },
    "different_exact_mean": 85.56106622981902,
    "residual_product": {
      "observed": 0.02913617672716694,
      "mean": 0.00008096624865722434,
      "interval": [
        -0.018469103658418043,
        0.01893521614993645
      ],
      "upper": 0.0015
    },
    "linear_excess": 20.94991014840089,
    "joint_excess": 10.489023621780099
  },
  "last_fine": {
    "gradient": 0.000004920972516808675,
    "movable": 3680,
    "owners_movable": 422,
    "all_pairs": 953,
    "both": {
      "observed": 231,
      "mean": 176.5012501250125,
      "interval": [
        159,
        194
      ],
      "upper": 0.0001
    },
    "different_pairs": 360,
    "different_both": {
      "observed": 117,
      "mean": 85.55135513551355,
      "interval": [
        72,
        100
      ],
      "upper": 0.0001
    },
    "different_exact_mean": 85.64072688658193,
    "residual_product": {
      "observed": 0.029806226390977988,
      "mean": -0.00007656777152886087,
      "interval": [
        -0.018511223472639362,
        0.01870785482453301
      ],
      "upper": 0.0009
    },
    "linear_excess": 20.629031612665976,
    "joint_excess": 10.730241500752076
  },
  "stable_main": {
    "gradient": 0.0000050447316267687725,
    "movable": 3563,
    "owners_movable": 408,
    "all_pairs": 884,
    "both": {
      "observed": 210,
      "mean": 160.15771577157716,
      "interval": [
        143,
        177
      ],
      "upper": 0.0001
    },
    "different_pairs": 322,
    "different_both": {
      "observed": 102,
      "mean": 74.34773477347734,
      "interval": [
        62,
        88
      ],
      "upper": 0.0001
    },
    "different_exact_mean": 74.37486298511217,
    "residual_product": {
      "observed": 0.029763979950532267,
      "mean": 0.00002430673372117494,
      "interval": [
        -0.019264555628400192,
        0.019847329131504818
      ],
      "upper": 0.0022
    },
    "linear_excess": 18.041135470816428,
    "joint_excess": 9.58400154407139
  },
  "stable_fine": {
    "gradient": 0.000005304214460183365,
    "movable": 3563,
    "owners_movable": 408,
    "all_pairs": 884,
    "both": {
      "observed": 210,
      "mean": 159.96309630963097,
      "interval": [
        143,
        177
      ],
      "upper": 0.0001
    },
    "different_pairs": 322,
    "different_both": {
      "observed": 102,
      "mean": 74.26892689268927,
      "interval": [
        61,
        88
      ],
      "upper": 0.0002
    },
    "different_exact_mean": 74.31520319914073,
    "residual_product": {
      "observed": 0.030375522859983052,
      "mean": 0.00006137684147502179,
      "interval": [
        -0.019388139872647422,
        0.0199480189516343
      ],
      "upper": 0.0018
    },
    "linear_excess": 17.903878439944734,
    "joint_excess": 9.780918360914542
  }
}
```
</details>
