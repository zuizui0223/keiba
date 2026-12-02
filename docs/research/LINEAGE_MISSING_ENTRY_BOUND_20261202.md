# Missing-entry sensitivity: an aggregate-only sufficient bound
2026-12-02 JST. Post-result mathematical audit; no new raw data, registration records, or racing predictions. Source [PR151 receipt](../evidence/lineage-entry-assessment-20261202.json), output [aggregate bound](../evidence/lineage-missing-entry-bound-20261202.json). This is deliberately conservative, not a fitted missing-data model.

## Estimand
Let b_i be the concatenated sire-group and dam-group one-hot vectors minus their means in the original birth×effort cell (or the vector for a single role). The candidate set and all partition labels are held fixed. Then A(E)=sum_i E_i b_i, G(E)=||A(E)||²/M² for M=sum_i E_i, exactly the PR151 statistic. For each role ||b_i||<=sqrt(2); for both roles ||b_i||<=2. Let C denote this bound.

Suppose H previously unobserved true positives can be added to the observed binary entries E (disjoint from E, inside the existing candidate zeros). E* = E+F, sum F=H. By triangle inequality ||A(E*)|| >= max(0, M sqrt(G(E))-C H). For any within-partition uniform permutation pi of E* use the SAME permutation on E and F. This induces exactly the required marginal permutation for E*, and preserves each old base cell total appropriately. By Minkowski in L2 over permutations,
sqrt(E_pi ||A(pi E*)||²) <= M sqrt(E_pi G(pi E)) + C H.
Both true observed and permuted G divide by (M+H)^2. Thus a sufficient condition for G(E*) strictly above its exact permutation expectation is
H < M [sqrt(G(E)) - sqrt(E_pi G(pi E))] / (2 C).
The bound is valid for every possible allocation of the added positives with fixed partitions; it does NOT require missing-at-random. Exact expectations from PR151 are used, not MC averages. This does not preserve p-values or ensure a specific ratio, and cannot address false-positive records, missing candidates, misidentified families, or changed eligibility. An H outside the bound means only that this guarantee is uninformative, not that such an allocation exists or reverses a finding.

| Candidate role | Partition | Group statistic | M | Strict H threshold | Max guaranteed integer H |
|---|---|---|---:|---:|---:|
| male | base | combined | 37 | 0.8855 | 0 |
| male | base | sire | 37 | 1.5037 | 1 |
| male | base | dam | 37 | 0.1073 | 0 |
| male | rank20 | combined | 37 | 0.7729 | 0 |
| male | rank20 | sire | 37 | 1.2830 | 1 |
| male | rank20 | dam | 37 | 0.1074 | 0 |
| female | base | combined | 1863 | 19.1156 | 19 |
| female | base | sire | 1863 | 30.0788 | 30 |
| female | base | dam | 1863 | 0.7068 | 0 |
| female | rank20 | combined | 1863 | 17.1869 | 17 |
| female | rank20 | sire | 1863 | 26.4773 | 26 |
| female | rank20 | dam | 1863 | 0.6767 | 0 |

For rank20, combined statistic female 17, sire component female 26; male combined zero, sire component one. These weak worst-case guarantees should not be interpreted as an estimated level of ascertainment, tipping point, effect size, or biological robustness. A true reproductive endpoint remains unidentified without registration. Retain observed-entry association as the empirical estimand; publication remains HOLD pending source permissions and registration verification.
