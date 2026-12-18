# Maternal co-entry conditional on racing ownership

Exploratory extension of [PR183](MATERNAL_COENTRY_20261218.md), 18 December 2026. The outcome is at least one linked offspring recorded racing at ages 2–3, born when the candidate mare was aged 6–8. These records cannot identify every breeding attempt, transfer of ownership or birth farm.

## Support and design

The original 4,981 candidates reproduce 246 double-positive pairs out of 973. The SHA-checked second archive supplies the racing owner. Reuse the PR151 event/runner join and its identity, context and finish checks, then attach owner by race ID and runner. The original join audit must agree. Owner labels are normalized for Unicode, case and whitespace. Identical labels may combine entities and spelling changes may split them.

The primary owner label is the last available matched owner at ages 2–4. This may differ from the owner at breeding. Of the 4,981 candidates, 132 lack a usable match. Among 4,849 linked candidates, 171 have multiple observed owner labels. The stable-label analysis removes those 171. One observed label does not guarantee that no ownership changes occurred.

Compare counts of maternal pairs with two positives. Fix positive totals within each listed stratum, drawing uniformly without replacement. Exact expectations use the hypergeometric joint probability within one cell or the product of probabilities across cells. Permutations keep shared daughters and three-sister families intact as a pair network. Intervals describe 9,999 reference allocations. Tails are upper, plus-one, exploratory and unadjusted. A variable pair can change double-positive status. Both movable means each member is in a nonconstant cell, a different criterion.

Rank20 retains PR183 birth year, qualifying start category and fine performance blocks formed before excluding missing owners. Adding owner to this design gives the closest comparison. The quartile sensitivity uses full-cohort performance quartiles, start categories 3–5, 6–10 and 11+, and birth year. It trades performance precision for overlap. The two designs answer different conditional questions. Conditioning can freeze observations, so changes in expected counts cannot be interpreted as proportions mediated by ownership.

## Results

| Owner definition | Conditioning or subset | Pairs | Variable | Both movable | Observed | Expected | Reference 95% | p |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| last | Original rank20 | 953 | 939 | 939 | 231 | 145.65 | 126–166 | 0.0001 |
| last | Rank20 + owner | 953 | 28 | 4 | 231 | 229.92 | 226–234 | 0.3901 |
| last | Owner only | 953 | 674 | 680 | 231 | 165.38 | 147–185 | 0.0001 |
| last | Owner + performance quartile | 953 | 421 | 334 | 231 | 182.43 | 166–199 | 0.0001 |
| last | Owner + quartile + starts + birth (Q) | 953 | 169 | 55 | 231 | 208.94 | 198–220 | 0.0001 |
| last | Q, different owners | 614 | 103 | 22 | 167 | 153.61 | 145–162 | 0.002 |
| last | Q, different owners and sires | 571 | 95 | 21 | 151 | 139.07 | 131–147 | 0.0034 |
| last | Q, both movable | 55 | 55 | 55 | 25 | 17.69 | 12–24 | 0.0134 |
| stable | Original rank20 | 884 | 867 | 867 | 210 | 131.35 | 113–150 | 0.0001 |
| stable | Rank20 + owner | 884 | 27 | 4 | 210 | 208.42 | 204–212 | 0.3007 |
| stable | Owner only | 884 | 622 | 633 | 210 | 151.63 | 134–170 | 0.0001 |
| stable | Owner + performance quartile | 884 | 390 | 318 | 210 | 163.37 | 148–179 | 0.0001 |
| stable | Owner + quartile + starts + birth (Q) | 884 | 156 | 52 | 210 | 188.72 | 178–199 | 0.0002 |
| stable | Q, different owners | 556 | 94 | 22 | 147 | 134.41 | 127–142 | 0.0013 |
| stable | Q, different owners and sires | 516 | 86 | 21 | 134 | 122.87 | 115–131 | 0.0031 |
| stable | Q, both movable | 52 | 52 | 52 | 25 | 17.17 | 11–23 | 0.0093 |

The fine design gives no detectable excess, with only four pairs where both statuses can change. In Q, 128 double positives are fixed. The 169 variable pairs yield 103 double positives against 80.94 expected. Of the excess of 22.06, 7.31 comes from the 55 pairs with both statuses movable and 14.75 from pairs with only one movable. Thus much of the count difference can reflect which mares in a cell have positive sisters. The different-owner and different-sire restriction retains an excess but cannot exclude a common farm.

