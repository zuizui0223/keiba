# Maternal concordance across breeder records

18 December 2026 JST. Follow-up to [the continuous owner analysis](MATERNAL_CONTINUOUS_20261218.md). [Reproducible run](https://github.com/zuizui0223/keiba/actions/runs/50271206929), commit 0fdebc5ebf5d831958d8d808d9dc4700ed85a6a5.

## Linkage and estimand

The original source IDs did not support profile linkage. The [field audit](https://github.com/zuizui0223/keiba/actions/runs/50269521076) identified a separate [2010–2025 race archive](https://www.kaggle.com/datasets/noriyukifurufuru/japan-horse-racing-2010-2025) with usable IDs. Match normalized name and birth year to a unique registration ID with race-year support at ages 2–4. Reject ambiguous keys in either direction. No outcome data from the external register enter the model.

Limit lookups to maternal pairs with different sires and racing owners, both in owner groups with variable status. Use [Keiba Lab](https://www.keibalab.jp/db/horse/2009106253/) public horse profiles at /db/horse/{registration number}/. Require the cohort prefix, normalized name and birth year, female description and dam name. Extract the linked breeder code, normalized label and locality. Ignore company suffixes and spacing when comparing names. Count different codes with identical normalized names as ambiguous. Require different codes AND names for the main subset. Also require differing reported localities in a sensitivity check. The same code is a shared breeder. Unavailable links never count as different. No raw profiles or horse-level results are committed. Public profiles may change.

A breeder code refers to a recorded producer. A producer can operate multiple sites, related businesses can have different codes, and a mare may later breed elsewhere. Locality is a separate check on spatial separation. This design cannot certify physical sites or identify genetic effects.

The outcome is a link to a racing offspring observed at ages 2–3 born when the mare was aged 6–8. Zero includes missing links. The owner is the last matched racing owner at mare ages 2–4. Stable restricts to one observed owner label. Hold the PR185 conditional model and the 9,999 joint draws fixed for each lane and subset pairs after fitting. Every owner's total is fixed. Birth indicators, log starts and piecewise linear performance with quartile or decile knots estimate individual probabilities q. No farm outcomes enter estimation.

The primary statistic is mean (y_i − q_i)(y_j − q_j), evaluated on different breeders under the last-owner quartile-knot model. Also report raw agreement (two positives or two negatives), double positives, and one pair per dam by first archive-order pair. Reference bands are the central 95% of fitted allocations. One-sided upper tails are exploratory plus-one estimates without coefficient refitting. Shared breeders and different breeders may differ in composition. Separate tails do not test a between-group difference.

## Results

413 of 648 mares passed all checks. The remaining 235 did not match the prescribed maternal name pattern, which can include differences in formatting or language. Of 360 pairs, 210 had a common code, 15 had distinct codes and labels, two had distinct codes with the same normalized label, and 133 lacked a verified link. The primary comparison covers just 4.17% of the original pairs.

| Last-owner main | Pairs | Dams | Both recorded | Both unrecorded | Agreement / reference mean | Agreement upper tail | Residual product | Product upper tail |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 360 | 305 | 117 | 115 | 232 / 189.42 | 0.0001 | 0.0291 | 0.0015 |
| same | 210 | 180 | 56 | 79 | 135 / 109.18 | 0.0003 | 0.0330 | 0.0051 |
| different | 15 | 13 | 1 | 9 | 10 / 8.33 | 0.2614 | 0.0516 | 0.1199 |
| different_area | 7 | 7 | 1 | 6 | 7 / 4.13 | 0.0192 | 0.1194 | 0.0378 |

The primary residual product was positive but inconclusive. One pair per dam gave 0.0384 (upper tail 0.1886), finer knots 0.0530 (0.1092), and stable owners 0.0337 (0.2471, 12 pairs). The apparent agreement is dominated by joint non-recording. Only one pair had two positives versus 2.09 expected. The seven different-locality pairs are a nested exploratory subset with six double negatives. This result cannot establish a general effect or a difference between breeder groups.

Linkage is selective. The 135 unresolved or ambiguous pairs had 60 double positives by subtraction, compared with 57 among 225 classified pairs. Extrapolating the complete-case result would be unsafe. No-record status does not demonstrate absence of reproduction.

The registration archive SHA256 was d520706123c42b92b256c406c8edbb9898150ddfe38457e26a8c579e323cb0c1. Synthetic parser and partition checks are in scripts/check_maternal_farm_link.py. The original 360-pair residual product was recovered. The profile source is live and no private crosswalk is distributed.

<details><summary>Aggregate run results</summary>

```json
{
  "lastmain": {
    "support": {
      "same": 210,
      "different_area": 7,
      "unknown": 133,
      "ambiguous": 2,
      "different_other": 8
    },
    "different": {
      "n": 15,
      "dams": 13,
      "agreement": {
        "observed": 10,
        "mean": 8.331433143314332,
        "interval": [
          5,
          12
        ],
        "upper": 0.2614
      },
      "both": {
        "observed": 1,
        "mean": 2.0795079507950796,
        "interval": [
          0,
          5
        ],
        "upper": 0.9129
      },
      "expected": 2.091535923911292,
      "product": {
        "observed": 0.051588195357511975,
        "mean": 0.00009074711459137845,
        "interval": [
          -0.08529406388950313,
          0.08912912907839682
        ],
        "upper": 0.1199
      },
      "one_per_dam": {
        "observed": 0.038396656379104555,
        "mean": -0.0000817227868229027,
        "interval": [
          -0.08891635804211202,
          0.09229204245985394
        ],
        "upper": 0.1886
      }
    },
    "different_area": {
      "n": 7,
      "dams": 7,
      "agreement": {
        "observed": 7,
        "mean": 4.128812881288129,
        "interval": [
          2,
          6
        ],
        "upper": 0.0192
      },
      "both": {
        "observed": 1,
        "mean": 1.3364336433643365,
        "interval": [
          0,
          3
        ],
        "upper": 0.8142
      },
      "expected": 1.3552176254247446,
      "product": {
        "observed": 0.1193768032958593,
        "mean": -0.000481380076052824,
        "interval": [
          -0.12668882065531675,
          0.13379859977258046
        ],
        "upper": 0.0378
      },
      "one_per_dam": {
        "observed": 0.1193768032958593,
        "mean": -0.000481380076052824,
        "interval": [
          -0.12668882065531675,
          0.13379859977258046
        ],
        "upper": 0.0378
      }
    },
    "same": {
      "n": 210,
      "dams": 180,
      "agreement": {
        "observed": 135,
        "mean": 109.17871787178719,
        "interval": [
          96,
          123
        ],
        "upper": 0.0003
      },
      "both": {
        "observed": 56,
        "mean": 43.14581458145815,
        "interval": [
          33,
          54
        ],
        "upper": 0.0127
      },
      "expected": 43.154675776015885,
      "product": {
        "observed": 0.03298210417609596,
        "mean": 0.0002345385588730609,
        "interval": [
          -0.023659082912903105,
          0.024691034178216026
        ],
        "upper": 0.0051
      },
      "one_per_dam": {
        "observed": 0.04394160353299749,
        "mean": 0.0002533396725458306,
        "interval": [
          -0.026126078241993183,
          0.0267168371004735
        ],
        "upper": 0.0007
      }
    },
    "all": {
      "n": 360,
      "dams": 305,
      "agreement": {
        "observed": 232,
        "mean": 189.42224222422243,
        "interval": [
          172,
          208
        ],
        "upper": 0.0001
      },
      "both": {
        "observed": 117,
        "mean": 85.52885288528853,
        "interval": [
          72,
          100
        ],
        "upper": 0.0001
      },
      "expected": 85.56106622981899,
      "product": {
        "observed": 0.029136176727166927,
        "mean": 0.00008096624865722587,
        "interval": [
          -0.018469103658418033,
          0.018935216149936453
        ],
        "upper": 0.0015
      },
      "one_per_dam": {
        "observed": 0.03599326557890889,
        "mean": 0.00008844343125610932,
        "interval": [
          -0.02004828539689734,
          0.02032710839676132
        ],
        "upper": 0.0003
      }
    }
  },
  "lastfine": {
    "support": {
      "same": 210,
      "different_area": 7,
      "unknown": 133,
      "ambiguous": 2,
      "different_other": 8
    },
    "different": {
      "n": 15,
      "dams": 13,
      "agreement": {
        "observed": 10,
        "mean": 8.23942394239424,
        "interval": [
          5,
          12
        ],
        "upper": 0.2448
      },
      "both": {
        "observed": 1,
        "mean": 2.0454045404540455,
        "interval": [
          0,
          5
        ],
        "upper": 0.9076
      },
      "expected": 2.0679976503283335,
      "product": {
        "observed": 0.053049765327927136,
        "mean": -0.00041176967015566364,
        "interval": [
          -0.08379101742935066,
          0.08616847290560871
        ],
        "upper": 0.1092
      },
      "one_per_dam": {
        "observed": 0.04078926659684634,
        "mean": -0.000623503239018041,
        "interval": [
          -0.08726467814980018,
          0.08984197451768564
        ],
        "upper": 0.1681
      }
    },
    "different_area": {
      "n": 7,
      "dams": 7,
      "agreement": {
        "observed": 7,
        "mean": 4.087908790879088,
        "interval": [
          2,
          6
        ],
        "upper": 0.0173
      },
      "both": {
        "observed": 1,
        "mean": 1.3586358635863587,
        "interval": [
          0,
          3
        ],
        "upper": 0.8235
      },
      "expected": 1.3781616600982547,
      "product": {
        "observed": 0.11817422691922551,
        "mean": -0.0007559139126751697,
        "interval": [
          -0.12711899898502896,
          0.13390713719885589
        ],
        "upper": 0.037
      },
      "one_per_dam": {
        "observed": 0.11817422691922551,
        "mean": -0.0007559139126751697,
        "interval": [
          -0.12711899898502896,
          0.13390713719885589
        ],
        "upper": 0.037
      }
    },
    "same": {
      "n": 210,
      "dams": 180,
      "agreement": {
        "observed": 135,
        "mean": 110.01090109010902,
        "interval": [
          97,
          124
        ],
        "upper": 0.0003
      },
      "both": {
        "observed": 56,
        "mean": 43.16981698169817,
        "interval": [
          33,
          54
        ],
        "upper": 0.0125
      },
      "expected": 43.21571703332551,
      "product": {
        "observed": 0.033384244557787796,
        "mean": 0.000042502026913561515,
        "interval": [
          -0.024281530022039925,
          0.024339591560997832
        ],
        "upper": 0.0045
      },
      "one_per_dam": {
        "observed": 0.04471037194517502,
        "mean": -0.00000129284948049472,
        "interval": [
          -0.026198409112460252,
          0.026307790648660206
        ],
        "upper": 0.001
      }
    },
    "all": {
      "n": 360,
      "dams": 305,
      "agreement": {
        "observed": 232,
        "mean": 189.86978697869787,
        "interval": [
          172.95000000000002,
          207
        ],
        "upper": 0.0001
      },
      "both": {
        "observed": 117,
        "mean": 85.55135513551355,
        "interval": [
          72,
          100
        ],
        "upper": 0.0001
      },
      "expected": 85.64072688658193,
      "product": {
        "observed": 0.029806226390977967,
        "mean": -0.0000765677715288582,
        "interval": [
          -0.018511223472639345,
          0.018707854824533035
        ],
        "upper": 0.0009
      },
      "one_per_dam": {
        "observed": 0.03663916805405225,
        "mean": -0.00009532310406438354,
        "interval": [
          -0.020311347516282482,
          0.020045013907412583
        ],
        "upper": 0.0003
      }
    }
  },
  "stablemain": {
    "support": {
      "same": 189,
      "different_area": 4,
      "unknown": 119,
      "ambiguous": 2,
      "different_other": 8
    },
    "different": {
      "n": 12,
      "dams": 10,
      "agreement": {
        "observed": 7,
        "mean": 6.564756475647565,
        "interval": [
          3,
          10
        ],
        "upper": 0.5208
      },
      "both": {
        "observed": 0,
        "mean": 1.1827182718271827,
        "interval": [
          0,
          3
        ],
        "upper": 1
      },
      "expected": 1.191021000208996,
      "product": {
        "observed": 0.03368534749767232,
        "mean": 0.0005888557115919431,
        "interval": [
          -0.09532941777371554,
          0.10308916807007978
        ],
        "upper": 0.2471
      },
      "one_per_dam": {
        "observed": 0.013013382367933706,
        "mean": 0.0010841676371734234,
        "interval": [
          -0.09655850223907655,
          0.10873606000074254
        ],
        "upper": 0.3993
      }
    },
    "different_area": {
      "n": 4,
      "dams": 4,
      "agreement": {
        "observed": 4,
        "mean": 2.475947594759476,
        "interval": [
          1,
          4
        ],
        "upper": 0.1294
      },
      "both": {
        "observed": 0,
        "mean": 0.43824382438243825,
        "interval": [
          0,
          2
        ],
        "upper": 1
      },
      "expected": 0.43944436097018297,
      "product": {
        "observed": 0.10986109024254574,
        "mean": 0.0016025506932966615,
        "interval": [
          -0.16470813452977154,
          0.17998285559878083
        ],
        "upper": 0.1769
      },
      "one_per_dam": {
        "observed": 0.10986109024254574,
        "mean": 0.0016025506932966615,
        "interval": [
          -0.16470813452977154,
          0.17998285559878083
        ],
        "upper": 0.1769
      }
    },
    "same": {
      "n": 189,
      "dams": 165,
      "agreement": {
        "observed": 121,
        "mean": 97.73847384738474,
        "interval": [
          85,
          111
        ],
        "upper": 0.0003
      },
      "both": {
        "observed": 51,
        "mean": 38.82888288828883,
        "interval": [
          29,
          49
        ],
        "upper": 0.0135
      },
      "expected": 38.85756057224719,
      "product": {
        "observed": 0.03277176323696304,
        "mean": 0.000023780570514199057,
        "interval": [
          -0.025591567112530102,
          0.025193743079946505
        ],
        "upper": 0.0056
      },
      "one_per_dam": {
        "observed": 0.041285161323636764,
        "mean": 0.0000030222099271301243,
        "interval": [
          -0.027238563122958626,
          0.02688823175857542
        ],
        "upper": 0.0015
      }
    },
    "all": {
      "n": 322,
      "dams": 276,
      "agreement": {
        "observed": 206,
        "mean": 168.51395139513951,
        "interval": [
          152,
          186
        ],
        "upper": 0.0002
      },
      "both": {
        "observed": 102,
        "mean": 74.34773477347734,
        "interval": [
          62,
          88
        ],
        "upper": 0.0001
      },
      "expected": 74.37486298511217,
      "product": {
        "observed": 0.02976397995053227,
        "mean": 0.000024306733721173425,
        "interval": [
          -0.0192645556284002,
          0.01984732913150481
        ],
        "upper": 0.0022
      },
      "one_per_dam": {
        "observed": 0.033609236024659664,
        "mean": 0.00003583096545963075,
        "interval": [
          -0.021068650015187557,
          0.0207023292916727
        ],
        "upper": 0.0013
      }
    }
  },
  "stablefine": {
    "support": {
      "same": 189,
      "different_area": 4,
      "unknown": 119,
      "ambiguous": 2,
      "different_other": 8
    },
    "different": {
      "n": 12,
      "dams": 10,
      "agreement": {
        "observed": 7,
        "mean": 6.52985298529853,
        "interval": [
          3,
          10
        ],
        "upper": 0.5116
      },
      "both": {
        "observed": 0,
        "mean": 1.1438143814381438,
        "interval": [
          0,
          3
        ],
        "upper": 1
      },
      "expected": 1.153957911504249,
      "product": {
        "observed": 0.03639344460392354,
        "mean": 0.00048443534431567647,
        "interval": [
          -0.09306293101269232,
          0.09957128024090026
        ],
        "upper": 0.2281
      },
      "one_per_dam": {
        "observed": 0.01691646931383734,
        "mean": 0.0009149313667807874,
        "interval": [
          -0.09359618611190759,
          0.10663727928003969
        ],
        "upper": 0.361
      }
    },
    "different_area": {
      "n": 4,
      "dams": 4,
      "agreement": {
        "observed": 4,
        "mean": 2.466246624662466,
        "interval": [
          1,
          4
        ],
        "upper": 0.1244
      },
      "both": {
        "observed": 0,
        "mean": 0.43954395439543953,
        "interval": [
          0,
          2
        ],
        "upper": 1
      },
      "expected": 0.44300711090638256,
      "product": {
        "observed": 0.11075177772659564,
        "mean": 0.001381983178963653,
        "interval": [
          -0.1569120925446761,
          0.17965762246699576
        ],
        "upper": 0.1679
      },
      "one_per_dam": {
        "observed": 0.11075177772659564,
        "mean": 0.001381983178963653,
        "interval": [
          -0.1569120925446761,
          0.17965762246699576
        ],
        "upper": 0.1679
      }
    },
    "same": {
      "n": 189,
      "dams": 165,
      "agreement": {
        "observed": 121,
        "mean": 98.50605060506051,
        "interval": [
          86,
          111
        ],
        "upper": 0.0003
      },
      "both": {
        "observed": 51,
        "mean": 38.78847884788479,
        "interval": [
          29,
          49
        ],
        "upper": 0.0118
      },
      "expected": 38.79934423299513,
      "product": {
        "observed": 0.03283586174467757,
        "mean": 0.0001347079460787945,
        "interval": [
          -0.025145741044744555,
          0.02565039691279523
        ],
        "upper": 0.0071
      },
      "one_per_dam": {
        "observed": 0.04188303892725023,
        "mean": 0.00011448613935901534,
        "interval": [
          -0.027108110450639416,
          0.027251263977809036
        ],
        "upper": 0.0014
      }
    },
    "all": {
      "n": 322,
      "dams": 276,
      "agreement": {
        "observed": 206,
        "mean": 168.994899489949,
        "interval": [
          152,
          186
        ],
        "upper": 0.0001
      },
      "both": {
        "observed": 102,
        "mean": 74.26892689268927,
        "interval": [
          61,
          88
        ],
        "upper": 0.0002
      },
      "expected": 74.31520319914071,
      "product": {
        "observed": 0.030375522859983045,
        "mean": 0.0000613768414750236,
        "interval": [
          -0.019388139872647404,
          0.01994801895163431
        ],
        "upper": 0.0018
      },
      "one_per_dam": {
        "observed": 0.03446252950463763,
        "mean": 0.000056315291150255745,
        "interval": [
          -0.021229192337211603,
          0.020751286554237688
        ],
        "upper": 0.0008
      }
    }
  }
}
```
</details>
