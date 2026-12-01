# Lineage placement after conditioning on observed performance and entry

2026-12-01 JST. [Protocol](LINEAGE_PLACEMENT_PERFORMANCE_PROTOCOL_20261201.md), [successful run](https://github.com/zuizui0223/keiba/actions/runs/46663971742), [receipt](../evidence/lineage-placement-performance-20261201.json). Exact PR143/149 replay passed. Analytic permutation expectation agrees with simulation for grouped variance and both group-square terms in every lane. Synthetic tie/singleton/exhaustive-enumeration oracles passed.

| Role | Permutation strata | Movable candidates | Movable observed-positive | Observed/expected total variance | Upper-tail p for grouped representation variance | Observed selection differential | Null mean selection differential |
|---|---|---:|---:|---:|---:|---:|---:|
| male | base | 4102 | 37 | 1.308339 | 0.0010 | 1.870715 | -0.002981 |
| male | performance | 1691 | 37 | 1.288162 | 0.0015 | 1.870715 | 1.334280 |
| male | entry | 37 | 37 | 1.080126 | 0.2260 | 1.870715 | 1.457473 |
| male | performance_entry | 32 | 32 | 1.070942 | 0.2425 | 1.870715 | 1.662880 |
| female | base | 4981 | 1863 | 2.508007 | 0.0005 | 0.317546 | -0.000407 |
| female | performance | 4981 | 1863 | 2.414728 | 0.0005 | 0.317546 | 0.275633 |
| female | entry | 1863 | 1863 | 1.032883 | 0.1605 | 0.317546 | 0.345417 |
| female | performance_entry | 1863 | 1863 | 1.055749 | 0.0455 | 0.317546 | 0.317411 |

Total variance ratios use the exact expectation, not Monte Carlo ratios; upper-tail tests concern grouped representation variance, include ties, and are unadjusted. Sex-specific conditional comparisons are not a test of sex difference. Observed W, individual concentration, total contributions per base cell and reference r are preserved. One-level source parent-group model with synthetic independent founders, p=.5. No measured allele frequencies or complete reproductive pedigree.

Relative to the original base-null excess, conditioning on observed-positive set reduces excess total variance from .002757921 to .000868109 male (~68.5%), and .000130317 to .000006900 female (~94.7%). This arithmetic contrast between null expectations is NOT a uniquely identified causal share. Under entry-only permutation the observed grouped variance is not unusual (upper-tail .226/.1605). Joint performance×entry null gives male .2425, female .0455; female is a small residual, unadjusted and not a robust independent result. No claim equivalence or no remaining clustering. Coarse performance quintiles preserve substantial but incomplete continuous sorting: null mean selection 1.334 vs observed 1.871 male; .276 vs .318 female, observed exceeds null in both. Therefore the performance-only residual cannot establish lineage concentration independent of continuous performance. Original candidate zero W is lack of recorded racing offspring, not lack of reproduction.

## Novelty and decision
Robertson (1961) already established theoretical selection effects on effective population size through inherited family contributions; see https://doi.org/10.1017/S0016672308009464. Sharman & Wilson (2023) already estimated genetic trends in racing speed (https://doi.org/10.1038/s41437-023-00623-8). Japanese Thoroughbred pedigree inbreeding trends (https://www.jstage.jst.go.jp/article/jes/35/4/35_2407/_article) and genomic inbreeding across 2000/2018/2022 cohorts (https://pmc.ncbi.nlm.nih.gov/articles/PMC13593597/) are independent prior context, not our validation. Proposed novelty is stage-specific alignment of realized racing-offspring representation with source families, while distinguishing performance from archived assessments and conditional transmission variance.

Next: separate observed entry itself (binary W>0) from count intensity. Test entry lineage alignment under tighter continuous-rank blocking, with exact null expectations, balance and movable-stratum diagnostics. Then evaluate whether archived assessment further explains it on independently fixed cross-source coverage support. No actual genetic drift, causal selection, fertility or effective population size inference. No main merge or raw export.
