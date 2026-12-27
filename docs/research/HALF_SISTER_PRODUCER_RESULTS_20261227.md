# Completed producer-matched comparison and agreement decomposition

27 December 2026 JST. [Successful alternate-source analysis](https://github.com/zuizui0223/keiba/actions/runs/50480415065) at 8517c53bb51a5ddb4aaf03a61385af5799c15a0e. This updates the pending status in [the original analysis](HALF_SISTER_CONTRAST_20261219.md). The result uses Yuma Japan public profiles (keiba.jp) after the original profile host timed out. The original race archives and registration bridge, matching rule, owner-conditional model and outcome window are unchanged. No individual links are exported. Public breeder labels do not establish a physical farm or breeding location.

## Linkage and principal result

All 648 requested profiles passed the focal identity and breeder-field checks. 413 maternal labels passed the strict rule, and 235 required a paired maternal-name comparison, of which 184 had a matching sire name. The paired identity rule retained 561 eligible mares. The 160 matched focal comparisons within a recorded producer reuse 215 mares across 12 producers. Of these, 69 focal comparisons are from one producer. This is conditional on the original maternal panel and on matching eligibility. The different-producer sample requires both partners to differ from the focal breeder and does not require those partners to differ from each other.

| Owner and knots | Subset | Focal comparisons | Maternal agreement | Paternal agreement | Residual product difference | Directional tail | Absolute tail |
|---|---|---:|---:|---:|---:|---:|---:|
| lastmain | same | 160 | 100 | 85 | 0.00707 | 0.3912 | 0.7807 |
| lastmain | nonoverlap | 45 | 30 | 24 | 0.00641 | 0.4366 | 0.8644 |
| lastmain | close | 82 | 54 | 51 | 0.00533 | 0.4446 | 0.8794 |
| lastmain | three_owners | 138 | 87 | 76 | -0.00050 | 0.5052 | 0.9842 |
| lastmain | different | 25 | 19 | 14 | 0.04667 | 0.2117 | 0.4329 |
| lastmain | unrestricted | 495 | 317 | 269 | 0.02874 | 0.0202 | 0.0433 |
| lastmain | same_town | 144 | 90 | 79 | 0.00123 | 0.4835 | 0.9648 |
| lastfine | same | 160 | 100 | 85 | 0.00802 | 0.3812 | 0.7552 |
| lastfine | nonoverlap | 45 | 30 | 24 | 0.00804 | 0.417 | 0.8331 |
| lastfine | close | 82 | 54 | 51 | 0.00228 | 0.4799 | 0.9502 |
| lastfine | three_owners | 138 | 87 | 76 | 0.00040 | 0.4992 | 0.9883 |
| lastfine | different | 25 | 19 | 14 | 0.04493 | 0.2146 | 0.4415 |
| lastfine | unrestricted | 495 | 317 | 269 | 0.02813 | 0.0254 | 0.0495 |
| lastfine | same_town | 144 | 90 | 79 | 0.00231 | 0.4701 | 0.9318 |
| stablemain | same | 147 | 91 | 77 | 0.00083 | 0.4871 | 0.9743 |
| stablemain | nonoverlap | 41 | 26 | 21 | -0.00981 | 0.5947 | 0.8136 |
| stablemain | close | 73 | 45 | 45 | -0.00594 | 0.5657 | 0.8763 |
| stablemain | three_owners | 126 | 79 | 68 | -0.00536 | 0.5727 | 0.8528 |
| stablemain | different | 20 | 14 | 10 | 0.06590 | 0.158 | 0.3137 |
| stablemain | unrestricted | 442 | 282 | 238 | 0.02930 | 0.0222 | 0.0476 |
| stablemain | same_town | 131 | 81 | 71 | -0.00614 | 0.5859 | 0.8265 |
| stablefine | same | 147 | 91 | 77 | 0.00215 | 0.4765 | 0.939 |
| stablefine | nonoverlap | 41 | 26 | 21 | -0.00827 | 0.5871 | 0.8441 |
| stablefine | close | 73 | 45 | 45 | -0.00790 | 0.5886 | 0.8373 |
| stablefine | three_owners | 126 | 79 | 68 | -0.00409 | 0.5579 | 0.8929 |
| stablefine | different | 20 | 14 | 10 | 0.06726 | 0.1501 | 0.2992 |
| stablefine | unrestricted | 442 | 282 | 238 | 0.02913 | 0.0264 | 0.0504 |
| stablefine | same_town | 131 | 81 | 71 | -0.00451 | 0.5612 | 0.8796 |

The main unrestricted linked comparison shows a positive residual difference of 0.02874. The same-producer comparison yields 0.00707 (central fitted reference −0.05006 to 0.05223), and restricting to the same recorded locality yields 0.00123. Stable owner labels give 0.00083 within the same producer. Equal producer weighting yields −0.00168 (directional tail 0.5235) under last owner and +0.01749 (0.3406) under stable owners. Leaving out each producer in turn gives a range of −0.00114 to 0.01437 in the last-owner same-producer sample. The matched non-overlap subset is small (45 focal comparisons). Partner performance distance is greater within producers (mean absolute 0.147) than without that restriction (0.079). The raw comparison and the adjusted diagnostic answer different questions.

These are fitted joint-null reference checks, using the same 9,999 allocations for the two partner roles and holding owner totals fixed. The central reference is not a confidence interval for the biological contrast. Differences across subsets also reflect selection and rematching. They cannot estimate the fraction mediated by producer or test equality of arbitrary nonzero family effects.

## New post-result deterministic audit of agreement

The agreement difference for a focal mare a and maternal and paternal partners b and c, respectively, equals

    A(y) = (2 y_a − 1)(y_b − y_c)

Substitute y = q + r into this identity. Then

    A(y) = (2 q_a − 1)(q_b − q_c)
           + 2 r_a(q_b − q_c) + (2 q_a − 1)(r_b − r_c)
           + 2 r_a(r_b − r_c).

For the averaged statistic, subtract its simulated reference mean. The first term cancels exactly since q and the triplets are fixed. The last term contributes twice the centered product contrast after subtraction of its simulated mean. The remaining difference is the first-order marginal part, including Monte Carlo deviations. All quantities below are derived from aggregate output alone, with no new fit or significance test.

| Main last-owner subset | Observed agreement gap (pp) | Fitted reference mean (pp) | Excess (pp) | First-order marginal part (pp) | Centered product part (pp) |
|---|---:|---:|---:|---:|---:|
| same | 9.38 | -0.73 | 10.11 | 8.74 | 1.37 |
| nonoverlap | 13.33 | 0.06 | 13.27 | 12.09 | 1.18 |
| close | 3.66 | -0.09 | 3.75 | 2.74 | 1.01 |
| three_owners | 7.97 | -1.05 | 9.02 | 9.17 | -0.15 |
| different | 20.00 | 2.81 | 17.19 | 7.69 | 9.50 |
| unrestricted | 9.70 | 0.28 | 9.42 | 3.68 | 5.74 |
| same_town | 7.64 | -0.41 | 8.05 | 7.84 | 0.21 |

Within the same producer, excess agreement is 10.11 percentage points, of which 8.74 points are first-order marginal departures and 1.37 points are centered pair concordance. Within the same recorded locality the centered contribution is 0.21 points. The decomposition is descriptive accounting and is sensitive to the reference model. It helps distinguish a shared tendency toward positive or negative offspring records from greater residual pair similarity. It is not mediation, causal attribution or an estimate of genetic transmission.

For the two biological questions, the data support a higher observed maternal agreement in the linked unrestricted panel. Independent maternal residual excess conditional on a shared producer is unestablished. Actual breeding ownership, farm identity, pedigree-based relatedness beyond the two named parents, and full reproductive histories are unavailable. A registered racing offspring link is not actual lifetime reproduction.

All 28 subset count, agreement and residual-gap identities were recomputed from the successful run. Synthetic role and profile tests are in scripts/check_half_sister_yuma.py. The source is live, so a future replay may differ. Preserve the prior unrestricted result and the registry and rights holds.

<details><summary>Complete alternate-source aggregate</summary>

```json
{
  "lastmain": {
    "pool": 648,
    "eligible": 561,
    "same": {
      "n": 160,
      "mares": 215,
      "farms": 12,
      "dams": 102,
      "sires": 23,
      "maternal": 100,
      "paternal": 85,
      "m_only": 43,
      "p_only": 28,
      "m_product": 0.016092404773563745,
      "p_product": 0.00901911724530723,
      "gap": {
        "observed": 0.007073287528256521,
        "mean": 0.00024499734693679944,
        "interval": [
          -0.050063954322429424,
          0.05223168043269669
        ],
        "upper": 0.3912
      },
      "agreement_gap": {
        "observed": 0.09375,
        "mean": -0.0073382338233823384,
        "interval": [
          -0.13124999999999998,
          0.11875000000000002
        ],
        "upper": 0.068
      },
      "abs_tail": 0.7807,
      "farm_loo": [
        -0.0011436023071730778,
        0.014365175240878164
      ],
      "sire_loo": [
        -0.0011692881554466017,
        0.020695051469930767
      ],
      "largest_farm": 69,
      "mean_perf_distance": 0.14672551871991893
    },
    "nonoverlap": {
      "n": 45,
      "mares": 135,
      "farms": 12,
      "dams": 45,
      "sires": 21,
      "maternal": 30,
      "paternal": 24,
      "m_only": 13,
      "p_only": 7,
      "m_product": 0.019090806680066245,
      "p_product": 0.01268438769808168,
      "gap": {
        "observed": 0.006406418981984562,
        "mean": 0.0004903198538294582,
        "interval": [
          -0.07693161859061072,
          0.07910330191585013
        ],
        "upper": 0.4366
      },
      "agreement_gap": {
        "observed": 0.1333333333333333,
        "mean": 0.000633396673000634,
        "interval": [
          -0.1777777777777778,
          0.19999999999999996
        ],
        "upper": 0.1015
      },
      "abs_tail": 0.8644,
      "farm_loo": [
        -0.009480216572032477,
        0.028395813330971978
      ],
      "sire_loo": [
        -0.01947649669770925,
        0.027688903353847032
      ],
      "largest_farm": 19,
      "mean_perf_distance": 0.10413225297554987
    },
    "close": {
      "n": 82,
      "mares": 141,
      "farms": 10,
      "dams": 59,
      "sires": 21,
      "maternal": 54,
      "paternal": 51,
      "m_only": 20,
      "p_only": 17,
      "m_product": 0.0259558470264065,
      "p_product": 0.02062520787788309,
      "gap": {
        "observed": 0.005330639148523406,
        "mean": 0.0002941719630529235,
        "interval": [
          -0.06756689115893431,
          0.06898646682720876
        ],
        "upper": 0.4446
      },
      "agreement_gap": {
        "observed": 0.03658536585365857,
        "mean": -0.0009049685456350515,
        "interval": [
          -0.1585365853658537,
          0.15853658536585363
        ],
        "upper": 0.3493
      },
      "abs_tail": 0.8794,
      "farm_loo": [
        0.00030637000993124217,
        0.010748830903656002
      ],
      "sire_loo": [
        -0.011740138626420198,
        0.02275661367769135
      ],
      "largest_farm": 37,
      "mean_perf_distance": 0.04895578750295161
    },
    "three_owners": {
      "n": 138,
      "mares": 199,
      "farms": 11,
      "dams": 91,
      "sires": 21,
      "maternal": 87,
      "paternal": 76,
      "m_only": 37,
      "p_only": 26,
      "m_product": 0.012484567629571031,
      "p_product": 0.012982587627233125,
      "gap": {
        "observed": -0.0004980199976620963,
        "mean": 0.00024006696366122418,
        "interval": [
          -0.05279586171499851,
          0.05414014851003504
        ],
        "upper": 0.5052
      },
      "agreement_gap": {
        "observed": 0.07971014492753625,
        "mean": -0.010506123076075725,
        "interval": [
          -0.14492753623188404,
          0.1231884057971015
        ],
        "upper": 0.1064
      },
      "abs_tail": 0.9842,
      "farm_loo": [
        -0.009628075238493211,
        0.0062351430546262005
      ],
      "sire_loo": [
        -0.010171202873306483,
        0.01500679473817553
      ],
      "largest_farm": 62,
      "mean_perf_distance": 0.1431462823527247
    },
    "different": {
      "n": 25,
      "mares": 54,
      "farms": 18,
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
        0.032908701887205266,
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
      "farms": 121,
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
        0.03413228745899608
      ],
      "sire_loo": [
        0.024764354722622676,
        0.034920384410940884
      ],
      "largest_farm": 90,
      "mean_perf_distance": 0.07941388136479557
    },
    "same_town": {
      "n": 144,
      "mares": 201,
      "farms": 12,
      "dams": 95,
      "sires": 23,
      "maternal": 90,
      "paternal": 79,
      "m_only": 35,
      "p_only": 24,
      "m_product": 0.019510974758121323,
      "p_product": 0.018276594473210128,
      "gap": {
        "observed": 0.001234380284911196,
        "mean": 0.00016022832279106994,
        "interval": [
          -0.053001300426868174,
          0.05318222471078899
        ],
        "upper": 0.4835
      },
      "agreement_gap": {
        "observed": 0.07638888888888884,
        "mean": -0.0041191619161916205,
        "interval": [
          -0.13888888888888884,
          0.13194444444444442
        ],
        "upper": 0.1318
      },
      "abs_tail": 0.9648,
      "farm_loo": [
        -0.008240484645921984,
        0.009079536995332323
      ],
      "sire_loo": [
        -0.007730689080096804,
        0.01614866884237646
      ],
      "largest_farm": 65,
      "mean_perf_distance": 0.14906317097186164
    },
    "equal_breeder_weight": {
      "observed": -0.0016773325144035633,
      "mean": 0.0005048197436907473,
      "interval": [
        -0.08817382471266905,
        0.08862781521404944
      ],
      "upper": 0.5235
    }
  },
  "lastfine": {
    "pool": 648,
    "eligible": 561,
    "same": {
      "n": 160,
      "mares": 215,
      "farms": 12,
      "dams": 102,
      "sires": 23,
      "maternal": 100,
      "paternal": 85,
      "m_only": 43,
      "p_only": 28,
      "m_product": 0.017570426809106636,
      "p_product": 0.009551482520706044,
      "gap": {
        "observed": 0.008018944288400588,
        "mean": 0.0001603611969528821,
        "interval": [
          -0.05187635244873275,
          0.050892754798886324
        ],
        "upper": 0.3812
      },
      "agreement_gap": {
        "observed": 0.09375,
        "mean": -0.001860811081108111,
        "interval": [
          -0.13124999999999998,
          0.125
        ],
        "upper": 0.0795
      },
      "abs_tail": 0.7552,
      "farm_loo": [
        0.00024093129688405816,
        0.013580113359494697
      ],
      "sire_loo": [
        0.0008524734433246697,
        0.02138825494701391
      ],
      "largest_farm": 69,
      "mean_perf_distance": 0.14672551871991893
    },
    "nonoverlap": {
      "n": 45,
      "mares": 135,
      "farms": 12,
      "dams": 45,
      "sires": 21,
      "maternal": 30,
      "paternal": 24,
      "m_only": 13,
      "p_only": 7,
      "m_product": 0.021867873927730912,
      "p_product": 0.013832316542968128,
      "gap": {
        "observed": 0.00803555738476278,
        "mean": 0.00029567027491905133,
        "interval": [
          -0.07667956451163811,
          0.07745415055352516
        ],
        "upper": 0.417
      },
      "agreement_gap": {
        "observed": 0.1333333333333333,
        "mean": 0.009989887877676656,
        "interval": [
          -0.1777777777777778,
          0.2
        ],
        "upper": 0.1199
      },
      "abs_tail": 0.8331,
      "farm_loo": [
        -0.006489917959186328,
        0.02629346888020504
      ],
      "sire_loo": [
        -0.01839204024224152,
        0.029302240519000926
      ],
      "largest_farm": 19,
      "mean_perf_distance": 0.10413225297554987
    },
    "close": {
      "n": 82,
      "mares": 141,
      "farms": 10,
      "dams": 59,
      "sires": 21,
      "maternal": 54,
      "paternal": 51,
      "m_only": 20,
      "p_only": 17,
      "m_product": 0.024521506815315043,
      "p_product": 0.022240691582866,
      "gap": {
        "observed": 0.002280815232449043,
        "mean": 0.00034748670805599143,
        "interval": [
          -0.0680155760623156,
          0.07059232215575073
        ],
        "upper": 0.4799
      },
      "agreement_gap": {
        "observed": 0.03658536585365857,
        "mean": 0.005723743106017918,
        "interval": [
          -0.15853658536585363,
          0.17073170731707316
        ],
        "upper": 0.3829
      },
      "abs_tail": 0.9502,
      "farm_loo": [
        -0.00273745114904142,
        0.0072579460044053246
      ],
      "sire_loo": [
        -0.013659903543585403,
        0.020086379642077608
      ],
      "largest_farm": 37,
      "mean_perf_distance": 0.04895578750295161
    },
    "three_owners": {
      "n": 138,
      "mares": 199,
      "farms": 11,
      "dams": 91,
      "sires": 21,
      "maternal": 87,
      "paternal": 76,
      "m_only": 37,
      "p_only": 26,
      "m_product": 0.014074054165906602,
      "p_product": 0.013677667000814898,
      "gap": {
        "observed": 0.00039638716509170484,
        "mean": 0.00021906195942743306,
        "interval": [
          -0.05322744471663607,
          0.0538203846948614
        ],
        "upper": 0.4992
      },
      "agreement_gap": {
        "observed": 0.07971014492753625,
        "mean": -0.0046678580901568425,
        "interval": [
          -0.1376811594202899,
          0.13043478260869568
        ],
        "upper": 0.1256
      },
      "abs_tail": 0.9883,
      "farm_loo": [
        -0.00948431497654355,
        0.005850460708350179
      ],
      "sire_loo": [
        -0.008056110678317439,
        0.015603613355203735
      ],
      "largest_farm": 62,
      "mean_perf_distance": 0.1431462823527247
    },
    "different": {
      "n": 25,
      "mares": 54,
      "farms": 18,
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
        0.032100389466428014,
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
      "farms": 121,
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
      "largest_farm": 90,
      "mean_perf_distance": 0.07941388136479557
    },
    "same_town": {
      "n": 144,
      "mares": 201,
      "farms": 12,
      "dams": 95,
      "sires": 23,
      "maternal": 90,
      "paternal": 79,
      "m_only": 35,
      "p_only": 24,
      "m_product": 0.02069165473846135,
      "p_product": 0.018382204415768003,
      "gap": {
        "observed": 0.002309450322693358,
        "mean": 0.0000922657036545925,
        "interval": [
          -0.05356591541222848,
          0.05327160811356594
        ],
        "upper": 0.4701
      },
      "agreement_gap": {
        "observed": 0.07638888888888884,
        "mean": 0.001391111333355558,
        "interval": [
          -0.13194444444444448,
          0.13194444444444448
        ],
        "upper": 0.1489
      },
      "abs_tail": 0.9318,
      "farm_loo": [
        -0.006668669717175113,
        0.008228373024280557
      ],
      "sire_loo": [
        -0.005108856111243179,
        0.016948414359247273
      ],
      "largest_farm": 65,
      "mean_perf_distance": 0.14906317097186164
    },
    "equal_breeder_weight": {
      "observed": -0.005917533468812981,
      "mean": 0.000013828007696563627,
      "interval": [
        -0.08968012220801673,
        0.08831439638511163
      ],
      "upper": 0.5521
    }
  },
  "stablemain": {
    "pool": 584,
    "eligible": 506,
    "same": {
      "n": 147,
      "mares": 201,
      "farms": 11,
      "dams": 96,
      "sires": 22,
      "maternal": 91,
      "paternal": 77,
      "m_only": 39,
      "p_only": 25,
      "m_product": 0.009742635551348458,
      "p_product": 0.00891555332426899,
      "gap": {
        "observed": 0.0008270822270794706,
        "mean": 0.00004200981518589118,
        "interval": [
          -0.05397474223473669,
          0.05431853638850682
        ],
        "upper": 0.4871
      },
      "agreement_gap": {
        "observed": 0.09523809523809523,
        "mean": -0.008158638993151017,
        "interval": [
          -0.14285714285714285,
          0.12244897959183676
        ],
        "upper": 0.0706
      },
      "abs_tail": 0.9743,
      "farm_loo": [
        -0.004089807483555597,
        0.007731723446499369
      ],
      "sire_loo": [
        -0.00910856833919204,
        0.015514248253038916
      ],
      "largest_farm": 63,
      "mean_perf_distance": 0.15368338324447903
    },
    "nonoverlap": {
      "n": 41,
      "mares": 123,
      "farms": 11,
      "dams": 41,
      "sires": 20,
      "maternal": 26,
      "paternal": 21,
      "m_only": 12,
      "p_only": 7,
      "m_product": 0.0018941121899063351,
      "p_product": 0.011707029186518707,
      "gap": {
        "observed": -0.009812916996612353,
        "mean": 0.0005668638745291848,
        "interval": [
          -0.08205796745265519,
          0.08232369867601329
        ],
        "upper": 0.5947
      },
      "agreement_gap": {
        "observed": 0.12195121951219512,
        "mean": 0.011386504504108948,
        "interval": [
          -0.1951219512195122,
          0.2195121951219512
        ],
        "upper": 0.1688
      },
      "abs_tail": 0.8136,
      "farm_loo": [
        -0.03177709828902257,
        0.01157559723022689
      ],
      "sire_loo": [
        -0.02478479939583961,
        0.015001635711953313
      ],
      "largest_farm": 16,
      "mean_perf_distance": 0.11770478054307794
    },
    "close": {
      "n": 73,
      "mares": 124,
      "farms": 7,
      "dams": 52,
      "sires": 20,
      "maternal": 45,
      "paternal": 45,
      "m_only": 17,
      "p_only": 17,
      "m_product": 0.01500374409439212,
      "p_product": 0.020944648344979052,
      "gap": {
        "observed": -0.005940904250586925,
        "mean": 0.000498298906407227,
        "interval": [
          -0.0752379723608119,
          0.07782833820185031
        ],
        "upper": 0.5657
      },
      "agreement_gap": {
        "observed": 0,
        "mean": -0.0024605200246052,
        "interval": [
          -0.17808219178082196,
          0.1780821917808219
        ],
        "upper": 0.5152
      },
      "abs_tail": 0.8763,
      "farm_loo": [
        -0.014925914977852882,
        -0.000951398722896651
      ],
      "sire_loo": [
        -0.023087307636788956,
        0.013109821936108804
      ],
      "largest_farm": 32,
      "mean_perf_distance": 0.04778695581403693
    },
    "three_owners": {
      "n": 126,
      "mares": 186,
      "farms": 10,
      "dams": 86,
      "sires": 20,
      "maternal": 79,
      "paternal": 68,
      "m_only": 34,
      "p_only": 23,
      "m_product": 0.007306955904560594,
      "p_product": 0.012664796955992477,
      "gap": {
        "observed": -0.005357841051431881,
        "mean": 0.0000329978050635242,
        "interval": [
          -0.05737529933767171,
          0.05693784126819396
        ],
        "upper": 0.5727
      },
      "agreement_gap": {
        "observed": 0.08730158730158732,
        "mean": -0.011286842970011287,
        "interval": [
          -0.15079365079365087,
          0.13492063492063489
        ],
        "upper": 0.0968
      },
      "abs_tail": 0.8528,
      "farm_loo": [
        -0.011323865000078275,
        0.0010615410725228907
      ],
      "sire_loo": [
        -0.016705827567980343,
        0.011557358786255035
      ],
      "largest_farm": 56,
      "mean_perf_distance": 0.1501732851180673
    },
    "different": {
      "n": 20,
      "mares": 45,
      "farms": 16,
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
        0.04245453812462709,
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
      "farms": 111,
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
        0.02486812268871624,
        0.038473827652128895
      ],
      "sire_loo": [
        0.024712849689441353,
        0.039753130898109786
      ],
      "largest_farm": 85,
      "mean_perf_distance": 0.08385545332666838
    },
    "same_town": {
      "n": 131,
      "mares": 187,
      "farms": 11,
      "dams": 89,
      "sires": 22,
      "maternal": 81,
      "paternal": 71,
      "m_only": 31,
      "p_only": 21,
      "m_product": 0.01272331168373303,
      "p_product": 0.01886826317307763,
      "gap": {
        "observed": -0.006144951489344603,
        "mean": -0.00007113929855333448,
        "interval": [
          -0.056488695015534586,
          0.056453120728470675
        ],
        "upper": 0.5859
      },
      "agreement_gap": {
        "observed": 0.07633587786259544,
        "mean": -0.0059212028073036315,
        "interval": [
          -0.14503816793893132,
          0.13740458015267176
        ],
        "upper": 0.1373
      },
      "abs_tail": 0.8265,
      "farm_loo": [
        -0.011179212045001127,
        0.0012570286292345712
      ],
      "sire_loo": [
        -0.017109058305230993,
        0.010043750185005031
      ],
      "largest_farm": 59,
      "mean_perf_distance": 0.15588787464429416
    },
    "equal_breeder_weight": {
      "observed": 0.017485133769867406,
      "mean": 0.0005943947765917702,
      "interval": [
        -0.08867963883012053,
        0.08762552169127377
      ],
      "upper": 0.3406
    }
  },
  "stablefine": {
    "pool": 584,
    "eligible": 506,
    "same": {
      "n": 147,
      "mares": 201,
      "farms": 11,
      "dams": 96,
      "sires": 22,
      "maternal": 91,
      "paternal": 77,
      "m_only": 39,
      "p_only": 25,
      "m_product": 0.010815276291125964,
      "p_product": 0.008662615243670874,
      "gap": {
        "observed": 0.002152661047455092,
        "mean": 0.0002993375808162009,
        "interval": [
          -0.054486191411583604,
          0.054552341361997776
        ],
        "upper": 0.4765
      },
      "agreement_gap": {
        "observed": 0.09523809523809523,
        "mean": -0.000704832388000705,
        "interval": [
          -0.13605442176870752,
          0.13605442176870747
        ],
        "upper": 0.091
      },
      "abs_tail": 0.939,
      "farm_loo": [
        -0.0023331478905875306,
        0.007070952841577892
      ],
      "sire_loo": [
        -0.006129468347975198,
        0.01674917635652511
      ],
      "largest_farm": 63,
      "mean_perf_distance": 0.15368338324447903
    },
    "nonoverlap": {
      "n": 41,
      "mares": 123,
      "farms": 11,
      "dams": 41,
      "sires": 20,
      "maternal": 26,
      "paternal": 21,
      "m_only": 12,
      "p_only": 7,
      "m_product": 0.0032089782106077217,
      "p_product": 0.011474146204251006,
      "gap": {
        "observed": -0.008265167993643288,
        "mean": 0.0008582082855994232,
        "interval": [
          -0.08192224602436969,
          0.08303971059883507
        ],
        "upper": 0.5871
      },
      "agreement_gap": {
        "observed": 0.12195121951219512,
        "mean": 0.021585085337802075,
        "interval": [
          -0.19512195121951215,
          0.21951219512195125
        ],
        "upper": 0.1998
      },
      "abs_tail": 0.8441,
      "farm_loo": [
        -0.02818468594184192,
        0.008944373330977057
      ],
      "sire_loo": [
        -0.022914613220317792,
        0.016435163366427672
      ],
      "largest_farm": 16,
      "mean_perf_distance": 0.11770478054307794
    },
    "close": {
      "n": 73,
      "mares": 124,
      "farms": 7,
      "dams": 52,
      "sires": 20,
      "maternal": 45,
      "paternal": 45,
      "m_only": 17,
      "p_only": 17,
      "m_product": 0.013353538756446133,
      "p_product": 0.02125686345914943,
      "gap": {
        "observed": -0.007903324702703307,
        "mean": 0.0008464594723827339,
        "interval": [
          -0.0750714359547581,
          0.07652207787827212
        ],
        "upper": 0.5886
      },
      "agreement_gap": {
        "observed": 0,
        "mean": 0.005623850056238501,
        "interval": [
          -0.1780821917808219,
          0.17808219178082196
        ],
        "upper": 0.5569
      },
      "abs_tail": 0.8373,
      "farm_loo": [
        -0.014899677096100418,
        -0.003301552503596927
      ],
      "sire_loo": [
        -0.02385679574014985,
        0.011615423984500254
      ],
      "largest_farm": 32,
      "mean_perf_distance": 0.04778695581403693
    },
    "three_owners": {
      "n": 126,
      "mares": 186,
      "farms": 10,
      "dams": 86,
      "sires": 20,
      "maternal": 79,
      "paternal": 68,
      "m_only": 34,
      "p_only": 23,
      "m_product": 0.008546979943629882,
      "p_product": 0.012636238036681798,
      "gap": {
        "observed": -0.0040892580930519075,
        "mean": 0.00034142591484338753,
        "interval": [
          -0.05666821045177372,
          0.057616654807133724
        ],
        "upper": 0.5579
      },
      "agreement_gap": {
        "observed": 0.08730158730158732,
        "mean": -0.003549561305336883,
        "interval": [
          -0.1507936507936508,
          0.14285714285714285
        ],
        "upper": 0.1178
      },
      "abs_tail": 0.8929,
      "farm_loo": [
        -0.009551867557823416,
        0.0006931112884262605
      ],
      "sire_loo": [
        -0.013665142748934721,
        0.012715941144647695
      ],
      "largest_farm": 56,
      "mean_perf_distance": 0.1501732851180673
    },
    "different": {
      "n": 20,
      "mares": 45,
      "farms": 16,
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
        0.044442543952516476,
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
      "farms": 111,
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
        0.02491932352191996,
        0.037417489232146564
      ],
      "sire_loo": [
        0.024568918916393224,
        0.039227137192978635
      ],
      "largest_farm": 85,
      "mean_perf_distance": 0.08385545332666838
    },
    "same_town": {
      "n": 131,
      "mares": 187,
      "farms": 11,
      "dams": 89,
      "sires": 22,
      "maternal": 81,
      "paternal": 71,
      "m_only": 31,
      "p_only": 21,
      "m_product": 0.013530387016181311,
      "p_product": 0.0180385541740644,
      "gap": {
        "observed": -0.0045081671578830855,
        "mean": 0.00023329464629369417,
        "interval": [
          -0.05674994047345316,
          0.057511961467537384
        ],
        "upper": 0.5612
      },
      "agreement_gap": {
        "observed": 0.07633587786259544,
        "mean": 0.0014955694042686713,
        "interval": [
          -0.14503816793893126,
          0.14503816793893126
        ],
        "upper": 0.1656
      },
      "abs_tail": 0.8796,
      "farm_loo": [
        -0.007732391200739635,
        0.0006687284367929214
      ],
      "sire_loo": [
        -0.013597906743931826,
        0.01159575498592688
      ],
      "largest_farm": 59,
      "mean_perf_distance": 0.15588787464429416
    },
    "equal_breeder_weight": {
      "observed": 0.01876149002274438,
      "mean": 0.0008472469439237343,
      "interval": [
        -0.08941905573242848,
        0.08846794266646499
      ],
      "upper": 0.3331
    }
  }
}
```
</details>

<details><summary>Derived agreement decomposition</summary>

```json
[
  {
    "lane": "lastmain",
    "subset": "same",
    "n": 160,
    "observed_agreement_gap": 0.09375,
    "sim_agreement_mean": -0.0073382338233823384,
    "excess": 0.10108823382338233,
    "centered_contribution": 0.013656580362639444,
    "marginal_contribution": 0.08743165346074289
  },
  {
    "lane": "lastmain",
    "subset": "nonoverlap",
    "n": 45,
    "observed_agreement_gap": 0.1333333333333333,
    "sim_agreement_mean": 0.000633396673000634,
    "excess": 0.13269993666033267,
    "centered_contribution": 0.011832198256310208,
    "marginal_contribution": 0.12086773840402246
  },
  {
    "lane": "lastmain",
    "subset": "close",
    "n": 82,
    "observed_agreement_gap": 0.03658536585365857,
    "sim_agreement_mean": -0.0009049685456350515,
    "excess": 0.03749033439929362,
    "centered_contribution": 0.010072934370940966,
    "marginal_contribution": 0.027417400028352655
  },
  {
    "lane": "lastmain",
    "subset": "three_owners",
    "n": 138,
    "observed_agreement_gap": 0.07971014492753625,
    "sim_agreement_mean": -0.010506123076075725,
    "excess": 0.09021626800361197,
    "centered_contribution": -0.001476173922646641,
    "marginal_contribution": 0.09169244192625861
  },
  {
    "lane": "lastmain",
    "subset": "different",
    "n": 25,
    "observed_agreement_gap": 0.19999999999999996,
    "sim_agreement_mean": 0.028050805080508053,
    "excess": 0.1719491949194919,
    "centered_contribution": 0.0950260571656117,
    "marginal_contribution": 0.0769231377538802
  },
  {
    "lane": "lastmain",
    "subset": "unrestricted",
    "n": 495,
    "observed_agreement_gap": 0.09696969696969704,
    "sim_agreement_mean": 0.0027580535831360905,
    "excess": 0.09421164338656095,
    "centered_contribution": 0.05740638432433675,
    "marginal_contribution": 0.0368052590622242
  },
  {
    "lane": "lastmain",
    "subset": "same_town",
    "n": 144,
    "observed_agreement_gap": 0.07638888888888884,
    "sim_agreement_mean": -0.0041191619161916205,
    "excess": 0.08050805080508046,
    "centered_contribution": 0.002148303924240252,
    "marginal_contribution": 0.0783597468808402
  },
  {
    "lane": "lastfine",
    "subset": "same",
    "n": 160,
    "observed_agreement_gap": 0.09375,
    "sim_agreement_mean": -0.001860811081108111,
    "excess": 0.09561081108110811,
    "centered_contribution": 0.015717166182895412,
    "marginal_contribution": 0.0798936448982127
  },
  {
    "lane": "lastfine",
    "subset": "nonoverlap",
    "n": 45,
    "observed_agreement_gap": 0.1333333333333333,
    "sim_agreement_mean": 0.009989887877676656,
    "excess": 0.12334344545565665,
    "centered_contribution": 0.015479774219687456,
    "marginal_contribution": 0.1078636712359692
  },
  {
    "lane": "lastfine",
    "subset": "close",
    "n": 82,
    "observed_agreement_gap": 0.03658536585365857,
    "sim_agreement_mean": 0.005723743106017918,
    "excess": 0.03086162274764065,
    "centered_contribution": 0.003866657048786103,
    "marginal_contribution": 0.026994965698854546
  },
  {
    "lane": "lastfine",
    "subset": "three_owners",
    "n": 138,
    "observed_agreement_gap": 0.07971014492753625,
    "sim_agreement_mean": -0.0046678580901568425,
    "excess": 0.08437800301769309,
    "centered_contribution": 0.0003546504113285436,
    "marginal_contribution": 0.08402335260636455
  },
  {
    "lane": "lastfine",
    "subset": "different",
    "n": 25,
    "observed_agreement_gap": 0.19999999999999996,
    "sim_agreement_mean": 0.021830183018301832,
    "excess": 0.17816981698169812,
    "centered_contribution": 0.09161107426167132,
    "marginal_contribution": 0.0865587427200268
  },
  {
    "lane": "lastfine",
    "subset": "unrestricted",
    "n": 495,
    "observed_agreement_gap": 0.09696969696969704,
    "sim_agreement_mean": 0.003806239209779564,
    "excess": 0.09316345775991748,
    "centered_contribution": 0.05644007041303716,
    "marginal_contribution": 0.03672338734688032
  },
  {
    "lane": "lastfine",
    "subset": "same_town",
    "n": 144,
    "observed_agreement_gap": 0.07638888888888884,
    "sim_agreement_mean": 0.001391111333355558,
    "excess": 0.07499777755553329,
    "centered_contribution": 0.00443436923807753,
    "marginal_contribution": 0.07056340831745575
  },
  {
    "lane": "stablemain",
    "subset": "same",
    "n": 147,
    "observed_agreement_gap": 0.09523809523809523,
    "sim_agreement_mean": -0.008158638993151017,
    "excess": 0.10339673423124625,
    "centered_contribution": 0.0015701448237871588,
    "marginal_contribution": 0.10182658940745909
  },
  {
    "lane": "stablemain",
    "subset": "nonoverlap",
    "n": 41,
    "observed_agreement_gap": 0.12195121951219512,
    "sim_agreement_mean": 0.011386504504108948,
    "excess": 0.11056471500808618,
    "centered_contribution": -0.020759561742283075,
    "marginal_contribution": 0.13132427675036926
  },
  {
    "lane": "stablemain",
    "subset": "close",
    "n": 73,
    "observed_agreement_gap": 0,
    "sim_agreement_mean": -0.0024605200246052,
    "excess": 0.0024605200246052,
    "centered_contribution": -0.012878406313988304,
    "marginal_contribution": 0.015338926338593505
  },
  {
    "lane": "stablemain",
    "subset": "three_owners",
    "n": 126,
    "observed_agreement_gap": 0.08730158730158732,
    "sim_agreement_mean": -0.011286842970011287,
    "excess": 0.09858843027159861,
    "centered_contribution": -0.01078167771299081,
    "marginal_contribution": 0.10937010798458942
  },
  {
    "lane": "stablemain",
    "subset": "different",
    "n": 20,
    "observed_agreement_gap": 0.19999999999999996,
    "sim_agreement_mean": 0.03733873387338734,
    "excess": 0.1626612661266126,
    "centered_contribution": 0.13001015323512538,
    "marginal_contribution": 0.03265111289148723
  },
  {
    "lane": "stablemain",
    "subset": "unrestricted",
    "n": 442,
    "observed_agreement_gap": 0.09954751131221717,
    "sim_agreement_mean": 0.0007317473828830842,
    "excess": 0.09881576392933408,
    "centered_contribution": 0.058075667510428156,
    "marginal_contribution": 0.04074009641890593
  },
  {
    "lane": "stablemain",
    "subset": "same_town",
    "n": 131,
    "observed_agreement_gap": 0.07633587786259544,
    "sim_agreement_mean": -0.0059212028073036315,
    "excess": 0.08225708066989906,
    "centered_contribution": -0.012147624381582537,
    "marginal_contribution": 0.0944047050514816
  },
  {
    "lane": "stablefine",
    "subset": "same",
    "n": 147,
    "observed_agreement_gap": 0.09523809523809523,
    "sim_agreement_mean": -0.000704832388000705,
    "excess": 0.09594292762609594,
    "centered_contribution": 0.0037066469332777824,
    "marginal_contribution": 0.09223628069281815
  },
  {
    "lane": "stablefine",
    "subset": "nonoverlap",
    "n": 41,
    "observed_agreement_gap": 0.12195121951219512,
    "sim_agreement_mean": 0.021585085337802075,
    "excess": 0.10036613417439305,
    "centered_contribution": -0.018246752558485423,
    "marginal_contribution": 0.11861288673287848
  },
  {
    "lane": "stablefine",
    "subset": "close",
    "n": 73,
    "observed_agreement_gap": 0,
    "sim_agreement_mean": 0.005623850056238501,
    "excess": -0.005623850056238501,
    "centered_contribution": -0.017499568350172082,
    "marginal_contribution": 0.011875718293933581
  },
  {
    "lane": "stablefine",
    "subset": "three_owners",
    "n": 126,
    "observed_agreement_gap": 0.08730158730158732,
    "sim_agreement_mean": -0.003549561305336883,
    "excess": 0.09085114860692421,
    "centered_contribution": -0.00886136801579059,
    "marginal_contribution": 0.0997125166227148
  },
  {
    "lane": "stablefine",
    "subset": "different",
    "n": 20,
    "observed_agreement_gap": 0.19999999999999996,
    "sim_agreement_mean": 0.036978697869786976,
    "excess": 0.16302130213021299,
    "centered_contribution": 0.13284730944469633,
    "marginal_contribution": 0.030173992685516654
  },
  {
    "lane": "stablefine",
    "subset": "unrestricted",
    "n": 442,
    "observed_agreement_gap": 0.09954751131221717,
    "sim_agreement_mean": 0.002706831769149765,
    "excess": 0.09684067954306741,
    "centered_contribution": 0.05753445681172936,
    "marginal_contribution": 0.03930622273133805
  },
  {
    "lane": "stablefine",
    "subset": "same_town",
    "n": 131,
    "observed_agreement_gap": 0.07633587786259544,
    "sim_agreement_mean": 0.0014955694042686713,
    "excess": 0.07484030845832676,
    "centered_contribution": -0.00948292360835356,
    "marginal_contribution": 0.08432323206668033
  }
]
```
</details>
