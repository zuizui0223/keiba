# Binary lineage entry beyond coarse performance and collective assessment

2026-12-02 JST. [Frozen protocol](LINEAGE_ENTRY_ASSESSMENT_PROTOCOL_20261201.md), [successful run](https://github.com/zuizui0223/keiba/actions/runs/46664922084), [receipt](../evidence/lineage-entry-assessment-20261202.json). PR143, 144 entry, 145 source/join, 146 quote coverage, 149 observed exact variance and 150 selection parity passed. Exact analytic binary group-square expectation checked against all simulation lanes and small exhaustive oracle.

| Coverage | Role | Null | Candidates | Positive | Movable candidates | Observed/expected combined G | Upper-tail p | Sire ratio | Dam ratio | Rank entry observed/null mean | Assessment entry observed/null mean |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| all | male | base | 5846 | 37 | 4102 | 2.0040 | 0.0005 | 2.9189 | 1.1029 | 1.4532/-0.0013 | NA |
| all | male | rank100 | 5846 | 37 | 1496 | 1.8876 | 0.0005 | 2.5976 | 1.1022 | 1.4532/1.1942 | NA |
| all | male | rank50 | 5846 | 37 | 1056 | 1.8185 | 0.0010 | 2.4227 | 1.1021 | 1.4532/1.3459 | NA |
| all | male | rank20 | 5846 | 37 | 555 | 1.8079 | 0.0015 | 2.3951 | 1.1030 | 1.4532/1.4107 | NA |
| all | female | base | 4981 | 1863 | 4981 | 7.0613 | 0.0005 | 13.0908 | 1.1258 | 0.3454/0.0000 | NA |
| all | female | rank100 | 4981 | 1863 | 4981 | 5.6303 | 0.0005 | 8.6773 | 1.1217 | 0.3454/0.3212 | NA |
| all | female | rank50 | 4981 | 1863 | 4981 | 5.4879 | 0.0005 | 8.3156 | 1.1217 | 0.3454/0.3341 | NA |
| all | female | rank20 | 4981 | 1863 | 4942 | 5.1830 | 0.0005 | 7.5879 | 1.1200 | 0.3454/0.3447 | NA |
| full | male | base | 5438 | 31 | 3768 | 2.2640 | 0.0005 | 3.4230 | 1.1240 | 1.5646/0.0004 | 1.3508/0.0027 |
| full | male | rank100 | 5438 | 31 | 1277 | 2.1007 | 0.0005 | 2.9617 | 1.1229 | 1.5646/1.2138 | 1.3508/1.0297 |
| full | male | rank100_assessment3 | 5438 | 31 | 584 | 1.8397 | 0.0030 | 2.3395 | 1.1218 | 1.5646/1.2801 | 1.3508/1.2535 |
| full | male | rank50 | 5438 | 31 | 870 | 2.0500 | 0.0005 | 2.8314 | 1.1222 | 1.5646/1.3660 | 1.3508/1.1131 |
| full | male | rank50_assessment3 | 5438 | 31 | 378 | 1.8200 | 0.0040 | 2.2970 | 1.1220 | 1.5646/1.4181 | 1.3508/1.3106 |
| full | female | base | 4686 | 1705 | 4686 | 7.3454 | 0.0005 | 13.6717 | 1.1234 | 0.3554/-0.0005 | 0.4683/-0.0004 |
| full | female | rank100 | 4686 | 1705 | 4686 | 5.8415 | 0.0005 | 9.0241 | 1.1187 | 0.3554/0.3274 | 0.4683/0.2682 |
| full | female | rank100_assessment3 | 4686 | 1705 | 4656 | 3.9749 | 0.0005 | 5.0659 | 1.1110 | 0.3554/0.3536 | 0.4683/0.4289 |
| full | female | rank50 | 4686 | 1705 | 4686 | 5.6678 | 0.0005 | 8.5799 | 1.1196 | 0.3554/0.3460 | 0.4683/0.2866 |
| full | female | rank50_assessment3 | 4686 | 1705 | 4543 | 3.9195 | 0.0005 | 4.9681 | 1.1115 | 0.3554/0.3555 | 0.4683/0.4331 |
| partial80 | male | base | 5621 | 31 | 3939 | 2.2628 | 0.0005 | 3.4213 | 1.1230 | 1.5694/-0.0040 | 1.3511/-0.0027 |
| partial80 | male | rank100 | 5621 | 31 | 1286 | 2.1131 | 0.0005 | 2.9962 | 1.1219 | 1.5694/1.2181 | 1.3511/1.0298 |
| partial80 | male | rank100_assessment3 | 5621 | 31 | 614 | 1.9002 | 0.0010 | 2.4733 | 1.1214 | 1.5694/1.2821 | 1.3511/1.2469 |
| partial80 | male | rank50 | 5621 | 31 | 872 | 2.0470 | 0.0015 | 2.8246 | 1.1216 | 1.5694/1.3776 | 1.3511/1.1341 |
| partial80 | male | rank50_assessment3 | 5621 | 31 | 378 | 1.8185 | 0.0030 | 2.2961 | 1.1201 | 1.5694/1.4302 | 1.3511/1.3246 |
| partial80 | female | base | 4833 | 1765 | 4833 | 7.4547 | 0.0005 | 13.8926 | 1.1228 | 0.3539/-0.0003 | 0.4643/-0.0003 |
| partial80 | female | rank100 | 4833 | 1765 | 4833 | 5.8625 | 0.0005 | 8.9997 | 1.1183 | 0.3539/0.3271 | 0.4643/0.2681 |
| partial80 | female | rank100_assessment3 | 4833 | 1765 | 4803 | 4.0696 | 0.0005 | 5.2100 | 1.1108 | 0.3539/0.3527 | 0.4643/0.4285 |
| partial80 | female | rank50 | 4833 | 1765 | 4833 | 5.6438 | 0.0005 | 8.4534 | 1.1187 | 0.3539/0.3454 | 0.4643/0.2855 |
| partial80 | female | rank50_assessment3 | 4833 | 1765 | 4689 | 3.9727 | 0.0005 | 5.0406 | 1.1102 | 0.3539/0.3546 | 0.4643/0.4299 |

All candidates: base binary G ratios 2.004 male and 7.061 female; primary rank50 1.818 and 5.488; rank20 1.808 and 5.183. Rank20 continuous rank-entry observed within central null 95% for both roles (male 1.453 vs [1.354,1.478]; female .3454 vs [.3414,.3479]). This is stronger balance evidence than PR150 rank quintiles, not proof of complete distributional balance or absence of residual confounding. All rank20 positives remain movable (37/1863), but only 555 male candidates move. The main excess is in source sire-group square. G is dimensionless sum of group weight deviations squared, NOT a variance ratio from PR149, actual drift, kinship coefficient, or effective population size.

Full quote support: male rank50 2.050, rank50+assessment3 1.820; female 5.668→3.920, upper-tail .004/.0005 on final partitions. Partial80 similar 1.818/3.973. These nested partitions mechanically condition on more information, and cannot attribute the contrast to causal market information. Female full joint lane continuous rank-entry observed .35536 within null interval [.34934,.36134], but assessment entry .46827 exceeds [.42164,.44514]; male rank-entry 1.56456 exceeds [1.30181,1.52951]. Thus neither complete conditional balance nor causal assessment-independent residual established. All p values exploratory, unadjusted; same source, not independent replication. Sex-specific ratios and support are not directly comparable effect sizes. Binary E is observed racing offspring, not actual entry into reproduction; no verified breeding/registration census. Quote semantics and clock remain unverified. No raw data, wagering, forecasts or main merge.

## Decision
Retain stage-specific lineage concentration beyond finely stratified observed rank as the best new result. Use assessment conditioning only as a partial association sensitivity. Next verify whether early source family labels generalize as a group-level entry association across birth cohorts, independently of held-out candidate outcomes and with controlled phenotype/assessment support. Do not claim a causal information channel, genetic selection response, or measured neutral allele-frequency changes. Integrate empirical and synthetic lanes as separate evidential tiers.
