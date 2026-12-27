# Maternal versus paternal half sisters in the same racing cohort

19 December 2026 JST. [Analysis run](https://github.com/zuizui0223/keiba/actions/runs/50461622993) at 96e3c961597581ce01728f5abdebc9b5fc8aa00a. **Historical status as of the initial run: primary within-producer comparison was pending.** Current results are in [the completed alternate-source analysis](HALF_SISTER_PRODUCER_RESULTS_20261227.md). The profile server timed out during the initial connection before any profile retrieval. Repeat checks on [ARM](https://github.com/zuizui0223/keiba/actions/runs/50462498675) and [macOS](https://github.com/zuizui0223/keiba/actions/runs/50462552634) also timed out. The design below distinguishes the planned matched analysis from the completed secondary analysis. The analysis uses the [externally linked maternal panel](MATERNAL_DAM_CROSSCHECK_20261219.md) and the [conditional model](MATERNAL_CONTINUOUS_20261218.md).

## Design

For each eligible focal mare, find a maternal half sister (same dam, different sire) and a paternal half sister (same sire, different dam). Both must have different racing owners and birth years from the focal mare. All three must share the same recorded producer in the primary comparison. The two partners can share an owner with each other. The linked pool is drawn from maternal families with observable variation in owner totals. This is a selected comparison, not a population estimate for all paternal sisters.

Choose one triplet per focal mare minimizing the sum of the partners' absolute performance difference divided by 0.10, absolute log ratio of qualifying starts and absolute birth-year difference. Break ties by archive order. Performance is one minus mean normalized finishing rank at ages 2–4. Outcomes do not enter the distance. The owner support filter does condition on owner totals. Report observed agreement with the focal mare, counting both co-presence and co-absence of racing offspring links.

For indicator y and conditional probability q of a linked racing offspring, use r = y − q. The primary contrast averages r_focal × (r_maternal − r_paternal). Positive values favor maternal concordance. The conditional model fixes total positives per racing owner and fits performance, birth year and log starts. Reuse the same 9,999 joint allocations on both sides to retain repeated horses, overlapping families and owner constraints. The upper tail is directional. The absolute tail is a sensitivity check. Both are exploratory fitted-reference checks against no residual dependence, not exact tests of equality with an arbitrary nonzero family effect. Reference bands are not confidence intervals.

Sensitivity comparisons include stable owner labels, finer performance knots, partners within 0.10 performance units, three distinct owners and greedy non-overlapping triplets ordered by match distance. The different-producer subset requires each partner's producer to differ from the focal producer, allowing the two partners to share a producer. Unrestricted removes the producer restriction and rematches within the linked pool. Recorded breeder labels cannot identify actual breeding location, later ownership or management.

## Available result before breeder matching

[Successful owner-supported comparison](https://github.com/zuizui0223/keiba/actions/runs/50462205577) at c931c5b94633dd2958ca6a527f486c4d87d42129. This separate analysis draws all partners from the 648 mares contributing to the PR185 maternal panel, including mares without verified producer labels. The earlier breeder-linked aggregate lacks individual links. This analysis has no producer restriction and serves as a secondary comparison.

| Owner and model | Restriction | Focal mares | Maternal agreements | Paternal agreements | Difference (percentage points) | Residual difference | Upper tail | Absolute tail |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| lastmain | unrestricted | 564 | 362 | 311 | 9.04 | 0.02508 | 0.031 | 0.0599 |
| lastmain | nonoverlap | 145 | 93 | 82 | 7.59 | 0.02531 | 0.1164 | 0.2367 |
| lastmain | close | 438 | 280 | 247 | 7.53 | 0.01861 | 0.0977 | 0.1967 |
| lastmain | three_owners | 556 | 358 | 307 | 9.17 | 0.02486 | 0.0325 | 0.0634 |
| lastfine | unrestricted | 564 | 362 | 311 | 9.04 | 0.02535 | 0.0288 | 0.0566 |
| stablemain | unrestricted | 504 | 322 | 276 | 9.13 | 0.02605 | 0.0295 | 0.0566 |
| stablefine | unrestricted | 504 | 322 | 276 | 9.13 | 0.02630 | 0.0304 | 0.058 |

The 564 focal comparisons reuse 636 distinct mares. Of these comparisons 147 agreed only maternally and 96 only paternally. The remaining 321 contributed zero to the raw difference. Residual products were 0.03176 and 0.00668. The observed difference 0.02508 was inside the central 95% fitted reference (−0.02590 to 0.02640). The estimate stayed positive after removing each focal sire in turn (0.02047 to 0.03031). The direction persisted under tighter performance matching and no mare reuse, but uncertainty increased. All count differences and product decompositions were checked against the aggregate logs.

## How large could producer confounding be?

As a sensitivity calculation suppose a shared producer adds a constant c to the expected residual product and all other producer effects are zero. If the fraction sharing a producer is d higher on the maternal side, the adjusted contrast is 0.025079 − c d. For d = 0.25, 0.50 or 0.75, a c of 0.1003, 0.0502 or 0.0334 respectively would absorb the point estimate. These are hypothetical tipping points. Neither c nor d is estimated. The [previous aggregate](MATERNAL_DAM_CROSSCHECK_20261219.md) includes 295 same-producer maternal pairs among 360 but lacks paternal sharing and triplet membership. It cannot identify d for the current panel.

Reproduction: scripts/ecology_half_sister_baseline.py reproduces the secondary results using the two original verified archives. scripts/check_half_sister_contrast.py checks maternal and paternal reversal, owner and breeder restrictions on synthetic data. The live linked analysis requires scripts/ecology_half_sister_contrast.py and a successful public profile connection.

<details><summary>Secondary aggregate output</summary>

```json
{
  "lastmain": {
    "pool": 648,
    "eligible": 648,
    "unrestricted": {
      "n": 564,
      "mares": 636,
      "dams": 300,
      "sires": 54,
      "maternal": 362,
      "paternal": 311,
      "m_only": 147,
      "p_only": 96,
      "m_product": 0.03175506809672931,
      "p_product": 0.006675911421193158,
      "gap": {
        "observed": 0.025079156675536143,
        "mean": 0.00009421109251421349,
        "interval": [
          -0.025897975809882637,
          0.02640192800614984
        ],
        "upper": 0.031
      },
      "agreement_gap": {
        "observed": 0.09042553191489355,
        "mean": 0.010273545085004955,
        "interval": [
          -0.054964539007092195,
          0.07624113475177302
        ],
        "upper": 0.0083
      },
      "abs_tail": 0.0599,
      "dam_loo": [
        0.02179523785131754,
        0.028912790938883926
      ],
      "sire_loo": [
        0.02047403908574347,
        0.030312264754515945
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.07227794765146572
    },
    "nonoverlap": {
      "n": 145,
      "mares": 435,
      "dams": 145,
      "sires": 50,
      "maternal": 93,
      "paternal": 82,
      "m_only": 37,
      "p_only": 26,
      "m_product": 0.03266055125810067,
      "p_product": 0.007348678406397295,
      "gap": {
        "observed": 0.025311872851703377,
        "mean": -0.0001286160021756996,
        "interval": [
          -0.04243085143452727,
          0.041312683140643076
        ],
        "upper": 0.1164
      },
      "agreement_gap": {
        "observed": 0.07586206896551717,
        "mean": -0.0026216414744922763,
        "interval": [
          -0.1103448275862069,
          0.09655172413793106
        ],
        "upper": 0.0793
      },
      "abs_tail": 0.2367,
      "dam_loo": [
        0.020095120012320118,
        0.03189186426677056
      ],
      "sire_loo": [
        0.016735809977831296,
        0.03541591367269329
      ],
      "largest_dam": 1,
      "mean_perf_distance": 0.04397730552378408
    },
    "close": {
      "n": 438,
      "mares": 587,
      "dams": 268,
      "sires": 50,
      "maternal": 280,
      "paternal": 247,
      "m_only": 115,
      "p_only": 82,
      "m_product": 0.030224979966506863,
      "p_product": 0.011612823491121353,
      "gap": {
        "observed": 0.01861215647538551,
        "mean": 0.00016442776618435753,
        "interval": [
          -0.028001065905900617,
          0.02918283009107958
        ],
        "upper": 0.0977
      },
      "agreement_gap": {
        "observed": 0.07534246575342463,
        "mean": 0.0052553200525532005,
        "interval": [
          -0.06621004566210048,
          0.07534246575342468
        ],
        "upper": 0.027
      },
      "abs_tail": 0.1967,
      "dam_loo": [
        0.014349550100130552,
        0.02351162273087436
      ],
      "sire_loo": [
        0.011391622074746975,
        0.025569767284731437
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.036445126733404956
    },
    "three_owners": {
      "n": 556,
      "mares": 636,
      "dams": 300,
      "sires": 54,
      "maternal": 358,
      "paternal": 307,
      "m_only": 146,
      "p_only": 95,
      "m_product": 0.03182333185410723,
      "p_product": 0.006965843736858503,
      "gap": {
        "observed": 0.02485748811724873,
        "mean": 0.00007950648868071314,
        "interval": [
          -0.026210953238443375,
          0.02663446138889961
        ],
        "upper": 0.0325
      },
      "agreement_gap": {
        "observed": 0.09172661870503596,
        "mean": 0.01095505233976635,
        "interval": [
          -0.053956834532374154,
          0.07733812949640284
        ],
        "upper": 0.0079
      },
      "abs_tail": 0.0634,
      "dam_loo": [
        0.02152534783506925,
        0.028745379285536686
      ],
      "sire_loo": [
        0.020167942223169578,
        0.030162111887770626
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.07201490467392592
    }
  },
  "lastfine": {
    "pool": 648,
    "eligible": 648,
    "unrestricted": {
      "n": 564,
      "mares": 636,
      "dams": 300,
      "sires": 54,
      "maternal": 362,
      "paternal": 311,
      "m_only": 147,
      "p_only": 96,
      "m_product": 0.03238672344119521,
      "p_product": 0.007037992622629245,
      "gap": {
        "observed": 0.025348730818565975,
        "mean": -0.000038479315420077124,
        "interval": [
          -0.025980296446382417,
          0.026155118850798558
        ],
        "upper": 0.0288
      },
      "agreement_gap": {
        "observed": 0.09042553191489355,
        "mean": 0.01063936180852128,
        "interval": [
          -0.05496453900709214,
          0.07624113475177308
        ],
        "upper": 0.0075
      },
      "abs_tail": 0.0566,
      "dam_loo": [
        0.021967694535374768,
        0.029296300968463487
      ],
      "sire_loo": [
        0.020791093271491375,
        0.030480137071223216
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.07227794765146572
    },
    "nonoverlap": {
      "n": 145,
      "mares": 435,
      "dams": 145,
      "sires": 50,
      "maternal": 93,
      "paternal": 82,
      "m_only": 37,
      "p_only": 26,
      "m_product": 0.03152708963644559,
      "p_product": 0.009972886240374118,
      "gap": {
        "observed": 0.021554203396071468,
        "mean": -0.0002673265034465706,
        "interval": [
          -0.04222315580638904,
          0.04049685533342536
        ],
        "upper": 0.1511
      },
      "agreement_gap": {
        "observed": 0.07586206896551717,
        "mean": -0.002912705063609809,
        "interval": [
          -0.1103448275862069,
          0.09655172413793106
        ],
        "upper": 0.077
      },
      "abs_tail": 0.3079,
      "dam_loo": [
        0.016307196922340197,
        0.028748105652398367
      ],
      "sire_loo": [
        0.012854585899158352,
        0.030511114467434763
      ],
      "largest_dam": 1,
      "mean_perf_distance": 0.04397730552378408
    },
    "close": {
      "n": 438,
      "mares": 587,
      "dams": 268,
      "sires": 50,
      "maternal": 280,
      "paternal": 247,
      "m_only": 115,
      "p_only": 82,
      "m_product": 0.030680355980618704,
      "p_product": 0.01233338595873055,
      "gap": {
        "observed": 0.018346970021888155,
        "mean": 0.00007159212715194318,
        "interval": [
          -0.028193284142604413,
          0.02833271493176008
        ],
        "upper": 0.1061
      },
      "agreement_gap": {
        "observed": 0.07534246575342463,
        "mean": 0.004465058377983918,
        "interval": [
          -0.06621004566210048,
          0.07534246575342474
        ],
        "upper": 0.0277
      },
      "abs_tail": 0.2079,
      "dam_loo": [
        0.01395672710274409,
        0.023389686278675444
      ],
      "sire_loo": [
        0.011162648942847669,
        0.025423459272198058
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.036445126733404956
    },
    "three_owners": {
      "n": 556,
      "mares": 636,
      "dams": 300,
      "sires": 54,
      "maternal": 358,
      "paternal": 307,
      "m_only": 146,
      "p_only": 95,
      "m_product": 0.03236095980108604,
      "p_product": 0.007407707334290853,
      "gap": {
        "observed": 0.02495325246679518,
        "mean": -0.00004330758439668342,
        "interval": [
          -0.026185558109163107,
          0.026283848243250186
        ],
        "upper": 0.0328
      },
      "agreement_gap": {
        "observed": 0.09172661870503596,
        "mean": 0.011279904968914158,
        "interval": [
          -0.053956834532374154,
          0.07733812949640284
        ],
        "upper": 0.0072
      },
      "abs_tail": 0.0633,
      "dam_loo": [
        0.021521964835284353,
        0.02895578487011741
      ],
      "sire_loo": [
        0.020300945921661248,
        0.03011862538244877
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.07201490467392592
    }
  },
  "stablemain": {
    "pool": 584,
    "eligible": 584,
    "unrestricted": {
      "n": 504,
      "mares": 569,
      "dams": 270,
      "sires": 52,
      "maternal": 322,
      "paternal": 276,
      "m_only": 131,
      "p_only": 85,
      "m_product": 0.03081872776641912,
      "p_product": 0.004771174244205048,
      "gap": {
        "observed": 0.026047553522214075,
        "mean": 0.000243299834689204,
        "interval": [
          -0.026655470310004998,
          0.026928025602322055
        ],
        "upper": 0.0295
      },
      "agreement_gap": {
        "observed": 0.09126984126984117,
        "mean": 0.008236736372049904,
        "interval": [
          -0.05952380952380959,
          0.07738095238095233
        ],
        "upper": 0.0088
      },
      "abs_tail": 0.0566,
      "dam_loo": [
        0.02334151363657867,
        0.029541982619977078
      ],
      "sire_loo": [
        0.021718614025487956,
        0.03226666027219907
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.07479567733172018
    },
    "nonoverlap": {
      "n": 122,
      "mares": 366,
      "dams": 122,
      "sires": 47,
      "maternal": 77,
      "paternal": 69,
      "m_only": 29,
      "p_only": 21,
      "m_product": 0.029561369186695375,
      "p_product": 0.010739965184907073,
      "gap": {
        "observed": 0.018821404001788302,
        "mean": 0.0002503321999098459,
        "interval": [
          -0.04423822762024961,
          0.04529626851785182
        ],
        "upper": 0.2066
      },
      "agreement_gap": {
        "observed": 0.06557377049180335,
        "mean": -0.0073556535981467,
        "interval": [
          -0.11475409836065575,
          0.10655737704918034
        ],
        "upper": 0.1152
      },
      "abs_tail": 0.405,
      "dam_loo": [
        0.012411346475200053,
        0.02480529054763556
      ],
      "sire_loo": [
        0.006482086751038633,
        0.027561632512537113
      ],
      "largest_dam": 1,
      "mean_perf_distance": 0.046203336344158755
    },
    "close": {
      "n": 384,
      "mares": 516,
      "dams": 237,
      "sires": 47,
      "maternal": 242,
      "paternal": 218,
      "m_only": 97,
      "p_only": 73,
      "m_product": 0.02241765991761588,
      "p_product": 0.010988813484939164,
      "gap": {
        "observed": 0.01142884643267672,
        "mean": 0.0002453628572431145,
        "interval": [
          -0.029634709859360397,
          0.029978283950937188
        ],
        "upper": 0.2282
      },
      "agreement_gap": {
        "observed": 0.0625,
        "mean": 0.002152819448611528,
        "interval": [
          -0.07291666666666669,
          0.07552083333333337
        ],
        "upper": 0.0601
      },
      "abs_tail": 0.4498,
      "dam_loo": [
        0.008003339438228561,
        0.015908775190447456
      ],
      "sire_loo": [
        0.0036617966086528115,
        0.01930666558319182
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.036797780900847
    },
    "three_owners": {
      "n": 494,
      "mares": 569,
      "dams": 270,
      "sires": 52,
      "maternal": 317,
      "paternal": 272,
      "m_only": 129,
      "p_only": 84,
      "m_product": 0.03142487181596978,
      "p_product": 0.006029923165489377,
      "gap": {
        "observed": 0.025394948650480392,
        "mean": 0.00023144266976872981,
        "interval": [
          -0.026549981375373777,
          0.02715149842751886
        ],
        "upper": 0.0345
      },
      "agreement_gap": {
        "observed": 0.09109311740890691,
        "mean": 0.009253759384035568,
        "interval": [
          -0.06072874493927122,
          0.07692307692307698
        ],
        "upper": 0.0099
      },
      "abs_tail": 0.0657,
      "dam_loo": [
        0.02263125508882909,
        0.02895655998116077
      ],
      "sire_loo": [
        0.02093051876341103,
        0.031726835087268396
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.0745867809614844
    }
  },
  "stablefine": {
    "pool": 584,
    "eligible": 584,
    "unrestricted": {
      "n": 504,
      "mares": 569,
      "dams": 270,
      "sires": 52,
      "maternal": 322,
      "paternal": 276,
      "m_only": 131,
      "p_only": 85,
      "m_product": 0.03139885844854511,
      "p_product": 0.005095030847205791,
      "gap": {
        "observed": 0.02630382760133933,
        "mean": 0.0003212849408170587,
        "interval": [
          -0.027110488147214513,
          0.027567939712909856
        ],
        "upper": 0.0304
      },
      "agreement_gap": {
        "observed": 0.09126984126984117,
        "mean": 0.008935020486175602,
        "interval": [
          -0.06150793650793651,
          0.0793650793650793
        ],
        "upper": 0.01
      },
      "abs_tail": 0.058,
      "dam_loo": [
        0.023451082148712766,
        0.030007315941373465
      ],
      "sire_loo": [
        0.022147811069871612,
        0.03254270332966541
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.07479567733172018
    },
    "nonoverlap": {
      "n": 122,
      "mares": 366,
      "dams": 122,
      "sires": 47,
      "maternal": 77,
      "paternal": 69,
      "m_only": 29,
      "p_only": 21,
      "m_product": 0.028426280591417965,
      "p_product": 0.012194736230964934,
      "gap": {
        "observed": 0.016231544360453036,
        "mean": 0.00035426875592469765,
        "interval": [
          -0.04426765694682895,
          0.04452844863395514
        ],
        "upper": 0.2384
      },
      "agreement_gap": {
        "observed": 0.06557377049180335,
        "mean": -0.0062457065378669005,
        "interval": [
          -0.11475409836065575,
          0.10655737704918034
        ],
        "upper": 0.1189
      },
      "abs_tail": 0.4688,
      "dam_loo": [
        0.00993838054468249,
        0.02211045311294738
      ],
      "sire_loo": [
        0.0034132648006290705,
        0.024782468383650755
      ],
      "largest_dam": 1,
      "mean_perf_distance": 0.046203336344158755
    },
    "close": {
      "n": 384,
      "mares": 516,
      "dams": 237,
      "sires": 47,
      "maternal": 242,
      "paternal": 218,
      "m_only": 97,
      "p_only": 73,
      "m_product": 0.022407391728953497,
      "p_product": 0.011800099695672339,
      "gap": {
        "observed": 0.010607292033281169,
        "mean": 0.0002759817101201347,
        "interval": [
          -0.02955158957289327,
          0.03060780859132458
        ],
        "upper": 0.2429
      },
      "agreement_gap": {
        "observed": 0.0625,
        "mean": 0.0010102572757275728,
        "interval": [
          -0.07304687500000002,
          0.07552083333333337
        ],
        "upper": 0.058
      },
      "abs_tail": 0.4783,
      "dam_loo": [
        0.007027560887784273,
        0.015353638625546059
      ],
      "sire_loo": [
        0.0030026024241793592,
        0.018442962770649985
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.036797780900847
    },
    "three_owners": {
      "n": 494,
      "mares": 569,
      "dams": 270,
      "sires": 52,
      "maternal": 317,
      "paternal": 272,
      "m_only": 129,
      "p_only": 84,
      "m_product": 0.03192673207396011,
      "p_product": 0.006505802890013754,
      "gap": {
        "observed": 0.02542092918394635,
        "mean": 0.0002978905661990252,
        "interval": [
          -0.02733214266439251,
          0.027636430847207676
        ],
        "upper": 0.0352
      },
      "agreement_gap": {
        "observed": 0.09109311740890691,
        "mean": 0.009845114066062475,
        "interval": [
          -0.06072874493927122,
          0.08097165991902833
        ],
        "upper": 0.0118
      },
      "abs_tail": 0.0675,
      "dam_loo": [
        0.02250661208221195,
        0.029194450493732337
      ],
      "sire_loo": [
        0.021118259381279352,
        0.031767261294584764
      ],
      "largest_dam": 3,
      "mean_perf_distance": 0.0745867809614844
    }
  }
}
```
</details>
