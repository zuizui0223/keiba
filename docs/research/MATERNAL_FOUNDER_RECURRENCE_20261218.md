# Maternal founder concentration with constant immediate family sizes

18 December 2026. Theory extension of [the sensitivity analysis](FAMILY_SIGNAL_CALIBRATION_RESULTS_20261213.md). No horse or bird records were used. This is a closed female-line model. Its weights are hypothetical and have no fitted mapping to sigma, K or T/V.

## What changes across generations?

Each of M mothers has exactly b candidate daughters (M,b >= 2). Select M distinct daughters to be the next mothers. Each inherits her mother's founder label. The rule treats mothers exchangeably, independently of founder labels and earlier history given the current sibling partition. A pair always means two distinct individuals drawn uniformly without replacement.

The chance h of sharing an immediate mother among candidates stays at (b-1)/(Mb-1). Let C be the founder match probability among candidates in a given state, and B the match probability across different immediate mothers. Then C = h + (1-h)B. Let p be the chance that a random pair among selected daughters are maternal sisters. Conditional on different mothers, exchangeability gives a uniform pair of distinct mothers. Therefore

    E[B_next | state] = p + (1-p)B
    E[C_next | state] = C + p(1-C)
    E[C_t] = 1 - (1-C_0) product_{j=0}^{t-1}(1-p_j)

The last line assumes a predetermined schedule. Under uniform sampling p=h, so finite population drift alone increases founder matching. A one-round excess shrinks by a factor 1-h per subsequent uniform round. Sustained excess accelerates the loss of diversity. Both schedules with repeated uniform or stronger sampling ultimately reach founder matching of one in expectation. Founder concentration does not feed back into immediate sibling opportunity here. A test of such feedback would need a mechanism changing family sizes or selection as ancestry changes.

## Exact check

Start with four distinct maternal lines and two daughters per mother. Weight each four-daughter subset by w^k where k is its number of complete sister pairs. The 70 subsets split into 16, 48 and 6 with zero, one and two pairs. Thus p = (48w + 12w²) / [6(16 + 48w + 6w²)]. At w=0 keep only subsets with k=0. At w=1 sampling is uniform. At w=4 each extra complete pair multiplies subset weight by four. Pulse uses 4 once and then 1.

| Schedule | Round 10 founder match | Mean surviving lines | Probability one line remains |
|---|---:|---:|---:|
| One per mother | 0.1429 | 4.000 | 0 |
| Uniform | 0.8165 | 1.383 | 0.6242 |
| Pulse | 0.8310 | 1.352 | 0.6529 |
| Repeated 4 | 0.9194 | 1.161 | 0.8388 |

Run `python scripts/maternal_founder_recurrence.py` from the repository root. The enumeration keeps immediate mothers distinct even when they share an ancestral label. Exact rational checks cover probability mass and expected founder match at rounds 0 through 10. The probability of one surviving line comes from the full state distribution.

```csv
schedule,round,founder_match,mean_founders,fixation
0,0,0.14285714,4.00000000,0.00000000
0,1,0.14285714,4.00000000,0.00000000
0,2,0.14285714,4.00000000,0.00000000
0,5,0.14285714,4.00000000,0.00000000
0,10,0.14285714,4.00000000,0.00000000
1,0,0.14285714,4.00000000,0.00000000
1,1,0.26530612,3.14285714,0.00000000
1,2,0.37026239,2.64081633,0.01224490
1,5,0.60343054,1.88124653,0.24060746
1,10,0.81652144,1.38317920,0.62424500
4,0,0.14285714,4.00000000,0.00000000
4,1,0.32330827,2.73684211,0.00000000
4,2,0.46576969,2.20498615,0.06648199
4,5,0.73712971,1.53252838,0.48104700
4,10,0.91938241,1.16128125,0.83881090
pulse,0,0.14285714,4.00000000,0.00000000
pulse,1,0.32330827,2.73684211,0.00000000
pulse,2,0.41997852,2.40300752,0.01804511
pulse,5,0.63473866,1.79462385,0.28393990
pulse,10,0.83100659,1.35190237,0.65288429
```

## Empirical boundary

A discriminating follow-up would compare excess maternal sister co-entry across successive cohorts against margin-preserving allocations and trace line retention in a linked registry. It requires eligible denominators, observed mothers and daughters across rounds, censoring controls and separation of entry from actual reproduction. The model assumes non-overlapping generations and no immigration. It does not identify genetic selection, change in genome-wide diversity, or empirical reproductive success. Existing registry and rights holds remain.
