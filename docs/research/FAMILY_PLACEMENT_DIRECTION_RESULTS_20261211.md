# Exact direction of family placement beyond conditional performance sorting

2026-12-11 JST. [Frozen protocol](FAMILY_PLACEMENT_DIRECTION_PROTOCOL_20261211.md), [successful empirical replay](https://github.com/zuizui0223/keiba/actions/runs/48711200282), [full receipt](../evidence/family-placement-direction-20261211.json). Analysis commit e15e0a62414cfbb5121cb3b797e15a757f38c693. Original PR143/145/151/174 replay and synthetic checks passed. Independent aggregate checks: 84 unique role/partition comparisons, 18 near-zero mean axes HOLD, maximum absolute difference across checked prior values and algebraic identities 4.71845e-16. Full job stdout parsed; artifact metadata digest matches upload log, ZIP bytes not independently extracted.

## Direction and magnitude
The original primary female all-candidate rank20 sample (4,981 candidates, 1,863 observed positive) has G=.00433057837, B=.00029605007, V=.00053948319, T=.00270621163 and J=.00066415834, satisfying G=B+2J+T. T/V=5.0163. The signed projection coefficient alpha=J/B=2.2434 means the parallel component of the **observed** vector is 3.2434 times the null mean vector (1+alpha). Orthogonal residual energy is .00121623970, or 44.94% of T, and 2.2781 times its exact null expectation. The sire component T/V=9.0000 and orthogonal/null=2.7555; dam 1.1001 and 1.0978. These are descriptive ratios, not separately calibrated tails, tests of role differences, or causal effects. The near-zero null mean axes are not normalized.

## Excess accounting (secondary deterministic arithmetic)
Let P=||proj_a(e)||² and O=||e-proj_a(e)||², with null expectations P0 and O0. Since V=P0+O0 and the original conditional null has zero residual mean,
G-E_pi G=2J+(P-P0)+(O-O0).
These are signed additive components; percentages use G-E_pi G when positive and are not fractions of genetic, causal or explained variance. They can be negative. The residual orthogonal fraction O/T answers a different question and must not be labeled the fraction of excess G.

Primary female combined: G-E_pi G=.00349504511, 2J=.00132831667 (38.01%), P-P0=.00148438224 (42.47%), O-O0=.00068234620 (19.52%). In the complete quote rank50/assessment3 panel the orthogonal excess is 12.64%, in partial80 12.18%; overlapping sensitivities, not independent replication. In the male rank20 sire panel O-P0 is NOT the definition; correctly O-O0 is negative (-.00012128249, -0.27% of excess), and O/O0=.9947. This illustrates why a large residual fraction can coexist with no positive orthogonal excess. Retain all 84 original entries and the signed components for all 66 defined axes, not a favorable subset.

| Lane | Sex | Partition | Role | T/V | alpha | O/T | O/O0 | 2J / excess | (P-P0) / excess | (O-O0) / excess |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| all | male | rank20 | combined | 1.441 | 1.296 | 76.02% | 1.119 | 54.73% | 33.34% | 11.93% |
| all | male | rank20 | sire | 1.794 | 1.584 | 52.55% | 0.995 | 57.51% | 42.76% | -0.27% |
| all | male | rank20 | dam | 1.100 | 0.069 | 99.97% | 1.100 | 9.56% | 0.26% | 90.17% |
| all | female | rank20 | combined | 5.016 | 2.243 | 44.94% | 2.278 | 38.01% | 42.47% | 19.52% |
| all | female | rank20 | sire | 9.000 | 2.560 | 29.88% | 2.755 | 38.13% | 48.62% | 13.25% |
| all | female | rank20 | dam | 1.100 | 0.130 | 99.78% | 1.098 | 26.94% | 1.69% | 71.37% |
| full | female | rank50_assessment3 | combined | 4.122 | 1.377 | 43.88% | 1.828 | 51.84% | 35.52% | 12.64% |
| full | female | rank50_assessment3 | sire | 7.206 | 1.491 | 30.06% | 2.218 | 52.14% | 38.68% | 9.17% |
| full | female | rank50_assessment3 | dam | 1.103 | 0.078 | 99.89% | 1.102 | 22.72% | 0.82% | 76.46% |
| partial80 | female | rank50_assessment3 | combined | 4.198 | 1.395 | 42.83% | 1.817 | 51.83% | 35.99% | 12.18% |
| partial80 | female | rank50_assessment3 | sire | 7.360 | 1.513 | 28.80% | 2.171 | 52.13% | 39.27% | 8.60% |
| partial80 | female | rank50_assessment3 | dam | 1.103 | 0.074 | 99.90% | 1.102 | 22.51% | 0.77% | 76.72% |

## Interpretation and limitations
Amplification of the fixed conditional-null mean family vector alone cannot reproduce the primary observed female vector, since its perpendicular component is nonzero. The orthogonal energy also exceeds its original null expectation descriptively, but no new permutation tail or interval is attached; retain the original G test. Orthogonality refers to recorded-family coordinate space, not a distinct biological mechanism, unrelated individuals, or neutral evolution. Mean axes depend on the realized fine-stratum entry counts and candidate composition and are not causal selection gradients. The combined axis is distinct from the separate sire/dam axes, so their orthogonal energies need not add to the combined orthogonal energy. No direct sex or role comparison. PR173 prediction association is a complementary different estimand.

The [external traceability audit](EXTERNAL_LIFE_STAGE_TRACEABILITY_20261211.md), originally PR176, supplies independent published evidence that racing participation and domain-specific observation differ, plus a fictional nonidentification example. It does not replicate the Japanese family effect or identify its causes. For the primary empirical endpoint, both amplification and off-axis structure can reflect unmeasured performance, management, reproduction or record inclusion. Registered-foal linkage, source-use permission and independent validation remain decisive; H3 support remains HOLD. Close this deterministic geometry series. No additional fits, null variants, genetic claim, main merge or submission.
