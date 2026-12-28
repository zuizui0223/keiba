# Common anchor decomposition of maternal versus paternal concordance

28 December 2026 JST. Follow-up to [PR188](HALF_SISTER_PRODUCER_RESULTS_20261227.md). The prior same-producer restriction changed both focal mares and their matched partners, so the observed attenuation could not isolate either contribution.

## Frozen comparison

Use the PR188 binary observed racing-offspring endpoint and fixed owner-total logit model, with the same two archived race datasets, race-to-registration bridge and 9,999 shared fitted allocations. This is a selected pool of mares in maternal pairs with both outcomes movable. Match either sister by the same performance, birth and start-count distance as PR188, without using the individual outcomes in matching.

Define U as the unrestricted producer choice and S as the same-producer choice. On the intersection of anchors, each anchor receives the two alternative pairs of partners. If D denotes the average maternal minus paternal centered product, the deterministic identity is

    D(U_all) - D(S) =
       [D(U_all) - D(U_common)] + [D(U_common) - D(S)].

The first bracket is anchor composition, the second is rematching on identical anchors. For each anchor the second term splits exactly into maternal substitution r_a(r_bU − r_bS) and paternal substitution r_a(r_cS − r_cU), where r=y−q. Report the number switching each partner. Shared fitted draws, two-sided absolute tail and equal-producer weighting describe the joint null reference. They do not test equality under arbitrary nonzero family effects or establish mediation. The different-producer versus same-producer intersection is reported separately.

## Source definitions

The primary route uses Yuma Japan producer code, name and locality. A second route uses Sports Navi producer names combined with recorded locality, in the absence of accessible numerical producer codes. The second route is a proxy (ambiguity remains despite exact normalized labels and locality). Both require focal name, year, sex and strict maternal name, or paired same external dam and verified distinct source sires, as in PR187. Exact registration-bridge ID is used. Exclude unresolved records. Distinct labels and same locality can represent different producers; identical names and places can conceal separate entities. The labels are not actual breeding-farm location.

Yuma run 52203511008 timed out on robots.txt in both attempts. Availability check 52203966477 also failed to reach Yuma and Keiba Lab. Sports Navi returned 404 for robots.txt and provided a public profile with sex, birth date, producer, locality, sire and dam (format check 52204143416). The alternate route samples sequentially at at least one second between requests and stops on 403/429. No individual crosswalk or raw rows are exported.

## Result: anchor composition dominates point-estimate attenuation

