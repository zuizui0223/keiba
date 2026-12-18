# Maternal sisters and observed racing-offspring entry

Exploratory extension of [the closed-line model](MATERNAL_FOUNDER_RECURRENCE_20261218.md), 18 December 2026 JST. This measurement uses one observed candidate generation. It does not estimate the model weight or project founder survival.

## Design

Replay the PR180 Japanese horse panel and retain all 4,981 eligible female candidates born 2008–2010 with at least three qualifying JRA starts at ages 2–4. A positive candidate has a linked offspring in the racing records at age 2 or 3, born when she was aged 6–8. There are 1,863 positives. Zero can include unsuccessful linkage, offspring outside the window or no recorded start.

The PR151 rank20 reference fixes the positive count within each birth year × start bin (3–5, 6–10, 11+) × approximate performance block of 20, preserving ties. For each pair the joint inclusion probability is m(m−1)/[n(n−1)] in one block or the product of marginal probabilities across blocks. For each dam subtract from one the product over blocks of choose(n−m,r)/choose(n,r), where r counts her candidate daughters in that block. Sum these probabilities for the exact expectations.

The primary count is both-positive same-dam pairs. The different-sire subset and number of distinct dams represented by positives are secondary. One dam with three positive daughters contributes three pairs but only one represented dam. Changes in these summaries therefore overlap. Reference intervals are central 95% of 9,999 whole-block allocation draws, with one-sided plus-one tails (upper for pairs, lower for coverage). These are exploratory unadjusted comparisons on previously studied records.

## Observed concentrations

| Endpoint | Observed | Exact reference mean | Reference 95% | One-sided Monte Carlo p |
|---|---:|---:|---:|---:|
| Both positive, 973 maternal pairs | 246 | 156.04 | 136–177 | 0.0001 |
| Both positive, 888 maternal pairs with different sires | 215 | 140.07 | 121–160 | 0.0001 |
| Dams with any positive daughter among 4,089 dams | 1,639 | 1,713.57 | 1,695–1,732 | 0.0001 |

Pairs with two recorded entries are 57.7% above the reference, or 53.5% above it when sires differ. These counts concern the sires of the focal sisters. The 1,863 positives cover 4.35% fewer dams than expected. No permutation reached the specified tail for any endpoint. The reported p is the Monte Carlo floor.

The [PR180 size audit](FAMILY_OPPORTUNITY_COMPARISON_RESULTS_20261213.md) caps candidate daughters at three per dam. Thus the number of dams with three positive daughters equals pairs + represented dams − positives, giving 22 versus an expected 6.61. Exactly two positives occur for 246 − 3×22 = 180 dams. This is derived accounting with no additional significance test.

Different sires alone do not remove the excess. Shared ownership, breeder decisions, early environment, relatedness, and correlated linkage or recording can contribute. Conditioning on start counts and approximate performance does not eliminate them. Existing registry, source-rights and causal inference limits remain. The 4.35% coverage gap is a within-sample contrast, not a rate of lineage extinction. To measure persistence, link each generation of eligible daughters to registered breeding and offspring histories with comparable follow-up.

## Reproduction

[Initial run](https://github.com/zuizui0223/keiba/actions/runs/50254065981) at 3149faa63278a77f0db76b8e7627266b09e163dc and [replay](https://github.com/zuizui0223/keiba/actions/runs/50254200464) at f02c48368596f85bfdf41f9f09ee80b5410ab846 returned identical aggregate JSON. The replay adds 30 exhaustive small checks. Same data and seed, no independent replication. Run `python scripts/ecology_maternal_coentry.py` for the synthetic checks or supply the verified original archive path as the first argument for aggregate replay.

```json
{
  "candidates": 4981,
  "positives": 1863,
  "dams": 4089,
  "pairs": 973,
  "different_sire_pairs": 888,
  "draws": 9999,
  "both": {
    "observed": 246,
    "expected": 156.03761615818996,
    "central95": [
      136,
      177
    ],
    "tail": 0.0001
  },
  "different_sire_both": {
    "observed": 215,
    "expected": 140.0713839109051,
    "central95": [
      121,
      160
    ],
    "tail": 0.0001
  },
  "represented_dams": {
    "observed": 1639,
    "expected": 1713.5695666820477,
    "central95": [
      1695,
      1732
    ],
    "tail": 0.0001
  }
}
```