## Sensitivity to missing farm data

For each pair, if both individual cell probabilities stay fixed at q_i and q_j, the probability of two positives cannot exceed min(q_i,q_j). Summing the difference between that ceiling and the reference joint probability gives a loose envelope on the shift in the **mean** from extra dependence alone. Over the 55 both-movable Q pairs the envelope is 8.53, exceeding the observed gap of 7.31. Even assigning maximal dependence to the largest capacities would require at least 41 pairs to shift the mean by this amount. This is a mathematical scenario, not an estimate of shared farms or the number needed to change a p-value. Joint attainability is not assumed.

For the full Q contrast the same envelope is smaller than the observed gap because fixed members have zero capacity. Actual farm differences can also change individual probabilities within owner cells, violating the fixed-probability premise. No upper bound on general farm confounding follows. A common farm label for all horses leaves Q unchanged, while a distinct label per horse fixes every outcome. Neither hypothetical allocation identifies actual farms. Farm-adjusted persistence remains unresolved.

## Farm data status and replication

[Verified source headers](https://github.com/zuizui0223/keiba/actions/runs/50255735114) show no breeder or farm field in either race file. The [additional CSV screen](https://github.com/zuizui0223/keiba/actions/runs/50256236359) and [pedigree dictionary check](https://github.com/zuizui0223/keiba/actions/runs/50256336084) supplied no usable farm crosswalk. These are limited screens. The dictionary check followed a size-limited archive download. No farm IDs were imputed from owners, trainers or dam labels.

[Owner run](https://github.com/zuizui0223/keiba/actions/runs/50255966284) and [extended run](https://github.com/zuizui0223/keiba/actions/runs/50256463148) use the same source and seed. Run scripts/ecology_maternal_management.py with the original verified archives at tmp/private/old.zip and tmp/private/new.zip. Keep inputs private. The default GitHub workflow has no registration data.

A local, unexecuted real-data option uses the [TARGET progeny CSV specification](https://targetfaq.jra-van.jp/faq/detail?category=48&id=703&site=SVKNEGBV). Supply a headed export and an independently verified crosswalk with columns 生産者 and birth_farm_id. Short breeder labels alone do not establish physical farm identity. Omit ambiguous mappings. From a private working directory containing the verified archives, run:

```sh
python scripts/ecology_private_birth_farm_link.py register.csv verified_crosswalk.csv
python scripts/ecology_maternal_management.py
```

The linker requires unique registration and name, birth year, sire and dam agreement for females. It refuses to overwrite an existing link file. Only synthetic linkage checks have run. The optional analysis compares identical covered candidates with and without added farm strata and reports different-farm pairs. Recheck overlap before interpreting those results. The candidate's own birth farm may differ from her later breeding farm.

Both executions agreed on every shared aggregate. A local exhaustive check verified analytic expectations and variable-pair counts for 25 synthetic configurations.

<details><summary>Extended run aggregate JSON</summary>

```json
{
  "LANE last": {
    "n": 4849,
    "positive": 1766,
    "owners": 1080,
    "same_owner_pairs": 339,
    "same_owner_both": 64,
    "rank20": {
      "pair_cap": 113.49342381102073,
      "min_linked_pairs": 514,
      "excess": 85.3462660882825,
      "cells": 253,
      "movable_horses": 4792,
      "pairs": 953,
      "both_movable": 939,
      "variable_pairs": 939,
      "observed": 231,
      "expected": 145.6537339117175,
      "variable_observed": 231,
      "variable_expected": 145.65373391171747,
      "sd": 10.013117828284221,
      "reference95": [
        126,
        166
      ],
      "upper": 0.0001
    },
    "rank20_different": {
      "pair_cap": 75.31198002764766,
      "min_linked_pairs": 492,
      "excess": 70.19003914603186,
      "cells": 253,
      "movable_horses": 4792,
      "pairs": 614,
      "both_movable": 606,
      "variable_pairs": 606,
      "observed": 167,
      "expected": 96.80996085396814,
      "variable_observed": 167,
      "variable_expected": 96.80996085396814,
      "sd": 8.349977817257267,
      "reference95": [
        81,
        114
      ],
      "upper": 0.0001
    },
    "rank20_different_sire_owner": {
      "pair_cap": 70.09275702137323,
      "min_linked_pairs": 416,
      "excess": 61.99659873349668,
      "cells": 253,
      "movable_horses": 4792,
      "pairs": 571,
      "both_movable": 566,
      "variable_pairs": 566,
      "observed": 151,
      "expected": 89.00340126650332,
      "variable_observed": 151,
      "variable_expected": 89.00340126650332,
      "sd": 7.966166436055633,
      "reference95": [
        73,
        104.04999999999927
      ],
      "upper": 0.0001
    },
    "rank20_owner": {
      "pair_cap": 0.9166666666666667,
      "min_linked_pairs": null,
      "excess": 1.0833333333333428,
      "cells": 4638,
      "movable_horses": 131,
      "pairs": 953,
      "both_movable": 4,
      "variable_pairs": 28,
      "observed": 231,
      "expected": 229.91666666666666,
      "variable_observed": 15,
      "variable_expected": 13.916666666666666,
      "sd": 2.1284949219628544,
      "reference95": [
        226,
        234
      ],
      "upper": 0.3901
    },
    "owner": {
      "pair_cap": 120.60400479687182,
      "min_linked_pairs": 263,
      "excess": 65.61901178824277,
      "cells": 1080,
      "movable_horses": 3680,
      "pairs": 953,
      "both_movable": 680,
      "variable_pairs": 674,
      "observed": 231,
      "expected": 165.38098821175723,
      "variable_observed": 222,
      "variable_expected": 156.38098821175723,
      "sd": 9.615416649470069,
      "reference95": [
        147,
        185
      ],
      "upper": 0.0001
    },
    "owner_quartile": {
      "pair_cap": 49.63842847942138,
      "min_linked_pairs": 307,
      "excess": 48.57225367303303,
      "cells": 2112,
      "movable_horses": 2386,
      "pairs": 953,
      "both_movable": 334,
      "variable_pairs": 421,
      "observed": 231,
      "expected": 182.42774632696697,
      "variable_observed": 197,
      "variable_expected": 148.42774632696697,
      "sd": 8.244693210391581,
      "reference95": [
        166,
        199
      ],
      "upper": 0.0001
    },
    "owner_quartile_different": {
      "pair_cap": 22.345068411001524,
      "min_linked_pairs": null,
      "excess": 34.89490682368245,
      "cells": 2112,
      "movable_horses": 2386,
      "pairs": 614,
      "both_movable": 177,
      "variable_pairs": 284,
      "observed": 167,
      "expected": 132.10509317631755,
      "variable_observed": 142,
      "variable_expected": 107.10509317631752,
      "sd": 6.961894017362093,
      "reference95": [
        119,
        146
      ],
      "upper": 0.0001
    },
    "owner_quartile_different_sire_owner": {
      "pair_cap": 20.54134175878133,
      "min_linked_pairs": null,
      "excess": 30.02993618668887,
      "cells": 2112,
      "movable_horses": 2386,
      "pairs": 571,
      "both_movable": 164,
      "variable_pairs": 263,
      "observed": 151,
      "expected": 120.97006381331113,
      "variable_observed": 128,
      "variable_expected": 97.97006381331111,
      "sd": 6.682510350336693,
      "reference95": [
        108,
        134
      ],
      "upper": 0.0001
    },
    "owner_quartile_starts_birth": {
      "pair_cap": 8.531938339438339,
      "min_linked_pairs": null,
      "excess": 22.059288766788768,
      "cells": 3723,
      "movable_horses": 837,
      "pairs": 953,
      "both_movable": 55,
      "variable_pairs": 169,
      "observed": 231,
      "expected": 208.94071123321123,
      "variable_observed": 103,
      "variable_expected": 80.94071123321123,
      "sd": 5.667014445843186,
      "reference95": [
        198,
        220
      ],
      "upper": 0.0001
    },
    "owner_quartile_starts_birth_different": {
      "pair_cap": 3.355686813186813,
      "min_linked_pairs": null,
      "excess": 13.386272893772912,
      "cells": 3723,
      "movable_horses": 837,
      "pairs": 614,
      "both_movable": 22,
      "variable_pairs": 103,
      "observed": 167,
      "expected": 153.6137271062271,
      "variable_observed": 65,
      "variable_expected": 51.6137271062271,
      "sd": 4.33099785048443,
      "reference95": [
        145,
        162
      ],
      "upper": 0.002
    },
    "owner_quartile_starts_birth_different_sire_owner": {
      "pair_cap": 3.1056868131868134,
      "min_linked_pairs": null,
      "excess": 11.926749084249082,
      "cells": 3723,
      "movable_horses": 837,
      "pairs": 571,
      "both_movable": 21,
      "variable_pairs": 95,
      "observed": 151,
      "expected": 139.07325091575092,
      "variable_observed": 59,
      "variable_expected": 47.07325091575091,
      "sd": 4.189647884291397,
      "reference95": [
        131,
        147
      ],
      "upper": 0.0034
    },
    "both_free": {
      "pair_cap": 8.531938339438339,
      "min_linked_pairs": 41,
      "excess": 7.306541514041513,
      "cells": 3723,
      "movable_horses": 837,
      "pairs": 55,
      "both_movable": 55,
      "variable_pairs": 55,
      "observed": 25,
      "expected": 17.693458485958487,
      "variable_observed": 25,
      "variable_expected": 17.693458485958487,
      "sd": 3.088794906656727,
      "reference95": [
        12,
        24
      ],
      "upper": 0.0134
    }
  },
  "LANE stable": {
    "n": 4678,
    "positive": 1685,
    "owners": 1038,
    "same_owner_pairs": 328,
    "same_owner_both": 63,
    "rank20": {
      "pair_cap": 105.60742902668946,
      "min_linked_pairs": 471,
      "excess": 78.64939791950974,
      "cells": 253,
      "movable_horses": 4604,
      "pairs": 884,
      "both_movable": 867,
      "variable_pairs": 867,
      "observed": 210,
      "expected": 131.35060208049026,
      "variable_observed": 210,
      "variable_expected": 131.35060208049026,
      "sd": 9.568980764058347,
      "reference95": [
        113,
        150
      ],
      "upper": 0.0001
    },
    "rank20_different": {
      "pair_cap": 68.29248624451591,
      "min_linked_pairs": 434,
      "excess": 62.690743529886205,
      "cells": 253,
      "movable_horses": 4604,
      "pairs": 556,
      "both_movable": 548,
      "variable_pairs": 548,
      "observed": 147,
      "expected": 84.3092564701138,
      "variable_observed": 147,
      "variable_expected": 84.30925647011381,
      "sd": 7.794435980808327,
      "reference95": [
        69,
        100
      ],
      "upper": 0.0001
    },
    "rank20_different_sire_owner": {
      "pair_cap": 63.52979854473095,
      "min_linked_pairs": 385,
      "excess": 56.774594357793035,
      "cells": 253,
      "movable_horses": 4604,
      "pairs": 516,
      "both_movable": 511,
      "variable_pairs": 511,
      "observed": 134,
      "expected": 77.22540564220697,
      "variable_observed": 134,
      "variable_expected": 77.22540564220697,
      "sd": 7.456066651395541,
      "reference95": [
        63,
        92
      ],
      "upper": 0.0001
    },
    "rank20_owner": {
      "pair_cap": 0.9166666666666667,
      "min_linked_pairs": null,
      "excess": 1.5833333333333428,
      "cells": 4473,
      "movable_horses": 127,
      "pairs": 884,
      "both_movable": 4,
      "variable_pairs": 27,
      "observed": 210,
      "expected": 208.41666666666666,
      "variable_observed": 15,
      "variable_expected": 13.416666666666666,
      "sd": 2.064138394307779,
      "reference95": [
        204,
        212
      ],
      "upper": 0.3007
    },
    "owner": {
      "pair_cap": 113.03988077119897,
      "min_linked_pairs": 228,
      "excess": 58.3653711739172,
      "cells": 1038,
      "movable_horses": 3563,
      "pairs": 884,
      "both_movable": 633,
      "variable_pairs": 622,
      "observed": 210,
      "expected": 151.6346288260828,
      "variable_observed": 201,
      "variable_expected": 142.6346288260828,
      "sd": 9.23644805871979,
      "reference95": [
        134,
        170
      ],
      "upper": 0.0001
    },
    "owner_quartile": {
      "pair_cap": 47.579378204674384,
      "min_linked_pairs": 292,
      "excess": 46.62603647974731,
      "cells": 2029,
      "movable_horses": 2315,
      "pairs": 884,
      "both_movable": 318,
      "variable_pairs": 390,
      "observed": 210,
      "expected": 163.3739635202527,
      "variable_observed": 182,
      "variable_expected": 135.3739635202527,
      "sd": 7.90635969455088,
      "reference95": [
        148,
        179
      ],
      "upper": 0.0001
    },
    "owner_quartile_different": {
      "pair_cap": 20.701255447252716,
      "min_linked_pairs": null,
      "excess": 32.64821077350486,
      "cells": 2029,
      "movable_horses": 2315,
      "pairs": 556,
      "both_movable": 165,
      "variable_pairs": 255,
      "observed": 147,
      "expected": 114.35178922649514,
      "variable_observed": 127,
      "variable_expected": 94.35178922649514,
      "sd": 6.556034857197895,
      "reference95": [
        101,
        127
      ],
      "upper": 0.0001
    },
    "owner_quartile_different_sire_owner": {
      "pair_cap": 18.897528795032525,
      "min_linked_pairs": null,
      "excess": 28.11657346984458,
      "cells": 2029,
      "movable_horses": 2315,
      "pairs": 516,
      "both_movable": 152,
      "variable_pairs": 235,
      "observed": 134,
      "expected": 105.88342653015542,
      "variable_observed": 114,
      "variable_expected": 85.88342653015542,
      "sd": 6.216333877370722,
      "reference95": [
        94,
        118
      ],
      "upper": 0.0001
    },
    "owner_quartile_starts_birth": {
      "pair_cap": 8.05693833943834,
      "min_linked_pairs": null,
      "excess": 21.28428876678879,
      "cells": 3587,
      "movable_horses": 807,
      "pairs": 884,
      "both_movable": 52,
      "variable_pairs": 156,
      "observed": 210,
      "expected": 188.7157112332112,
      "variable_observed": 97,
      "variable_expected": 75.71571123321122,
      "sd": 5.349254605907492,
      "reference95": [
        178,
        199
      ],
      "upper": 0.0002
    },
    "owner_quartile_starts_birth_different": {
      "pair_cap": 3.355686813186813,
      "min_linked_pairs": null,
      "excess": 12.5862728937729,
      "cells": 3587,
      "movable_horses": 807,
      "pairs": 556,
      "both_movable": 22,
      "variable_pairs": 94,
      "observed": 147,
      "expected": 134.4137271062271,
      "variable_observed": 60,
      "variable_expected": 47.41372710622711,
      "sd": 4.020793726961274,
      "reference95": [
        127,
        142
      ],
      "upper": 0.0013
    },
    "owner_quartile_starts_birth_different_sire_owner": {
      "pair_cap": 3.1056868131868134,
      "min_linked_pairs": null,
      "excess": 11.12674908424907,
      "cells": 3587,
      "movable_horses": 807,
      "pairs": 516,
      "both_movable": 21,
      "variable_pairs": 86,
      "observed": 134,
      "expected": 122.87325091575093,
      "variable_observed": 54,
      "variable_expected": 42.87325091575091,
      "sd": 3.8879700887634296,
      "reference95": [
        115,
        131
      ],
      "upper": 0.0031
    },
    "both_free": {
      "pair_cap": 8.05693833943834,
      "min_linked_pairs": 49,
      "excess": 7.831541514041511,
      "cells": 3587,
      "movable_horses": 807,
      "pairs": 52,
      "both_movable": 52,
      "variable_pairs": 52,
      "observed": 25,
      "expected": 17.16845848595849,
      "variable_observed": 25,
      "variable_expected": 17.16845848595849,
      "sd": 3.057260743734921,
      "reference95": [
        11,
        23
      ],
      "upper": 0.0093
    }
  },
  "AUDIT": {
    "base": {
      "pair_cap": 118.99738801891947,
      "min_linked_pairs": 535,
      "excess": 89.96238384181004,
      "cells": 253,
      "movable_horses": 4942,
      "pairs": 973,
      "both_movable": 961,
      "variable_pairs": 961,
      "observed": 246,
      "expected": 156.03761615818996,
      "variable_observed": 246,
      "variable_expected": 156.03761615818996,
      "sd": 10.346720112812195,
      "reference95": [
        136,
        177
      ],
      "upper": 0.0001
    },
    "missing": 132,
    "changes": 171
  }
}
```
</details>
