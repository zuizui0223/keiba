# Directional sorting and residual family placement: a geometric interpretation

2026-12-11 JST. Deterministic post-result re-expression of PR151's pinned aggregate receipt (blob a136fbb3fdc42cd8f26286c29eb0df31c141d9bb), following PR173. No new fitted model, empirical sample, randomization, or threshold search. This is an elementary geometric bound, not a new general theory of selection or a separately confirmed finding.

## Representation and phenotype
For a fixed sex-specific candidate set, let E_i indicate at least one observed racing descendant; M=sum_i E_i; q_i=E_i/M. The coarse birth/effort-cell reference is r_i=M_h/(M n_h), preserving the observed entry total M_h and candidate count n_h of cell h. Put d=q-r. For any fixed parent trait z, the difference in representation-weighted mean is d^T z. For r_i>0 this equals Cov_r(z,q_i/r_i), since sum_i q_i=sum_i r_i=1; cells with r_i=0 also have q_i=0 and contribute zero. This is a Price-style selection component for observed representation, not a reproductive fitness or evolutionary-change estimate. A child phenotype difference would also require the separate transmission term and a compatible parent/offspring mapping. Sex roles and observational stages must not be pooled as equivalent genetic contributions.

Let H stack incidence matrices of recorded sire and dam labels: the vector Hd contains family representation changes relative to r. G=||Hd||^2 is their total unweighted squared magnitude. Each coordinate is a representation contrast for a fixed family indicator. Sire and dam are overlapping partitions, not biological social groups or a hierarchical multilevel selection model. G is not a genetic relationship matrix, effective population size, or group fitness.

Directional sorting can fix d^T z while leaving Hd variable. Example: eight candidates in two equally sized sire groups, each with two high and two low binary trait values. Select exactly three high and one low candidate. All sixteen equally likely allocations under this conditional null have trait contrast 0.25, individual squared weight contrast 0.125, and four equally weighted entries. Eight allocations give sire contributions 2:2 (sire G=0); eight give 3:1 or 1:3 (G=0.125). The null mean sire G is 0.0625. This exact example demonstrates nonidentification of family placement by marginal phenotype sorting or entry concentration alone.

## Geometric bound
For each already specified PR151 fine rank or nested rank/assessment partition s within coarse cell h, permute the observed E labels while fixing the entry count in s. Let mu=E_pi[d]; its elements are the observed entry fraction in fine stratum s divided by M, minus r_i. Define a=H mu, e=H(d-mu), B=||a||^2, V=E_pi||H(d_pi-mu)||^2. Then G=||a+e||^2 and E_pi G=B+V, since the null residual has mean zero. The latter identity is the existing PR151 analytic expectation.

The new deterministic re-expression is
( sqrt(G)-sqrt(B) )^2 <= ||e||^2 <= ( sqrt(G)+sqrt(B) )^2.
It follows from the reverse and ordinary triangle inequalities, and uses only G and the already archived B. The lower bound L is attained algebraically for collinear vectors of suitable direction, but need not be attainable under the binary allocation constraints. V is the existing randomization expectation of the residual squared norm. L/V (when V>1e-15) is a lower bound relative to that expectation, not a p value, a causal fraction, or a confidence interval. It shows how large a residual norm is required even under the most favorable vector orientation. Actual residual vectors and their direction are not recovered from these aggregates. A small lower bound does not show absence of residual alignment; an expectation is not a tail threshold. Preserve original permutation tails unchanged.

## Aggregate-derived values
All 84 original role-by-partition comparisons retained in [receipt](../evidence/family-placement-geometric-bound-20261211.json). Identity B+V=E_pi G checked, maximum absolute discrepancy 1.39e-17. Primary all-candidate rank20 blocking; complete quote-history rank50/assessment3 is a separate overlapping sensitivity (not the class-adjusted PR173 support).

| Candidate lane | Sex | Partition | Role | Original G / E_pi G | Minimum residual squared norm / V |
|---|---|---|---|---:|---:|
| all | female | rank20 | combined | 5.1830 | 4.3784 |
| all | female | rank20 | sire | 7.5879 | 8.2822 |
| all | female | rank20 | dam | 1.1200 | 0.5687 |
| all | male | rank20 | combined | 1.8079 | 1.0463 |
| all | male | rank20 | sire | 2.3951 | 1.4607 |
| all | male | rank20 | dam | 1.1030 | 0.6603 |
| quote full | female | rank50_assessment3 | combined | 3.9195 | 3.4052 |
| quote full | female | rank50_assessment3 | sire | 4.9681 | 6.3672 |
| quote full | female | rank50_assessment3 | dam | 1.1115 | 0.5057 |
| quote partial80 | female | rank50_assessment3 | combined | 3.9727 | 3.4896 |
| quote partial80 | female | rank50_assessment3 | sire | 5.0406 | 6.5459 |

For all 4,981 female candidates (1,863 positive), rank20 combined G=.00433057837, B=.00029605007, V=.00053948319, L=.00236205958, U=.00689119731. Thus the observed residual squared norm must be at least 4.378 times its null expectation (residual norm at least sqrt(4.378)=2.092 times null RMS). The female sire lower bound is 8.282 times its expected squared residual norm. These are arithmetic consequences of prior data, not new independent statistical evidence or a measure of variance explained. The male and dam bounds are much weaker; no between-sex or between-role test. Some dam bounds below one coexist with supported original permutation tests of G, which is not a contradiction: the norm bound and the original test address different quantities. Nested assessment strata contain observed outcomes through fixed stratum counts and do not establish an out-of-sample predictive mechanism.

## Connection and scope
PR173 complements this geometric result with a held-out association conditional on measured rank, effort, assessment, class shift and both speed measures. It is a distinct estimand and partly overlapping source, not validation of the geometric residual vector. PR166 holds the distribution of retained parent counts fixed in a secondary JRA restriction; family placement matters even without changing marginal concentration. PR149/150 connect d and recorded family groups to conditional synthetic allele transmission variance under explicit hypothetical founder assumptions, not measured genetic drift. No causal family preference, group selection, kin selection, or heritability established.

The distinction between trait improvement and family contributions is established in breeding theory (Robertson 1961; Meuwissen 1997); the covariance identity is a standard Price-equation relation (Frank 2012), and multilevel selection requires additional biological definitions (Gardner 2015). The contribution here is applying these distinctions to observed racing-descendant entry with performance-conditioned allocation and fixed candidate support, not inventing covariance partitioning or a new population-genetic law.

## References
- Robertson A (1961). Inbreeding in artificial selection programmes. Genet Res 2:189–194. https://doi.org/10.1017/S0016672300000690
- Meuwissen THE (1997). Maximizing the response of selection with a predefined rate of inbreeding. J Anim Sci 75:934–940. https://doi.org/10.2527/1997.754934x
- Frank SA (2012). Natural selection. IV. The Price equation. J Evol Biol 25:1002–1019. https://doi.org/10.1111/j.1420-9101.2012.02498.x
- Gardner A (2015). The genetical theory of multilevel selection. J Evol Biol 28:305–319. https://doi.org/10.1111/jeb.12566

Keep the manuscript's primary family-alignment estimand, all previous HOLDs and observation/permission limitations. This note is supplementary theory and deterministic arithmetic, not another model series or a reason to reopen H3. No raw export, new permissions, main merge or submission.
