# Relative performance continuity between recorded parents and racing offspring

2026-12-01 JST. [Frozen protocol](SELECTION_TRANSMISSION_BRIDGE_PROTOCOL_20261201.md), [successful run](https://github.com/zuizui0223/keiba/actions/runs/46636256052), [aggregate receipt](../evidence/selection-transmission-bridge-20261201.json). PR143 namespace, candidate, count and selection-null parity passed; all synthetic QA passed. Original candidate parents born 2008–10, offspring born 2014–18, eligible JRA outcomes ages 2–3. No birth disagreement among matched offspring outcomes.

| Minimum child starts | Parent sex | Supported parents | Child links | Equal-parent within-cell correlation | Conditional null central95 | Two-sided p | Positive-tail p |
|---|---|---:|---:|---:|---|---:|---:|
| 1 | male | 35 | 2237 | 0.342247 | [-0.378382, 0.391939] | 0.080 | 0.042 |
| 1 | female | 1604 | 2636 | 0.216017 | [-0.046666, 0.044831] | 0.001 | 0.001 |
| 3 | male | 33 | 1894 | 0.343847 | [-0.403580, 0.387097] | 0.104 | 0.046 |
| 3 | female | 1443 | 2201 | 0.195172 | [-0.049367, 0.051684] | 0.001 | 0.001 |

Primary female 1,443 parents/2,201 child links; correlation .195172, positive in all three parental birth cohorts (.193884/.137715/.257203). One-start sensitivity .216017 (1,604 parents/2,636 links), p=.001. Primary female fixed-standardization leave-one-parent range [.191896,.198722]. Male primary .343847 (33 parents/1,894 links), two-sided p=.104, positive-tail p=.046; sensitivity .342247 (35 parents/2,237 links), two-sided p=.080. Male conditional two-sided evidence unresolved, no sex difference inferred. Child-weighted products (.845223 male/.216832 female) are weighted products of cell-standardized values, not correlations or independent-child inference.

The parent phenotype-label null preserves actual offspring family membership/counts and permutes only within eligible parent birth × effort cells. It tests conditional association, not genetic drift. Conditioning on represented parents and eligible JRA offspring, small cells (minimum two), shared management, assortative mating, and race context/quality are limitations. These results do not estimate additive genetic variance, genetic response or true fitness. Relative rank standardized within cohorts does not identify secular speed change.

## Decision
Next cross-source parent/offspring contextual speed continuity: use identical linked individuals and age windows, complete historical windows ending in 2020 (offspring cohorts 2014–17), explicit date/venue/race/runner/name/age/context identity checks, pooled out-of-date speed reference with and without class, and identical matched parent/offspring support. Test rank and speed continuity including rank-conditioned speed; maintain original full-cohort rank result as a separate estimand. No inference that speed heritability or evolution is established. No main merge or raw export.