[Successful Sports Navi run](https://github.com/zuizui0223/keiba/actions/runs/52204263427) at 4b913bc7637aba55dc8321291924c8e2aa165b42. All 648 profiles processed, strict matches 413, parsed nonmatching maternal names 235 (184 with matching sire). Pair eligibility retained 561 mares, exactly the previous aggregate counts. Unrestricted 495-anchor results and all four owner/model unrestricted estimates reproduce the prior linked run. Same-producer plus locality selects 145 anchors versus 160 with Yuma producer code alone; this is a source/definition sensitivity, not independent biological replication.

| Owner / spline | U all | Common n | U common | S common | Composition part | Rematching part | Composition share of observed decline | Rematching absolute joint-null tail |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| lastmain | 0.02874 | 145 | 0.00546 | 0.00294 | 0.02328 | 0.00252 | 90.2% | 0.9039 |
| lastfine | 0.02813 | 145 | 0.00735 | 0.00430 | 0.02078 | 0.00305 | 87.2% | 0.8779 |
| stablemain | 0.02930 | 132 | 0.00726 | -0.00421 | 0.02204 | 0.01147 | 65.8% | 0.5692 |
| stablefine | 0.02913 | 132 | 0.00967 | -0.00231 | 0.01946 | 0.01198 | 61.9% | 0.5451 |

Main same-anchor contrast: U 90 maternal agreements vs 85 paternal; S 91 vs 79. In this example raw agreement difference increases under producer matching, even though the centered-product difference decreases. The unrestricted versus restricted common-anchor difference is 0.00252 (reference −0.03952 to 0.03945; absolute tail 0.9039). Six maternal partners and 106 paternal partners change, with contributions 0.00016 and 0.00235 to the observed difference. The producer-equal weighted replacement difference is 0.01387 with a broad reference (−0.08259 to 0.07902). With stable labels the replacement difference is 0.01147, also within its reference. There were zero focal mares with both fully same and fully different producer partners available. A direct same-versus-different comparison of both roles within those anchors is therefore unsupported.

The 90.2% refers only to the point-estimate accounting for the main last-owner model; across the four predefined lanes the composition part is 61.9%–90.2%. It does not establish causal bias or a percentage of breeder influence. Same-producer support selects mainly a different group of mares (12 name-place groups, including 65 anchor comparisons in the largest group), and partner matching distances differ. The previous attenuation cannot be interpreted as showing that common producer accounts for familial resemblance. This diagnostic leaves a genuinely independent farm/management mechanism and actual genetic or maternal effects unresolved. The endpoint remains racing offspring linkage, not observed reproductive participation.

Verified the two decomposition identities for all four lanes directly from job output, plus synthetic partner-selection reversal and parser tests. No new hypothesis test for the composition share. Reproduction: scripts/ecology_half_sister_common_navi.py with the two verified archives at tmp/private; run scripts/check_half_sister_common_navi.py and scripts/check_half_sister_common_anchor.py for the synthetic checks.

<details><summary>Aggregate output</summary>

```json
{
  "lastmain": {
    "pool": 648,
    "eligible": 561,
    "same": {
      "n": 145,
      "mares": 202,
      "farms": 12,
      "dams": 96,
      "sires": 23,
      "maternal": 91,
      "paternal": 79,
      "m_only": 36,
      "p_only": 24,
      "m_product": 0.020863642375006958,
      "p_product": 0.017923777024080285,
      "gap": {
        "observed": 0.002939865350926668,
        "mean": 0.0001752590270087916,
        "interval": [
          -0.052723026437730094,
          0.053069078922866726
        ],
        "upper": 0.4592
      },
      "agreement_gap": {
        "observed": 0.08275862068965523,
        "mean": -0.0035286287249414595,
        "interval": [
          -0.13103448275862073,
          0.13103448275862067
        ],
        "upper": 0.1137
      },
      "abs_tail": 0.9135,
      "farm_loo": [
        -0.006379831026334472,
        0.010814683211722341
      ],
      "sire_loo": [
        -0.005712890623897973,
        0.01783258946567196
      ],
      "largest_farm": 65,
      "mean_perf_distance": 0.14881031792306018
    },
    "nonoverlap": {
      "n": 43,
      "mares": 129,
      "farms": 12,
      "dams": 43,
      "sires": 20,
      "maternal": 29,
      "paternal": 23,
      "m_only": 12,
      "p_only": 6,
      "m_product": 0.02699486078686343,
      "p_product": 0.015808323015509728,
      "gap": {
        "observed": 0.011186537771353689,
        "mean": 0.00047627067517618085,
        "interval": [
          -0.07868280302580968,
          0.08029315200853895
        ],
        "upper": 0.3954
      },
      "agreement_gap": {
        "observed": 0.13953488372093026,
        "mean": 0.014592156890107618,
        "interval": [
          -0.18604651162790697,
          0.2093023255813954
        ],
        "upper": 0.1299
      },
      "abs_tail": 0.7793,
      "farm_loo": [
        -0.004214403334613143,
        0.034481762029529225
      ],
      "sire_loo": [
        -0.01563201478312213,
        0.022579763552641345
      ],
      "largest_farm": 18,
      "mean_perf_distance": 0.11654242938962084
    },
    "close": {
      "n": 73,
      "mares": 128,
      "farms": 9,
      "dams": 54,
      "sires": 21,
      "maternal": 48,
      "paternal": 46,
      "m_only": 16,
      "p_only": 14,
      "m_product": 0.02919417989651698,
      "p_product": 0.02038028118121729,
      "gap": {
        "observed": 0.008813898715299685,
        "mean": 0.0002525033580872309,
        "interval": [
          -0.07098668476997654,
          0.07204694811558388
        ],
        "upper": 0.4056
      },
      "agreement_gap": {
        "observed": 0.0273972602739726,
        "mean": 0.0018426500184265007,
        "interval": [
          -0.1643835616438356,
          0.1780821917808219
        ],
        "upper": 0.4107
      },
      "abs_tail": 0.8047,
      "farm_loo": [
        0.0032508703779219397,
        0.013532733912876597
      ],
      "sire_loo": [
        -0.010167623807667446,
        0.02693389970273367
      ],
      "largest_farm": 35,
      "mean_perf_distance": 0.04895688885366477
    },
    "three_owners": {
      "n": 127,
      "mares": 186,
      "farms": 11,
      "dams": 86,
      "sires": 21,
      "maternal": 81,
      "paternal": 71,
      "m_only": 33,
      "p_only": 23,
      "m_product": 0.01853504716111083,
      "p_product": 0.019292671703893507,
      "gap": {
        "observed": -0.0007576245427826646,
        "mean": 0.0001719217114588131,
        "interval": [
          -0.055332968759295054,
          0.05670633603674508
        ],
        "upper": 0.5096
      },
      "agreement_gap": {
        "observed": 0.07874015748031493,
        "mean": -0.007310179836881326,
        "interval": [
          -0.14960629921259838,
          0.13385826771653547
        ],
        "upper": 0.1307
      },
      "abs_tail": 0.9792,
      "farm_loo": [
        -0.011046225477022269,
        0.006569248878568143
      ],
      "sire_loo": [
        -0.011449870661034924,
        0.016153321278708044
      ],
      "largest_farm": 58,
      "mean_perf_distance": 0.14451163947640852
    },
    "different": {
      "n": 25,
      "mares": 54,
      "farms": 20,
      "dams": 15,
      "sires": 20,
      "maternal": 19,
      "paternal": 14,
      "m_only": 6,
      "p_only": 1,
      "m_product": 0.07381538912976088,
      "p_product": 0.027148690617360097,
      "gap": {
        "observed": 0.04666669851240079,
        "mean": -0.000846330070405061,
        "interval": [
          -0.11997719769090079,
          0.11855002513028355
        ],
        "upper": 0.2117
      },
      "agreement_gap": {
        "observed": 0.19999999999999996,
        "mean": 0.028050805080508053,
        "interval": [
          -0.24000000000000005,
          0.31999999999999995
        ],
        "upper": 0.1449
      },
      "abs_tail": 0.4329,
      "farm_loo": [
        0.03068472109360268,
        0.05957127009310466
      ],
      "sire_loo": [
        0.03068472109360268,
        0.06139961574214645
      ],
      "largest_farm": 4,
      "mean_perf_distance": 0.06660524708020972
    },
    "unrestricted": {
      "n": 495,
      "mares": 547,
      "farms": 129,
      "dams": 257,
      "sires": 52,
      "maternal": 317,
      "paternal": 269,
      "m_only": 134,
      "p_only": 86,
      "m_product": 0.03019371062864893,
      "p_product": 0.0014504965965909456,
      "gap": {
        "observed": 0.028743214032057984,
        "mean": 0.00004002186988960792,
        "interval": [
          -0.028236201227735746,
          0.027583441437029607
        ],
        "upper": 0.0202
      },
      "agreement_gap": {
        "observed": 0.09696969696969704,
        "mean": 0.0027580535831360905,
        "interval": [
          -0.06666666666666671,
          0.0727272727272727
        ],
        "upper": 0.0035
      },
      "abs_tail": 0.0433,
      "farm_loo": [
        0.02501454412435451,
        0.034123970896567254
      ],
      "sire_loo": [
        0.024764354722622676,
        0.034920384410940884
      ],
      "largest_farm": 89,
      "mean_perf_distance": 0.07941388136479557
    },
    "same_town": {
      "n": 145,
      "mares": 202,
      "farms": 12,
      "dams": 96,
      "sires": 23,
      "maternal": 91,
      "paternal": 79,
      "m_only": 36,
      "p_only": 24,
      "m_product": 0.020863642375006958,
      "p_product": 0.017923777024080285,
      "gap": {
        "observed": 0.002939865350926668,
        "mean": 0.0001752590270087916,
        "interval": [
          -0.052723026437730094,
          0.053069078922866726
        ],
        "upper": 0.4592
      },
      "agreement_gap": {
        "observed": 0.08275862068965523,
        "mean": -0.0035286287249414595,
        "interval": [
          -0.13103448275862073,
          0.13103448275862067
        ],
        "upper": 0.1137
      },
      "abs_tail": 0.9135,
      "farm_loo": [
        -0.006379831026334472,
        0.010814683211722341
      ],
      "sire_loo": [
        -0.005712890623897973,
        0.01783258946567196
      ],
      "largest_farm": 65,
      "mean_perf_distance": 0.14881031792306018
    },
    "equal_breeder_weight": {
      "observed": -0.008014473855244168,
      "mean": 0.0004212739728408312,
      "interval": [
        -0.0947657130495317,
        0.09853476149685181
      ],
      "upper": 0.5678
    },
    "common_unrestricted_same": {
      "n": 145,
      "left": {
        "n": 145,
        "mares": 247,
        "farms": 12,
        "dams": 96,
        "sires": 23,
        "maternal": 90,
        "paternal": 85,
        "m_only": 32,
        "p_only": 27,
        "m_product": 0.02102723884336117,
        "p_product": 0.015568938941455484,
        "gap": {
          "observed": 0.005458299901905683,
          "mean": 0.0003505077387354118,
          "interval": [
            -0.04897821777487684,
            0.04942050641334686
          ],
          "upper": 0.4193
        },
        "agreement_gap": {
          "observed": 0.034482758620689724,
          "mean": -0.02130764800617993,
          "interval": [
            -0.13793103448275862,
            0.09655172413793112
          ],
          "upper": 0.1958
        },
        "abs_tail": 0.8286,
        "farm_loo": [
          -0.0006462136223204788,
          0.010646211056791663
        ],
        "sire_loo": [
          -0.0038075232934568983,
          0.014985772336915231
        ],
        "largest_farm": 65,
        "mean_perf_distance": 0.05629718675780936
      },
      "right": {
        "n": 145,
        "mares": 202,
        "farms": 12,
        "dams": 96,
        "sires": 23,
        "maternal": 91,
        "paternal": 79,
        "m_only": 36,
        "p_only": 24,
        "m_product": 0.020863642375006958,
        "p_product": 0.017923777024080285,
        "gap": {
          "observed": 0.002939865350926668,
          "mean": 0.0001752590270087916,
          "interval": [
            -0.052723026437730094,
            0.053069078922866726
          ],
          "upper": 0.4592
        },
        "agreement_gap": {
          "observed": 0.08275862068965523,
          "mean": -0.0035286287249414595,
          "interval": [
            -0.13103448275862073,
            0.13103448275862067
          ],
          "upper": 0.1137
        },
        "abs_tail": 0.9135,
        "farm_loo": [
          -0.006379831026334472,
          0.010814683211722341
        ],
        "sire_loo": [
          -0.005712890623897973,
          0.01783258946567196
        ],
        "largest_farm": 65,
        "mean_perf_distance": 0.14881031792306018
      },
      "left_all": {
        "n": 495,
        "mares": 547,
        "farms": 129,
        "dams": 257,
        "sires": 52,
        "maternal": 317,
        "paternal": 269,
        "m_only": 134,
        "p_only": 86,
        "m_product": 0.03019371062864893,
        "p_product": 0.0014504965965909456,
        "gap": {
          "observed": 0.028743214032057984,
          "mean": 0.00004002186988960792,
          "interval": [
            -0.028236201227735746,
            0.027583441437029607
          ],
          "upper": 0.0202
        },
        "agreement_gap": {
          "observed": 0.09696969696969704,
          "mean": 0.0027580535831360905,
          "interval": [
            -0.06666666666666671,
            0.0727272727272727
          ],
          "upper": 0.0035
        },
        "abs_tail": 0.0433,
        "farm_loo": [
          0.02501454412435451,
          0.034123970896567254
        ],
        "sire_loo": [
          0.024764354722622676,
          0.034920384410940884
        ],
        "largest_farm": 89,
        "mean_perf_distance": 0.07941388136479557
      },
      "selection": 0.023284914130152302,
      "replacement": {
        "observed": 0.0025184345509790184,
        "mean": 0.0001752487117266181,
        "interval": [
          -0.03952365636867266,
          0.03944998504948669
        ],
        "upper": 0.4542
      },
      "abs_tail": 0.9039,
      "maternal_switches": 6,
      "paternal_switches": 106,
      "switched_both": 6,
      "maternal_part": 0.00016359646835421417,
      "paternal_part": 0.0023548380826248034,
      "equal_breeder": {
        "observed": 0.013868709208455201,
        "mean": 0.00007402955035181106,
        "interval": [
          -0.08259459740647009,
          0.07902024248602021
        ],
        "upper": 0.3655
      },
      "farms": 12,
      "largest": 65
    },
    "common_different_same": {
      "n": 0
    }
  },
  "lastfine": {
    "pool": 648,
    "eligible": 561,
    "same": {
      "n": 145,
      "mares": 202,
      "farms": 12,
      "dams": 96,
      "sires": 23,
      "maternal": 91,
      "paternal": 79,
      "m_only": 36,
      "p_only": 24,
      "m_product": 0.022303956297775394,
      "p_product": 0.01800165069800421,
      "gap": {
        "observed": 0.004302305599771193,
        "mean": 0.00009698582122330063,
        "interval": [
          -0.05309879232422326,
          0.05303934733268828
        ],
        "upper": 0.4382
      },
      "agreement_gap": {
        "observed": 0.08275862068965523,
        "mean": 0.0017208617413465486,
        "interval": [
          -0.13103448275862073,
          0.13793103448275856
        ],
        "upper": 0.1289
      },
      "abs_tail": 0.8696,
      "farm_loo": [
        -0.004509668737347905,
        0.010279424419024751
      ],
      "sire_loo": [
        -0.0027751370434461508,
        0.018936277048665625
      ],
      "largest_farm": 65,
      "mean_perf_distance": 0.14881031792306018
    },
    "nonoverlap": {
      "n": 43,
      "mares": 129,
      "farms": 12,
      "dams": 43,
      "sires": 20,
      "maternal": 29,
      "paternal": 23,
      "m_only": 12,
      "p_only": 6,
      "m_product": 0.029598838789666772,
      "p_product": 0.016819555825422963,
      "gap": {
        "observed": 0.012779282964243816,
        "mean": 0.00033213025184676835,
        "interval": [
          -0.07809340669854099,
          0.07973569515994576
        ],
        "upper": 0.3796
      },
      "agreement_gap": {
        "observed": 0.13953488372093026,
        "mean": 0.02290461604299965,
        "interval": [
          -0.16279069767441867,
          0.2093023255813954
        ],
        "upper": 0.1477
      },
      "abs_tail": 0.7534,
      "farm_loo": [
        -0.0015129730548422622,
        0.03215922553651162
      ],
      "sire_loo": [
        -0.014613915125649617,
        0.022682736965870375
      ],
      "largest_farm": 18,
      "mean_perf_distance": 0.11654242938962084
    },
    "close": {
      "n": 73,
      "mares": 128,
      "farms": 9,
      "dams": 54,
      "sires": 21,
      "maternal": 48,
      "paternal": 46,
      "m_only": 16,
      "p_only": 14,
      "m_product": 0.02714431180988163,
      "p_product": 0.02181023847597494,
      "gap": {
        "observed": 0.005334073333906702,
        "mean": 0.00032636108563809465,
        "interval": [
          -0.07155796701773608,
          0.07302872173427093
        ],
        "upper": 0.4427
      },
      "agreement_gap": {
        "observed": 0.0273972602739726,
        "mean": 0.010053060100530602,
        "interval": [
          -0.1643835616438356,
          0.17808219178082196
        ],
        "upper": 0.4511
      },
      "abs_tail": 0.8748,
      "farm_loo": [
        -0.00023430405083021928,
        0.011708099399242562
      ],
      "sire_loo": [
        -0.012418944599490117,
        0.022962209189966876
      ],
      "largest_farm": 35,
      "mean_perf_distance": 0.04895688885366477
    },
    "three_owners": {
      "n": 127,
      "mares": 186,
      "farms": 11,
      "dams": 86,
      "sires": 21,
      "maternal": 81,
      "paternal": 71,
      "m_only": 33,
      "p_only": 23,
      "m_product": 0.02011395763543318,
      "p_product": 0.019748663322401907,
      "gap": {
        "observed": 0.00036529431303127376,
        "mean": 0.00015821240761354922,
        "interval": [
          -0.055821865535662,
          0.05600798507175036
        ],
        "upper": 0.5019
      },
      "agreement_gap": {
        "observed": 0.07874015748031493,
        "mean": -0.001568660803088183,
        "interval": [
          -0.14173228346456695,
          0.1417322834645669
        ],
        "upper": 0.1512
      },
      "abs_tail": 0.9908,
      "farm_loo": [
        -0.010409307501854823,
        0.006298828842463518
      ],
      "sire_loo": [
        -0.00853104897916984,
        0.016964702487533376
      ],
      "largest_farm": 58,
      "mean_perf_distance": 0.14451163947640852
    },
    "different": {
      "n": 25,
      "mares": 54,
      "farms": 20,
      "dams": 15,
      "sires": 20,
      "maternal": 19,
      "paternal": 14,
      "m_only": 6,
      "p_only": 1,
      "m_product": 0.07430003250984347,
      "p_product": 0.02936823665892005,
      "gap": {
        "observed": 0.04493179585092344,
        "mean": -0.000873741279912226,
        "interval": [
          -0.11558200717572299,
          0.11651524247106144
        ],
        "upper": 0.2146
      },
      "agreement_gap": {
        "observed": 0.19999999999999996,
        "mean": 0.021830183018301832,
        "interval": [
          -0.24000000000000005,
          0.28
        ],
        "upper": 0.1322
      },
      "abs_tail": 0.4415,
      "farm_loo": [
        0.029959550857153783,
        0.05621948898006191
      ],
      "sire_loo": [
        0.029959550857153783,
        0.05984290166442714
      ],
      "largest_farm": 4,
      "mean_perf_distance": 0.06660524708020972
    },
    "unrestricted": {
      "n": 495,
      "mares": 547,
      "farms": 129,
      "dams": 257,
      "sires": 52,
      "maternal": 317,
      "paternal": 269,
      "m_only": 134,
      "p_only": 86,
      "m_product": 0.030710039458050713,
      "p_product": 0.0025782224307895835,
      "gap": {
        "observed": 0.028131817027261134,
        "mean": -0.00008821817925744548,
        "interval": [
          -0.027998887509963877,
          0.028180854209203205
        ],
        "upper": 0.0254
      },
      "agreement_gap": {
        "observed": 0.09696969696969704,
        "mean": 0.003806239209779564,
        "interval": [
          -0.06464646464646473,
          0.07474747474747473
        ],
        "upper": 0.0047
      },
      "abs_tail": 0.0495,
      "farm_loo": [
        0.024288863236721445,
        0.032649979857989966
      ],
      "sire_loo": [
        0.024119135932957125,
        0.034105886927612475
      ],
      "largest_farm": 89,
      "mean_perf_distance": 0.07941388136479557
    },
    "same_town": {
      "n": 145,
      "mares": 202,
      "farms": 12,
      "dams": 96,
      "sires": 23,
      "maternal": 91,
      "paternal": 79,
      "m_only": 36,
      "p_only": 24,
      "m_product": 0.022303956297775394,
      "p_product": 0.01800165069800421,
      "gap": {
        "observed": 0.004302305599771193,
        "mean": 0.00009698582122330063,
        "interval": [
          -0.05309879232422326,
          0.05303934733268828
        ],
        "upper": 0.4382
      },
      "agreement_gap": {
        "observed": 0.08275862068965523,
        "mean": 0.0017208617413465486,
        "interval": [
          -0.13103448275862073,
          0.13793103448275856
        ],
        "upper": 0.1289
      },
      "abs_tail": 0.8696,
      "farm_loo": [
        -0.004509668737347905,
        0.010279424419024751
      ],
      "sire_loo": [
        -0.0027751370434461508,
        0.018936277048665625
      ],
      "largest_farm": 65,
      "mean_perf_distance": 0.14881031792306018
    },
    "equal_breeder_weight": {
      "observed": -0.009890197545416073,
      "mean": 0.000021822622344292598,
      "interval": [
        -0.09624651356881164,
        0.09822195579442924
      ],
      "upper": 0.5837
    },
    "common_unrestricted_same": {
      "n": 145,
      "left": {
        "n": 145,
        "mares": 247,
        "farms": 12,
        "dams": 96,
        "sires": 23,
        "maternal": 90,
        "paternal": 85,
        "m_only": 32,
        "p_only": 27,
        "m_product": 0.02249607461063543,
        "p_product": 0.015146588927548135,
        "gap": {
          "observed": 0.007349485683087303,
          "mean": 0.00022406011643817897,
          "interval": [
            -0.049432868951753875,
            0.049474403639050916
          ],
          "upper": 0.3894
        },
        "agreement_gap": {
          "observed": 0.034482758620689724,
          "mean": -0.019336416400260716,
          "interval": [
            -0.13793103448275862,
            0.10344827586206895
          ],
          "upper": 0.2079
        },
        "abs_tail": 0.7724,
        "farm_loo": [
          0.0018844703410612659,
          0.011798434875892461
        ],
        "sire_loo": [
          -0.0017833302274760517,
          0.016954853290422282
        ],
        "largest_farm": 65,
        "mean_perf_distance": 0.05629718675780936
      },
      "right": {
        "n": 145,
        "mares": 202,
        "farms": 12,
        "dams": 96,
        "sires": 23,
        "maternal": 91,
        "paternal": 79,
        "m_only": 36,
        "p_only": 24,
        "m_product": 0.022303956297775394,
        "p_product": 0.01800165069800421,
        "gap": {
          "observed": 0.004302305599771193,
          "mean": 0.00009698582122330063,
          "interval": [
            -0.05309879232422326,
            0.05303934733268828
          ],
          "upper": 0.4382
        },
        "agreement_gap": {
          "observed": 0.08275862068965523,
          "mean": 0.0017208617413465486,
          "interval": [
            -0.13103448275862073,
            0.13793103448275856
          ],
          "upper": 0.1289
        },
        "abs_tail": 0.8696,
        "farm_loo": [
          -0.004509668737347905,
          0.010279424419024751
        ],
        "sire_loo": [
          -0.0027751370434461508,
          0.018936277048665625
        ],
        "largest_farm": 65,
        "mean_perf_distance": 0.14881031792306018
      },
      "left_all": {
        "n": 495,
        "mares": 547,
        "farms": 129,
        "dams": 257,
        "sires": 52,
        "maternal": 317,
        "paternal": 269,
        "m_only": 134,
        "p_only": 86,
        "m_product": 0.030710039458050713,
        "p_product": 0.0025782224307895835,
        "gap": {
          "observed": 0.028131817027261134,
          "mean": -0.00008821817925744548,
          "interval": [
            -0.027998887509963877,
            0.028180854209203205
          ],
          "upper": 0.0254
        },
        "agreement_gap": {
          "observed": 0.09696969696969704,
          "mean": 0.003806239209779564,
          "interval": [
            -0.06464646464646473,
            0.07474747474747473
          ],
          "upper": 0.0047
        },
        "abs_tail": 0.0495,
        "farm_loo": [
          0.024288863236721445,
          0.032649979857989966
        ],
        "sire_loo": [
          0.024119135932957125,
          0.034105886927612475
        ],
        "largest_farm": 89,
        "mean_perf_distance": 0.07941388136479557
      },
      "selection": 0.02078233134417383,
      "replacement": {
        "observed": 0.0030471800833161084,
        "mean": 0.000127074295214876,
        "interval": [
          -0.03826247152936825,
          0.03940343550619129
        ],
        "upper": 0.4347
      },
      "abs_tail": 0.8779,
      "maternal_switches": 6,
      "paternal_switches": 106,
      "switched_both": 6,
      "maternal_part": 0.00019211831286003442,
      "paternal_part": 0.0028550617704560717,
      "equal_breeder": {
        "observed": 0.014838167193465809,
        "mean": 0.0002500267329435799,
        "interval": [
          -0.07945194190669211,
          0.080480457724304
        ],
        "upper": 0.3581
      },
      "farms": 12,
      "largest": 65
    },
    "common_different_same": {
      "n": 0
    }
  },
  "stablemain": {
    "pool": 584,
    "eligible": 506,
    "same": {
      "n": 132,
      "mares": 188,
      "farms": 11,
      "dams": 90,
      "sires": 22,
      "maternal": 82,
      "paternal": 71,
      "m_only": 32,
      "p_only": 21,
      "m_product": 0.014267632246780633,
      "p_product": 0.01847681831024366,
      "gap": {
        "observed": -0.00420918606346303,
        "mean": -0.00006979893537335605,
        "interval": [
          -0.056536682057534676,
          0.05653766487247247
        ],
        "upper": 0.5601
      },
      "agreement_gap": {
        "observed": 0.08333333333333337,
        "mean": -0.00533159376543715,
        "interval": [
          -0.14393939393939398,
          0.13636363636363635
        ],
        "upper": 0.1159
      },
      "abs_tail": 0.8774,
      "farm_loo": [
        -0.008251624440821082,
        0.003241981078016878
      ],
      "sire_loo": [
        -0.0148117725894357,
        0.011958408861341174
      ],
      "largest_farm": 59,
      "mean_perf_distance": 0.15555841710074378
    },
    "nonoverlap": {
      "n": 38,
      "mares": 114,
      "farms": 11,
      "dams": 38,
      "sires": 20,
      "maternal": 24,
      "paternal": 20,
      "m_only": 10,
      "p_only": 6,
      "m_product": 0.008687707278024238,
      "p_product": 0.01687854558207278,
      "gap": {
        "observed": -0.00819083830404854,
        "mean": 0.0004929587351072982,
        "interval": [
          -0.08587103896958341,
          0.08496662801953768
        ],
        "upper": 0.5838
      },
      "agreement_gap": {
        "observed": 0.10526315789473684,
        "mean": 0.013514509345671407,
        "interval": [
          -0.18421052631578955,
          0.23684210526315785
        ],
        "upper": 0.2285
      },
      "abs_tail": 0.8433,
      "farm_loo": [
        -0.03192901091615849,
        0.01507016759128085
      ],
      "sire_loo": [
        -0.024320262086957853,
        0.002641280286665469
      ],
      "largest_farm": 15,
      "mean_perf_distance": 0.12036353903262471
    },
    "close": {
      "n": 65,
      "mares": 113,
      "farms": 7,
      "dams": 48,
      "sires": 20,
      "maternal": 40,
      "paternal": 40,
      "m_only": 14,
      "p_only": 14,
      "m_product": 0.01753726309957501,
      "p_product": 0.018662060995018385,
      "gap": {
        "observed": -0.0011247978954433701,
        "mean": 0.000361564055331873,
        "interval": [
          -0.0785749069773158,
          0.07910686293460045
        ],
        "upper": 0.5161
      },
      "agreement_gap": {
        "observed": 0,
        "mean": -0.0017832552486017827,
        "interval": [
          -0.18461538461538463,
          0.18461538461538463
        ],
        "upper": 0.5231
      },
      "abs_tail": 0.9781,
      "farm_loo": [
        -0.008407892619306835,
        0.004638872062585954
      ],
      "sire_loo": [
        -0.020054968223086986,
        0.01879377679557856
      ],
      "largest_farm": 30,
      "mean_perf_distance": 0.04752604656275636
    },
    "three_owners": {
      "n": 115,
      "mares": 173,
      "farms": 10,
      "dams": 81,
      "sires": 20,
      "maternal": 73,
      "paternal": 63,
      "m_only": 30,
      "p_only": 20,
      "m_product": 0.013504583336681393,
      "p_product": 0.019374949539902667,
      "gap": {
        "observed": -0.005870366203221274,
        "mean": -0.00009177732286268627,
        "interval": [
          -0.05942659054143122,
          0.060275284953675894
        ],
        "upper": 0.5752
      },
      "agreement_gap": {
        "observed": 0.08695652173913049,
        "mean": -0.009299190788644081,
        "interval": [
          -0.15652173913043482,
          0.13913043478260867
        ],
        "upper": 0.1147
      },
      "abs_tail": 0.8437,
      "farm_loo": [
        -0.010136127307128253,
        0.0011667015311510188
      ],
      "sire_loo": [
        -0.018562072458261285,
        0.012734458839577033
      ],
      "largest_farm": 52,
      "mean_perf_distance": 0.1509692677426733
    },
    "different": {
      "n": 20,
      "mares": 45,
      "farms": 17,
      "dams": 12,
      "sires": 17,
      "maternal": 14,
      "paternal": 10,
      "m_only": 5,
      "p_only": 1,
      "m_product": 0.05273397785005111,
      "p_product": -0.013166867602906977,
      "gap": {
        "observed": 0.06590084545295809,
        "mean": 0.0008957688353953973,
        "interval": [
          -0.124872133811645,
          0.13210439913625682
        ],
        "upper": 0.158
      },
      "agreement_gap": {
        "observed": 0.19999999999999996,
        "mean": 0.03733873387338734,
        "interval": [
          -0.3,
          0.35
        ],
        "upper": 0.2008
      },
      "abs_tail": 0.3137,
      "farm_loo": [
        0.040226969688292376,
        0.08032628530911612
      ],
      "sire_loo": [
        0.040226969688292376,
        0.08640445901778795
      ],
      "largest_farm": 4,
      "mean_perf_distance": 0.07132937567272842
    },
    "unrestricted": {
      "n": 442,
      "mares": 489,
      "farms": 118,
      "dams": 231,
      "sires": 50,
      "maternal": 282,
      "paternal": 238,
      "m_only": 121,
      "p_only": 77,
      "m_product": 0.02894868415698974,
      "p_product": -0.00034834477665180336,
      "gap": {
        "observed": 0.02929702893364155,
        "mean": 0.00025919517842747065,
        "interval": [
          -0.029351537530342826,
          0.028572111533716586
        ],
        "upper": 0.0222
      },
      "agreement_gap": {
        "observed": 0.09954751131221717,
        "mean": 0.0007317473828830842,
        "interval": [
          -0.07466063348416291,
          0.07466063348416291
        ],
        "upper": 0.0056
      },
      "abs_tail": 0.0476,
      "farm_loo": [
        0.02537433115724702,
        0.03845113687549236
      ],
      "sire_loo": [
        0.024712849689441353,
        0.039753130898109786
      ],
      "largest_farm": 84,
      "mean_perf_distance": 0.08385545332666838
    },
    "same_town": {
      "n": 132,
      "mares": 188,
      "farms": 11,
      "dams": 90,
      "sires": 22,
      "maternal": 82,
      "paternal": 71,
      "m_only": 32,
      "p_only": 21,
      "m_product": 0.014267632246780633,
      "p_product": 0.01847681831024366,
      "gap": {
        "observed": -0.00420918606346303,
        "mean": -0.00006979893537335605,
        "interval": [
          -0.056536682057534676,
          0.05653766487247247
        ],
        "upper": 0.5601
      },
      "agreement_gap": {
        "observed": 0.08333333333333337,
        "mean": -0.00533159376543715,
        "interval": [
          -0.14393939393939398,
          0.13636363636363635
        ],
        "upper": 0.1159
      },
      "abs_tail": 0.8774,
      "farm_loo": [
        -0.008251624440821082,
        0.003241981078016878
      ],
      "sire_loo": [
        -0.0148117725894357,
        0.011958408861341174
      ],
      "largest_farm": 59,
      "mean_perf_distance": 0.15555841710074378
    },
    "equal_breeder_weight": {
      "observed": 0.011116780772416698,
      "mean": 0.00022069981342651796,
      "interval": [
        -0.09659131924941258,
        0.09726138125029857
      ],
      "upper": 0.4039
    },
    "common_unrestricted_same": {
      "n": 132,
      "left": {
        "n": 132,
        "mares": 227,
        "farms": 11,
        "dams": 90,
        "sires": 22,
        "maternal": 81,
        "paternal": 75,
        "m_only": 30,
        "p_only": 24,
        "m_product": 0.014445665240283661,
        "p_product": 0.007183713519231108,
        "gap": {
          "observed": 0.007261951721052554,
          "mean": 0.00019939646578582138,
          "interval": [
            -0.05016849114644181,
            0.051474949142784304
          ],
          "upper": 0.3904
        },
        "agreement_gap": {
          "observed": 0.045454545454545414,
          "mean": -0.029540832871165903,
          "interval": [
            -0.15151515151515155,
            0.09848484848484851
          ],
          "upper": 0.1297
        },
        "abs_tail": 0.7707,
        "farm_loo": [
          0.0035157781290638904,
          0.017101064082104878
        ],
        "sire_loo": [
          -0.00420034738048705,
          0.0277027779907961
        ],
        "largest_farm": 59,
        "mean_perf_distance": 0.059196883324076736
      },
      "right": {
        "n": 132,
        "mares": 188,
        "farms": 11,
        "dams": 90,
        "sires": 22,
        "maternal": 82,
        "paternal": 71,
        "m_only": 32,
        "p_only": 21,
        "m_product": 0.014267632246780633,
        "p_product": 0.01847681831024366,
        "gap": {
          "observed": -0.00420918606346303,
          "mean": -0.00006979893537335605,
          "interval": [
            -0.056536682057534676,
            0.05653766487247247
          ],
          "upper": 0.5601
        },
        "agreement_gap": {
          "observed": 0.08333333333333337,
          "mean": -0.00533159376543715,
          "interval": [
            -0.14393939393939398,
            0.13636363636363635
          ],
          "upper": 0.1159
        },
        "abs_tail": 0.8774,
        "farm_loo": [
          -0.008251624440821082,
          0.003241981078016878
        ],
        "sire_loo": [
          -0.0148117725894357,
          0.011958408861341174
        ],
        "largest_farm": 59,
        "mean_perf_distance": 0.15555841710074378
      },
      "left_all": {
        "n": 442,
        "mares": 489,
        "farms": 118,
        "dams": 231,
        "sires": 50,
        "maternal": 282,
        "paternal": 238,
        "m_only": 121,
        "p_only": 77,
        "m_product": 0.02894868415698974,
        "p_product": -0.00034834477665180336,
        "gap": {
          "observed": 0.02929702893364155,
          "mean": 0.00025919517842747065,
          "interval": [
            -0.029351537530342826,
            0.028572111533716586
          ],
          "upper": 0.0222
        },
        "agreement_gap": {
          "observed": 0.09954751131221717,
          "mean": 0.0007317473828830842,
          "interval": [
            -0.07466063348416291,
            0.07466063348416291
          ],
          "upper": 0.0056
        },
        "abs_tail": 0.0476,
        "farm_loo": [
          0.02537433115724702,
          0.03845113687549236
        ],
        "sire_loo": [
          0.024712849689441353,
          0.039753130898109786
        ],
        "largest_farm": 84,
        "mean_perf_distance": 0.08385545332666838
      },
      "selection": 0.022035077212588995,
      "replacement": {
        "observed": 0.011471137784515584,
        "mean": 0.000269195401159181,
        "interval": [
          -0.03892627671339103,
          0.040233219004036376
        ],
        "upper": 0.2844
      },
      "abs_tail": 0.5692,
      "maternal_switches": 5,
      "paternal_switches": 91,
      "switched_both": 5,
      "maternal_part": 0.000178032993503031,
      "paternal_part": 0.011293104791012552,
      "equal_breeder": {
        "observed": 0.016925937186822768,
        "mean": -0.000006675980949200847,
        "interval": [
          -0.08335284832452947,
          0.07530834635686073
        ],
        "upper": 0.3423
      },
      "farms": 11,
      "largest": 59
    },
    "common_different_same": {
      "n": 0
    }
  },
  "stablefine": {
    "pool": 584,
    "eligible": 506,
    "same": {
      "n": 132,
      "mares": 188,
      "farms": 11,
      "dams": 90,
      "sires": 22,
      "maternal": 82,
      "paternal": 71,
      "m_only": 32,
      "p_only": 21,
      "m_product": 0.015319626109912157,
      "p_product": 0.01762872341645999,
      "gap": {
        "observed": -0.002309097306547831,
        "mean": 0.00025160153336026454,
        "interval": [
          -0.05638276228983816,
          0.05714399159469647
        ],
        "upper": 0.5312
      },
      "agreement_gap": {
        "observed": 0.08333333333333337,
        "mean": 0.0018812487309336988,
        "interval": [
          -0.14393939393939392,
          0.14393939393939392
        ],
        "upper": 0.1445
      },
      "abs_tail": 0.9404,
      "farm_loo": [
        -0.005439411166215338,
        0.002949531035045543
      ],
      "sire_loo": [
        -0.01101715708908439,
        0.01378914137178643
      ],
      "largest_farm": 59,
      "mean_perf_distance": 0.15555841710074378
    },
    "nonoverlap": {
      "n": 38,
      "mares": 114,
      "farms": 11,
      "dams": 38,
      "sires": 20,
      "maternal": 24,
      "paternal": 20,
      "m_only": 10,
      "p_only": 6,
      "m_product": 0.010066020783696266,
      "p_product": 0.016082352468142422,
      "gap": {
        "observed": -0.006016331684446146,
        "mean": 0.0006823422150888643,
        "interval": [
          -0.08548524891572942,
          0.08605898834577758
        ],
        "upper": 0.564
      },
      "agreement_gap": {
        "observed": 0.10526315789473684,
        "mean": 0.02405240524052405,
        "interval": [
          -0.1842105263157895,
          0.2368421052631579
        ],
        "upper": 0.2648
      },
      "abs_tail": 0.8872,
      "farm_loo": [
        -0.02726692787380994,
        0.012653212664502554
      ],
      "sire_loo": [
        -0.02139191122913424,
        0.004411664305241744
      ],
      "largest_farm": 15,
      "mean_perf_distance": 0.12036353903262471
    },
    "close": {
      "n": 65,
      "mares": 113,
      "farms": 7,
      "dams": 48,
      "sires": 20,
      "maternal": 40,
      "paternal": 40,
      "m_only": 14,
      "p_only": 14,
      "m_product": 0.0152019174632805,
      "p_product": 0.018705529992175923,
      "gap": {
        "observed": -0.0035036125288954276,
        "mean": 0.0007170285874577866,
        "interval": [
          -0.07822115741881014,
          0.0789222628030173
        ],
        "upper": 0.5395
      },
      "agreement_gap": {
        "observed": 0,
        "mean": 0.008142352696808143,
        "interval": [
          -0.18461538461538457,
          0.19999999999999996
        ],
        "upper": 0.5649
      },
      "abs_tail": 0.9318,
      "farm_loo": [
        -0.008683177848794077,
        0.0034246583898875755
      ],
      "sire_loo": [
        -0.02112656258501297,
        0.016114822470918236
      ],
      "largest_farm": 30,
      "mean_perf_distance": 0.04752604656275636
    },
    "three_owners": {
      "n": 115,
      "mares": 173,
      "farms": 10,
      "dams": 81,
      "sires": 20,
      "maternal": 73,
      "paternal": 63,
      "m_only": 30,
      "p_only": 20,
      "m_product": 0.014730645557675587,
      "p_product": 0.018971443212116856,
      "gap": {
        "observed": -0.004240797654441271,
        "mean": 0.00025226877523461564,
        "interval": [
          -0.05972740352045424,
          0.06038562065842413
        ],
        "upper": 0.5551
      },
      "agreement_gap": {
        "observed": 0.08695652173913049,
        "mean": -0.0018680128882453456,
        "interval": [
          -0.15652173913043477,
          0.14782608695652172
        ],
        "upper": 0.1422
      },
      "abs_tail": 0.8928,
      "farm_loo": [
        -0.007920139775423381,
        0.0010100393392054052
      ],
      "sire_loo": [
        -0.0147563748295982,
        0.014266220237748803
      ],
      "largest_farm": 52,
      "mean_perf_distance": 0.1509692677426733
    },
    "different": {
      "n": 20,
      "mares": 45,
      "farms": 17,
      "dams": 12,
      "sires": 17,
      "maternal": 14,
      "paternal": 10,
      "m_only": 5,
      "p_only": 1,
      "m_product": 0.055258967474947816,
      "p_product": -0.012005464531043359,
      "gap": {
        "observed": 0.06726443200599119,
        "mean": 0.0008407772836430243,
        "interval": [
          -0.1257568151445253,
          0.13217620253981435
        ],
        "upper": 0.1501
      },
      "agreement_gap": {
        "observed": 0.19999999999999996,
        "mean": 0.036978697869786976,
        "interval": [
          -0.29999999999999993,
          0.35
        ],
        "upper": 0.1958
      },
      "abs_tail": 0.2992,
      "farm_loo": [
        0.04291386136388317,
        0.08217824177529547
      ],
      "sire_loo": [
        0.04291386136388317,
        0.08855548734557497
      ],
      "largest_farm": 4,
      "mean_perf_distance": 0.07132937567272842
    },
    "unrestricted": {
      "n": 442,
      "mares": 489,
      "farms": 118,
      "dams": 231,
      "sires": 50,
      "maternal": 282,
      "paternal": 238,
      "m_only": 121,
      "p_only": 77,
      "m_product": 0.029324065413413303,
      "p_product": 0.00019553893820332136,
      "gap": {
        "observed": 0.02912852647520998,
        "mean": 0.00036129806934530025,
        "interval": [
          -0.028864299825513983,
          0.029373076176029057
        ],
        "upper": 0.0264
      },
      "agreement_gap": {
        "observed": 0.09954751131221717,
        "mean": 0.002706831769149765,
        "interval": [
          -0.07239819004524889,
          0.07692307692307698
        ],
        "upper": 0.0071
      },
      "abs_tail": 0.0504,
      "farm_loo": [
        0.025442775962051706,
        0.03739376710255501
      ],
      "sire_loo": [
        0.024568918916393224,
        0.039227137192978635
      ],
      "largest_farm": 84,
      "mean_perf_distance": 0.08385545332666838
    },
    "same_town": {
      "n": 132,
      "mares": 188,
      "farms": 11,
      "dams": 90,
      "sires": 22,
      "maternal": 82,
      "paternal": 71,
      "m_only": 32,
      "p_only": 21,
      "m_product": 0.015319626109912157,
      "p_product": 0.01762872341645999,
      "gap": {
        "observed": -0.002309097306547831,
        "mean": 0.00025160153336026454,
        "interval": [
          -0.05638276228983816,
          0.05714399159469647
        ],
        "upper": 0.5312
      },
      "agreement_gap": {
        "observed": 0.08333333333333337,
        "mean": 0.0018812487309336988,
        "interval": [
          -0.14393939393939392,
          0.14393939393939392
        ],
        "upper": 0.1445
      },
      "abs_tail": 0.9404,
      "farm_loo": [
        -0.005439411166215338,
        0.002949531035045543
      ],
      "sire_loo": [
        -0.01101715708908439,
        0.01378914137178643
      ],
      "largest_farm": 59,
      "mean_perf_distance": 0.15555841710074378
    },
    "equal_breeder_weight": {
      "observed": 0.01483227469597585,
      "mean": 0.0004888844904216642,
      "interval": [
        -0.09735080992990865,
        0.09775267424365684
      ],
      "upper": 0.3793
    },
    "common_unrestricted_same": {
      "n": 132,
      "left": {
        "n": 132,
        "mares": 227,
        "farms": 11,
        "dams": 90,
        "sires": 22,
        "maternal": 81,
        "paternal": 75,
        "m_only": 30,
        "p_only": 24,
        "m_product": 0.015358511249056541,
        "p_product": 0.005689499819843232,
        "gap": {
          "observed": 0.009669011429213309,
          "mean": 0.000422179197130648,
          "interval": [
            -0.05116896724972362,
            0.0520814535524205
          ],
          "upper": 0.3603
        },
        "agreement_gap": {
          "observed": 0.045454545454545414,
          "mean": -0.026198074352889834,
          "interval": [
            -0.1515151515151515,
            0.09848484848484851
          ],
          "upper": 0.1446
        },
        "abs_tail": 0.709,
        "farm_loo": [
          0.006333332619115048,
          0.01917740272707741
        ],
        "sire_loo": [
          -0.001414402362024176,
          0.029529859809335847
        ],
        "largest_farm": 59,
        "mean_perf_distance": 0.059196883324076736
      },
      "right": {
        "n": 132,
        "mares": 188,
        "farms": 11,
        "dams": 90,
        "sires": 22,
        "maternal": 82,
        "paternal": 71,
        "m_only": 32,
        "p_only": 21,
        "m_product": 0.015319626109912157,
        "p_product": 0.01762872341645999,
        "gap": {
          "observed": -0.002309097306547831,
          "mean": 0.00025160153336026454,
          "interval": [
            -0.05638276228983816,
            0.05714399159469647
          ],
          "upper": 0.5312
        },
        "agreement_gap": {
          "observed": 0.08333333333333337,
          "mean": 0.0018812487309336988,
          "interval": [
            -0.14393939393939392,
            0.14393939393939392
          ],
          "upper": 0.1445
        },
        "abs_tail": 0.9404,
        "farm_loo": [
          -0.005439411166215338,
          0.002949531035045543
        ],
        "sire_loo": [
          -0.01101715708908439,
          0.01378914137178643
        ],
        "largest_farm": 59,
        "mean_perf_distance": 0.15555841710074378
      },
      "left_all": {
        "n": 442,
        "mares": 489,
        "farms": 118,
        "dams": 231,
        "sires": 50,
        "maternal": 282,
        "paternal": 238,
        "m_only": 121,
        "p_only": 77,
        "m_product": 0.029324065413413303,
        "p_product": 0.00019553893820332136,
        "gap": {
          "observed": 0.02912852647520998,
          "mean": 0.00036129806934530025,
          "interval": [
            -0.028864299825513983,
            0.029373076176029057
          ],
          "upper": 0.0264
        },
        "agreement_gap": {
          "observed": 0.09954751131221717,
          "mean": 0.002706831769149765,
          "interval": [
            -0.07239819004524889,
            0.07692307692307698
          ],
          "upper": 0.0071
        },
        "abs_tail": 0.0504,
        "farm_loo": [
          0.025442775962051706,
          0.03739376710255501
        ],
        "sire_loo": [
          0.024568918916393224,
          0.039227137192978635
        ],
        "largest_farm": 84,
        "mean_perf_distance": 0.08385545332666838
      },
      "selection": 0.019459515045996672,
      "replacement": {
        "observed": 0.011978108735761142,
        "mean": 0.00017057766377038037,
        "interval": [
          -0.03963855832123587,
          0.040460629091265174
        ],
        "upper": 0.2753
      },
      "abs_tail": 0.5451,
      "maternal_switches": 5,
      "paternal_switches": 91,
      "switched_both": 5,
      "maternal_part": 0.000038885139144382226,
      "paternal_part": 0.011939223596616763,
      "equal_breeder": {
        "observed": 0.01594450228409386,
        "mean": -0.000057868301408114615,
        "interval": [
          -0.08170071836797432,
          0.07617457371350764
        ],
        "upper": 0.351
      },
      "farms": 11,
      "largest": 59
    },
    "common_different_same": {
      "n": 0
    }
  }
}
```
</details>
