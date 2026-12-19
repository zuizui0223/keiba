# Rechecking maternal links across breeders

19 December 2026 JST. [Previous analysis](MATERNAL_FARM_LINK_20261218.md) and [GitHub Actions](https://github.com/zuizui0223/keiba/actions/runs/50445354460) at ea0ef2723a8fbf9f6c0e1ceb7f9fcdfae8db6c57.

The previous selector required the source maternal name in each public profile. It excluded 235 of 648 mares. A failed string match alone cannot tell us which record, spelling or language is responsible.

## Linkage

Keep the same pinned race archives, registration bridge and public Keiba Lab profiles. Retain the earlier strict links. Add a pair only if both external descriptions yield unambiguous parent-name pairs, the two maternal names agree with each other and both paternal names match the respective source records and differ. The source dam ID must already agree. Focal names, birth years and female descriptions are checked as before. The independent parent-name check uses external descriptions, not a second independent cohort. No fuzzy name threshold is fitted. Public profile data may change.

Classify different producers only when both code and normalized label differ. Distinct codes sharing one normalized label are ambiguous. Distinct locality is an additional check. Producer labels cannot certify physical location or ownership at breeding.

## Analysis

The endpoint is a racing offspring link during the PR185 observation window. Hold fixed each racing owner's positive count, with performance spline, birth year and log qualifying starts. Both sisters must have variable outcome support and different racing owners and sires. The main statistic is the mean product of the two indicators after subtracting their respective conditional probabilities. Agreement includes joint absences of records. The fitted upper-tail values use 9,999 shared allocations with a plus-one correction, no coefficient refitting and no multiplicity adjustment. The contrast compares different minus same producers against a joint null of no residual association. This does not test equality under an arbitrary shared nonzero association.

Original, newly recovered and stricter paired links are reported separately. The one-per-dam sensitivity retains the first eligible pair in source order. Stable excludes mares with multiple recorded owner labels. Fine uses decile knots in place of quartiles.

## Findings

Of 648 mares, 413 passed the original string rule. All 235 excluded source dam names contained Latin letters and all 235 external parent descriptions parsed. The sire matched for 184. This is consistent with cross-language naming problems, though it does not establish a translation for each dam. Pair linkage increased from 227 to 314, of which 312 were classifiable (two ambiguous). The 87 additions split into 85 shared and two distinct producers.

| Subset | Pairs | Dams | Both positive | Both negative | Agreement / fitted mean | Mean product | Upper tail for product |
|---|---:|---:|---:|---:|---:|---:|---:|
| original_diff | 15 | 13 | 1 | 9 | 10 / 8.33 | 0.0516 | 0.1199 |
| strong_diff | 9 | 8 | 1 | 7 | 8 / 4.89 | 0.0835 | 0.11 |
| new_diff | 2 | 2 | 0 | 2 | 2 / 1.18 | 0.0792 | 0.3981 |
| unknown | 46 | 45 | 24 | 7 | 31 / 24.90 | 0.0374 | 0.0718 |
| different | 17 | 15 | 1 | 11 | 12 / 9.52 | 0.0548 | 0.0988 |
| different_area | 8 | 8 | 1 | 7 | 8 / 4.63 | 0.1192 | 0.0338 |
| same | 295 | 247 | 90 | 97 | 187 / 153.89 | 0.0247 | 0.0119 |
| all | 360 | 305 | 117 | 115 | 232 / 189.42 | 0.0291 | 0.0015 |

The original 15 pairs reproduced the previous product and tail. Both additional different-producer pairs were double negatives. For the expanded 17, one double positive was observed against 2.25 expected. The centered product remained inconclusive (upper tail 0.0988, one per dam 0.1544, finer knots 0.0856, stable owners 0.1956). The different minus same product was +0.0302, inside the joint null interval −0.0838 to 0.0868 (absolute tail 0.4824). There is no clear evidence that shared producers strengthen concordance.

All eight different-locality pairs agreed, seven with no offspring records for either mare. This small nested result (product upper tail 0.0338) weakened with stable labels (five pairs, 0.1254). The unresolved 46 pairs had 24 double positives against 12.09 expected, so differential linkage remains important. Neither absence of reproduction nor a genetic mechanism follows from these results.

Run scripts/check_maternal_dam_crosscheck.py for synthetic checks. The live source and workflow are documented in the linked run. No row-level records are distributed.

<details><summary>Aggregate output</summary>

```json
{
  "lastmain": {
    "support": {
      "same": 295,
      "different_area": 8,
      "unknown": 46,
      "ambiguous": 2,
      "different_other": 9
    },
    "original": 227,
    "strong": 174,
    "added": 87,
    "contrast": {
      "delta": 0.030156242765936328,
      "null95": [
        -0.08383792111047951,
        0.08675381719836595
      ],
      "abs_tail": 0.4824
    },
    "original_diff": {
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
        "observed": 0.051588195357512016,
        "mean": 0.00009074711459137994,
        "interval": [
          -0.08529406388950314,
          0.08912912907839682
        ],
        "upper": 0.1199
      },
      "one_per_dam": {
        "observed": 0.038396656379104596,
        "mean": -0.00008172278682290235,
        "interval": [
          -0.08891635804211204,
          0.09229204245985391
        ],
        "upper": 0.1886
      }
    },
    "strong_diff": {
      "n": 9,
      "dams": 8,
      "agreement": {
        "observed": 8,
        "mean": 4.887188718871887,
        "interval": [
          2,
          8
        ],
        "upper": 0.0352
      },
      "both": {
        "observed": 1,
        "mean": 1.5527552755275527,
        "interval": [
          0,
          4
        ],
        "upper": 0.8422
      },
      "expected": 1.5596521026304415,
      "product": {
        "observed": 0.08352788618870911,
        "mean": -0.00026283684992089355,
        "interval": [
          -0.13345849545320002,
          0.13878790822624346
        ],
        "upper": 0.11
      },
      "one_per_dam": {
        "observed": 0.07126563437230188,
        "mean": -0.0005355513834100471,
        "interval": [
          -0.1358861732537966,
          0.1440831781949539
        ],
        "upper": 0.1627
      }
    },
    "new_diff": {
      "n": 2,
      "dams": 2,
      "agreement": {
        "observed": 2,
        "mean": 1.1849184918491849,
        "interval": [
          0,
          2
        ],
        "upper": 0.34
      },
      "both": {
        "observed": 0,
        "mean": 0.1568156815681568,
        "interval": [
          0,
          1
        ],
        "upper": 1
      },
      "expected": 0.15844671413857336,
      "product": {
        "observed": 0.07922335706928668,
        "mean": -0.0008200850159407507,
        "interval": [
          -0.2567759976063382,
          0.25701741021020497
        ],
        "upper": 0.3981
      },
      "one_per_dam": {
        "observed": 0.07922335706928668,
        "mean": -0.0008200850159407507,
        "interval": [
          -0.2567759976063382,
          0.25701741021020497
        ],
        "upper": 0.3981
      }
    },
    "unknown": {
      "n": 46,
      "dams": 45,
      "agreement": {
        "observed": 31,
        "mean": 24.903490349034904,
        "interval": [
          19,
          31
        ],
        "upper": 0.0391
      },
      "both": {
        "observed": 24,
        "mean": 12.087808780878088,
        "interval": [
          7,
          17
        ],
        "upper": 0.0001
      },
      "expected": 12.089806636100041,
      "product": {
        "observed": 0.03740918665564612,
        "mean": -0.00016955232794061017,
        "interval": [
          -0.05055611115319027,
          0.05029197827720325
        ],
        "upper": 0.0718
      },
      "one_per_dam": {
        "observed": 0.037234700510094906,
        "mean": -0.00010038490471897603,
        "interval": [
          -0.05113316035772954,
          0.05142966285930267
        ],
        "upper": 0.0764
      }
    },
    "different": {
      "n": 17,
      "dams": 15,
      "agreement": {
        "observed": 12,
        "mean": 9.516351635163517,
        "interval": [
          6,
          13
        ],
        "upper": 0.1522
      },
      "both": {
        "observed": 1,
        "mean": 2.2363236323632365,
        "interval": [
          0,
          5
        ],
        "upper": 0.9253
      },
      "expected": 2.249982638049865,
      "product": {
        "observed": 0.05483939085301491,
        "mean": -0.00001640960664769404,
        "interval": [
          -0.08200105089529625,
          0.08617987038151258
        ],
        "upper": 0.0988
      },
      "one_per_dam": {
        "observed": 0.04384021647112887,
        "mean": -0.00018017108403861528,
        "interval": [
          -0.08527928951487004,
          0.08801147348054661
        ],
        "upper": 0.1544
      }
    },
    "different_area": {
      "n": 8,
      "dams": 8,
      "agreement": {
        "observed": 8,
        "mean": 4.628062806280628,
        "interval": [
          2,
          7
        ],
        "upper": 0.0094
      },
      "both": {
        "observed": 1,
        "mean": 1.4502450245024503,
        "interval": [
          0,
          3
        ],
        "upper": 0.8354
      },
      "expected": 1.4735741267529063,
      "product": {
        "observed": 0.11924926554989712,
        "mean": -0.0010309521032646114,
        "interval": [
          -0.1244413907527949,
          0.1260830058882989
        ],
        "upper": 0.0338
      },
      "one_per_dam": {
        "observed": 0.11924926554989712,
        "mean": -0.0010309521032646114,
        "interval": [
          -0.1244413907527949,
          0.1260830058882989
        ],
        "upper": 0.0338
      }
    },
    "same": {
      "n": 295,
      "dams": 247,
      "agreement": {
        "observed": 187,
        "mean": 153.8917891789179,
        "interval": [
          138,
          170
        ],
        "upper": 0.0001
      },
      "both": {
        "observed": 90,
        "mean": 70.65476547654765,
        "interval": [
          58,
          84
        ],
        "upper": 0.002
      },
      "expected": 70.6675372423922,
      "product": {
        "observed": 0.024683148087078582,
        "mean": 0.00012199419005824423,
        "interval": [
          -0.020632176309487108,
          0.021361187536916466
        ],
        "upper": 0.0119
      },
      "one_per_dam": {
        "observed": 0.03380342339624076,
        "mean": 0.00011276971804466624,
        "interval": [
          -0.022644289486473058,
          0.022952147833174244
        ],
        "upper": 0.0014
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
      "expected": 85.56106622981902,
      "product": {
        "observed": 0.029136176727166938,
        "mean": 0.00008096624865722434,
        "interval": [
          -0.018469103658418043,
          0.01893521614993645
        ],
        "upper": 0.0015
      },
      "one_per_dam": {
        "observed": 0.03599326557890891,
        "mean": 0.00008844343125610784,
        "interval": [
          -0.02004828539689732,
          0.02032710839676132
        ],
        "upper": 0.0003
      }
    }
  },
  "lastfine": {
    "support": {
      "same": 295,
      "different_area": 8,
      "unknown": 46,
      "ambiguous": 2,
      "different_other": 9
    },
    "original": 227,
    "strong": 174,
    "added": 87,
    "contrast": {
      "delta": 0.031084456537341598,
      "null95": [
        -0.08326170884916531,
        0.08468158071064119
      ],
      "abs_tail": 0.4588
    },
    "original_diff": {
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
      "expected": 2.067997650328333,
      "product": {
        "observed": 0.05304976532792708,
        "mean": -0.00041176967015566293,
        "interval": [
          -0.08379101742935066,
          0.08616847290560875
        ],
        "upper": 0.1092
      },
      "one_per_dam": {
        "observed": 0.040789266596846355,
        "mean": -0.0006235032390180393,
        "interval": [
          -0.08726467814980012,
          0.08984197451768554
        ],
        "upper": 0.1681
      }
    },
    "strong_diff": {
      "n": 9,
      "dams": 8,
      "agreement": {
        "observed": 8,
        "mean": 4.888088808880888,
        "interval": [
          2,
          8
        ],
        "upper": 0.0341
      },
      "both": {
        "observed": 1,
        "mean": 1.5411541154115411,
        "interval": [
          0,
          4
        ],
        "upper": 0.8431
      },
      "expected": 1.5535846477812048,
      "product": {
        "observed": 0.08847421257721563,
        "mean": -0.0007022753434605702,
        "interval": [
          -0.1294148463470163,
          0.13487632342591424
        ],
        "upper": 0.0925
      },
      "one_per_dam": {
        "observed": 0.0769755061637618,
        "mean": -0.0010399166652062116,
        "interval": [
          -0.13201360981398724,
          0.13855091245660803
        ],
        "upper": 0.1297
      }
    },
    "new_diff": {
      "n": 2,
      "dams": 2,
      "agreement": {
        "observed": 2,
        "mean": 1.1976197619761977,
        "interval": [
          0,
          2
        ],
        "upper": 0.3463
      },
      "both": {
        "observed": 0,
        "mean": 0.1617161716171617,
        "interval": [
          0,
          1
        ],
        "upper": 1
      },
      "expected": 0.16254011356861392,
      "product": {
        "observed": 0.08127005678430696,
        "mean": -0.00029323247087923294,
        "interval": [
          -0.2547125938677832,
          0.2644189857570556
        ],
        "upper": 0.4034
      },
      "one_per_dam": {
        "observed": 0.08127005678430696,
        "mean": -0.00029323247087923294,
        "interval": [
          -0.2547125938677832,
          0.2644189857570556
        ],
        "upper": 0.4034
      }
    },
    "unknown": {
      "n": 46,
      "dams": 45,
      "agreement": {
        "observed": 31,
        "mean": 24.694169416941694,
        "interval": [
          18,
          31
        ],
        "upper": 0.0305
      },
      "both": {
        "observed": 24,
        "mean": 12.013301330133013,
        "interval": [
          7,
          17
        ],
        "upper": 0.0001
      },
      "expected": 12.010706444312696,
      "product": {
        "observed": 0.03869753022141364,
        "mean": -0.00021399306495660812,
        "interval": [
          -0.04961532282781438,
          0.048871098309766166
        ],
        "upper": 0.0644
      },
      "one_per_dam": {
        "observed": 0.03813381302048506,
        "mean": -0.0001661432679390557,
        "interval": [
          -0.050031070457744416,
          0.04954695465094527
        ],
        "upper": 0.0706
      }
    },
    "different": {
      "n": 17,
      "dams": 15,
      "agreement": {
        "observed": 12,
        "mean": 9.437043704370437,
        "interval": [
          6,
          13
        ],
        "upper": 0.1406
      },
      "both": {
        "observed": 1,
        "mean": 2.207120712071207,
        "interval": [
          0,
          5
        ],
        "upper": 0.9206
      },
      "expected": 2.230537763896947,
      "product": {
        "observed": 0.05636979961691295,
        "mean": -0.000397824117299613,
        "interval": [
          -0.08065822032246145,
          0.08357494016168902
        ],
        "upper": 0.0856
      },
      "one_per_dam": {
        "observed": 0.046186705288507775,
        "mean": -0.0005794671365995322,
        "interval": [
          -0.0839303862487348,
          0.08612495170965846
        ],
        "upper": 0.1311
      }
    },
    "different_area": {
      "n": 8,
      "dams": 8,
      "agreement": {
        "observed": 8,
        "mean": 4.585758575857586,
        "interval": [
          2,
          7
        ],
        "upper": 0.0086
      },
      "both": {
        "observed": 1,
        "mean": 1.4824482448244825,
        "interval": [
          0,
          3
        ],
        "upper": 0.845
      },
      "expected": 1.5052686641100825,
      "product": {
        "observed": 0.11929082405580078,
        "mean": -0.0010730955567590118,
        "interval": [
          -0.12290415230065614,
          0.12632962744275558
        ],
        "upper": 0.0323
      },
      "one_per_dam": {
        "observed": 0.11929082405580078,
        "mean": -0.0010730955567590118,
        "interval": [
          -0.12290415230065614,
          0.12632962744275558
        ],
        "upper": 0.0323
      }
    },
    "same": {
      "n": 295,
      "dams": 247,
      "agreement": {
        "observed": 187,
        "mean": 154.64676467646765,
        "interval": [
          139,
          171
        ],
        "upper": 0.0001
      },
      "both": {
        "observed": 90,
        "mean": 70.77567756775677,
        "interval": [
          58,
          84
        ],
        "upper": 0.003
      },
      "expected": 70.83960888146946,
      "product": {
        "observed": 0.02528534307957135,
        "mean": -0.00003674861595332329,
        "interval": [
          -0.020822100802234796,
          0.021043544410895742
        ],
        "upper": 0.0079
      },
      "one_per_dam": {
        "observed": 0.03443801803443796,
        "mean": -0.00007011953950267993,
        "interval": [
          -0.02280498367036693,
          0.022532170745088377
        ],
        "upper": 0.0013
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
        "observed": 0.029806226390977977,
        "mean": -0.00007656777152886087,
        "interval": [
          -0.018511223472639362,
          0.01870785482453301
        ],
        "upper": 0.0009
      },
      "one_per_dam": {
        "observed": 0.036639168054052255,
        "mean": -0.00009532310406438631,
        "interval": [
          -0.020311347516282482,
          0.020045013907412593
        ],
        "upper": 0.0003
      }
    }
  },
  "stablemain": {
    "support": {
      "same": 265,
      "different_area": 5,
      "unknown": 41,
      "ambiguous": 2,
      "different_other": 9
    },
    "original": 203,
    "strong": 158,
    "added": 78,
    "contrast": {
      "delta": 0.01374006703785247,
      "null95": [
        -0.09202334372936502,
        0.09745729917651975
      ],
      "abs_tail": 0.7743
    },
    "original_diff": {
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
      "expected": 1.1910210002089976,
      "product": {
        "observed": 0.033685347497672456,
        "mean": 0.0005888557115919423,
        "interval": [
          -0.09532941777371542,
          0.10308916807007988
        ],
        "upper": 0.2471
      },
      "one_per_dam": {
        "observed": 0.013013382367933753,
        "mean": 0.001084167637173423,
        "interval": [
          -0.09655850223907653,
          0.10873606000074254
        ],
        "upper": 0.3993
      }
    },
    "strong_diff": {
      "n": 8,
      "dams": 7,
      "agreement": {
        "observed": 7,
        "mean": 4.341134113411341,
        "interval": [
          2,
          7
        ],
        "upper": 0.0582
      },
      "both": {
        "observed": 0,
        "mean": 0.9841984198419842,
        "interval": [
          0,
          3
        ],
        "upper": 1
      },
      "expected": 0.9983801292964734,
      "product": {
        "observed": 0.08893000260098521,
        "mean": 0.0005109175502763378,
        "interval": [
          -0.14106977549688188,
          0.1499529955117585
        ],
        "upper": 0.1253
      },
      "one_per_dam": {
        "observed": 0.07557835955319447,
        "mean": 0.0009211064490822656,
        "interval": [
          -0.15026789616214534,
          0.1589483923774699
        ],
        "upper": 0.1771
      }
    },
    "new_diff": {
      "n": 2,
      "dams": 2,
      "agreement": {
        "observed": 2,
        "mean": 1.1746174617461747,
        "interval": [
          0,
          2
        ],
        "upper": 0.3412
      },
      "both": {
        "observed": 0,
        "mean": 0.1563156315631563,
        "interval": [
          0,
          1
        ],
        "upper": 1
      },
      "expected": 0.1585481351989503,
      "product": {
        "observed": 0.07927406759947514,
        "mean": -0.0007663790686559042,
        "interval": [
          -0.257608155573474,
          0.2573562786003687
        ],
        "upper": 0.3991
      },
      "one_per_dam": {
        "observed": 0.07927406759947514,
        "mean": -0.0007663790686559042,
        "interval": [
          -0.257608155573474,
          0.2573562786003687
        ],
        "upper": 0.3991
      }
    },
    "unknown": {
      "n": 41,
      "dams": 40,
      "agreement": {
        "observed": 27,
        "mean": 22.07250725072507,
        "interval": [
          16,
          28
        ],
        "upper": 0.0688
      },
      "both": {
        "observed": 20,
        "mean": 10.06050605060506,
        "interval": [
          6,
          15
        ],
        "upper": 0.0002
      },
      "expected": 10.059656390200702,
      "product": {
        "observed": 0.035975887390397886,
        "mean": -0.00008343603410095846,
        "interval": [
          -0.05239429641906279,
          0.05098248552690691
        ],
        "upper": 0.0866
      },
      "one_per_dam": {
        "observed": 0.03575750070824853,
        "mean": -0.00013384055202943964,
        "interval": [
          -0.053403442688585705,
          0.05147377419034136
        ],
        "upper": 0.0926
      }
    },
    "different": {
      "n": 14,
      "dams": 12,
      "agreement": {
        "observed": 9,
        "mean": 7.739373937393739,
        "interval": [
          4,
          11
        ],
        "upper": 0.3352
      },
      "both": {
        "observed": 0,
        "mean": 1.3390339033903391,
        "interval": [
          0,
          4
        ],
        "upper": 1
      },
      "expected": 1.3495691354079478,
      "product": {
        "observed": 0.04019802179792997,
        "mean": 0.00039525074298510653,
        "interval": [
          -0.08827710723867888,
          0.09625846937998878
        ],
        "upper": 0.1956
      },
      "one_per_dam": {
        "observed": 0.024056829906523986,
        "mean": 0.0007757431862018678,
        "interval": [
          -0.08919164939717765,
          0.10215502804663962
        ],
        "upper": 0.3048
      }
    },
    "different_area": {
      "n": 5,
      "dams": 5,
      "agreement": {
        "observed": 5,
        "mean": 2.976797679767977,
        "interval": [
          1,
          5
        ],
        "upper": 0.0656
      },
      "both": {
        "observed": 0,
        "mean": 0.5529552955295529,
        "interval": [
          0,
          2
        ],
        "upper": 1
      },
      "expected": 0.5578944051431912,
      "product": {
        "observed": 0.11157888102863825,
        "mean": 0.0009305330359999462,
        "interval": [
          -0.15792235405237207,
          0.16850796596517575
        ],
        "upper": 0.1254
      },
      "one_per_dam": {
        "observed": 0.11157888102863825,
        "mean": 0.0009305330359999462,
        "interval": [
          -0.15792235405237207,
          0.16850796596517575
        ],
        "upper": 0.1254
      }
    },
    "same": {
      "n": 265,
      "dams": 225,
      "agreement": {
        "observed": 168,
        "mean": 137.4795479547955,
        "interval": [
          122,
          153
        ],
        "upper": 0.0003
      },
      "both": {
        "observed": 80,
        "mean": 62.25712571257126,
        "interval": [
          50,
          74
        ],
        "upper": 0.0033
      },
      "expected": 62.27925856328395,
      "product": {
        "observed": 0.026457954760077503,
        "mean": 0.000022964584909354873,
        "interval": [
          -0.021954314882468812,
          0.0219844864299733
        ],
        "upper": 0.0113
      },
      "one_per_dam": {
        "observed": 0.03190018408962407,
        "mean": 0.000017465471839171653,
        "interval": [
          -0.023449187510032502,
          0.02363520440150697
        ],
        "upper": 0.004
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
        "observed": 0.029763979950532267,
        "mean": 0.00002430673372117494,
        "interval": [
          -0.019264555628400192,
          0.019847329131504818
        ],
        "upper": 0.0022
      },
      "one_per_dam": {
        "observed": 0.033609236024659664,
        "mean": 0.00003583096545963248,
        "interval": [
          -0.021068650015187523,
          0.0207023292916727
        ],
        "upper": 0.0013
      }
    }
  },
  "stablefine": {
    "support": {
      "same": 265,
      "different_area": 5,
      "unknown": 41,
      "ambiguous": 2,
      "different_other": 9
    },
    "original": 203,
    "strong": 158,
    "added": 78,
    "contrast": {
      "delta": 0.016136959629256795,
      "null95": [
        -0.09123715274188202,
        0.09486886169046828
      ],
      "abs_tail": 0.7284
    },
    "original_diff": {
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
      "expected": 1.1539579115042489,
      "product": {
        "observed": 0.03639344460392351,
        "mean": 0.00048443534431567614,
        "interval": [
          -0.09306293101269228,
          0.09957128024090017
        ],
        "upper": 0.2281
      },
      "one_per_dam": {
        "observed": 0.016916469313837286,
        "mean": 0.0009149313667807872,
        "interval": [
          -0.09359618611190759,
          0.1066372792800396
        ],
        "upper": 0.361
      }
    },
    "strong_diff": {
      "n": 8,
      "dams": 7,
      "agreement": {
        "observed": 7,
        "mean": 4.318431843184318,
        "interval": [
          2,
          7
        ],
        "upper": 0.0561
      },
      "both": {
        "observed": 0,
        "mean": 0.9456945694569457,
        "interval": [
          0,
          3
        ],
        "upper": 1
      },
      "expected": 0.9628351079142881,
      "product": {
        "observed": 0.0947611519512602,
        "mean": 0.0004857744780522845,
        "interval": [
          -0.13839662063923647,
          0.14755732811787173
        ],
        "upper": 0.1
      },
      "one_per_dam": {
        "observed": 0.0821788065536917,
        "mean": 0.0008808861025759869,
        "interval": [
          -0.1436707155371773,
          0.15767132535123013
        ],
        "upper": 0.1519
      }
    },
    "new_diff": {
      "n": 2,
      "dams": 2,
      "agreement": {
        "observed": 2,
        "mean": 1.18991899189919,
        "interval": [
          0,
          2
        ],
        "upper": 0.3461
      },
      "both": {
        "observed": 0,
        "mean": 0.1626162616261626,
        "interval": [
          0,
          1
        ],
        "upper": 1
      },
      "expected": 0.16420990936547927,
      "product": {
        "observed": 0.08210495468273964,
        "mean": -0.00017530223565461654,
        "interval": [
          -0.2547093655049417,
          0.26215869927572366
        ],
        "upper": 0.4032
      },
      "one_per_dam": {
        "observed": 0.08210495468273964,
        "mean": -0.00017530223565461654,
        "interval": [
          -0.2547093655049417,
          0.26215869927572366
        ],
        "upper": 0.4032
      }
    },
    "unknown": {
      "n": 41,
      "dams": 40,
      "agreement": {
        "observed": 27,
        "mean": 21.80928092809281,
        "interval": [
          16,
          28
        ],
        "upper": 0.0587
      },
      "both": {
        "observed": 20,
        "mean": 9.944394439443945,
        "interval": [
          5,
          15
        ],
        "upper": 0.0003
      },
      "expected": 9.951776696906185,
      "product": {
        "observed": 0.03789409116133128,
        "mean": -0.0003613365432585311,
        "interval": [
          -0.05268446451820875,
          0.05045360489047142
        ],
        "upper": 0.0732
      },
      "one_per_dam": {
        "observed": 0.03728053370360814,
        "mean": -0.0003821292089155409,
        "interval": [
          -0.052972158712270845,
          0.05095785643482935
        ],
        "upper": 0.0805
      }
    },
    "different": {
      "n": 14,
      "dams": 12,
      "agreement": {
        "observed": 9,
        "mean": 7.71977197719772,
        "interval": [
          4,
          11
        ],
        "upper": 0.3295
      },
      "both": {
        "observed": 0,
        "mean": 1.3064306430643065,
        "interval": [
          0,
          4
        ],
        "upper": 1
      },
      "expected": 1.3181678208697285,
      "product": {
        "observed": 0.04292366032946867,
        "mean": 0.0003901871186056337,
        "interval": [
          -0.08705816149649648,
          0.09378453217080975
        ],
        "upper": 0.1779
      },
      "one_per_dam": {
        "observed": 0.027781216875321018,
        "mean": 0.0007332257663748862,
        "interval": [
          -0.08904368755387168,
          0.10125343690459027
        ],
        "upper": 0.2763
      }
    },
    "different_area": {
      "n": 5,
      "dams": 5,
      "agreement": {
        "observed": 5,
        "mean": 2.965096509650965,
        "interval": [
          1,
          5
        ],
        "upper": 0.0618
      },
      "both": {
        "observed": 0,
        "mean": 0.5631563156315632,
        "interval": [
          0,
          2
        ],
        "upper": 1
      },
      "expected": 0.5712235458578975,
      "product": {
        "observed": 0.1142447091715795,
        "mean": 0.0006692272891459587,
        "interval": [
          -0.15674910405666775,
          0.16670302795308217
        ],
        "upper": 0.1201
      },
      "one_per_dam": {
        "observed": 0.1142447091715795,
        "mean": 0.0006692272891459587,
        "interval": [
          -0.15674910405666775,
          0.16670302795308217
        ],
        "upper": 0.1201
      }
    },
    "same": {
      "n": 265,
      "dams": 225,
      "agreement": {
        "observed": 168,
        "mean": 138.26732673267327,
        "interval": [
          123,
          154
        ],
        "upper": 0.0001
      },
      "both": {
        "observed": 80,
        "mean": 62.34243424342434,
        "interval": [
          50,
          75
        ],
        "upper": 0.0029
      },
      "expected": 62.370619338398356,
      "product": {
        "observed": 0.026786700700211875,
        "mean": 0.00011731603428746202,
        "interval": [
          -0.021610243738166147,
          0.02246862377238765
        ],
        "upper": 0.0104
      },
      "one_per_dam": {
        "observed": 0.032525058077585205,
        "mean": 0.00010697215634358805,
        "interval": [
          -0.023626797341685334,
          0.023466471183714255
        ],
        "upper": 0.0036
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
      "expected": 74.31520319914073,
      "product": {
        "observed": 0.030375522859983052,
        "mean": 0.00006137684147502179,
        "interval": [
          -0.019388139872647422,
          0.0199480189516343
        ],
        "upper": 0.0018
      },
      "one_per_dam": {
        "observed": 0.03446252950463762,
        "mean": 0.00005631529115025286,
        "interval": [
          -0.021229192337211607,
          0.02075128655423767
        ],
        "upper": 0.0008
      }
    }
  }
}
```
</details>
