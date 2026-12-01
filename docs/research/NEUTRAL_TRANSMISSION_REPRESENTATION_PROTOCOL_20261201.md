# Neutral transmission conditional on observed racing-offspring representation

2026-12-01 JST. Frozen secondary study after PR143/144/147, independent of running PR148. Motivation: directional phenotypic sorting and stochastic transmission of neutral alleles may coexist. See Chen et al. (2019), Allele frequency dynamics in a pedigreed natural population, PNAS, https://pmc.ncbi.nlm.nih.gov/articles/PMC6369762/; Khaldari et al. (2013), https://doi.org/10.7482/0003-9438-56-518-2013 (gene dropping in selected quail). Unlike these complete-pedigree applications, we do NOT have a complete reproductive pedigree or measured founder genotypes, so this is a conditional synthetic null with real observed offspring counts and a shallow source-label genealogy, not an estimate of actual genetic drift, effective population size, or selected loci.

## Fixed source, cohorts and support

Use unchanged SHA-pinned 2010–21 archive, exact PR143 source loader, candidate eligibility, sex, birth cohorts 2008–10, early observed start bins and W (observed classified JRA/NAR offspring born at parent age 6–8 and observed racing ages 2–3). Replay PR143 QA, candidate/support counts, total differential and permutation summary. Include ALL eligible candidates, including zero W and cells with no observed offspring, unlike PR143 standardized selection-differential support. Separate sire-role and dam-role gamete pools; no actual offspring population allele frequency, no joint sex comparison or true reproductive census. Do not assume source labels establish complete relatedness.

Two synthetic ancestry assumptions:
1. Candidate diploid genotypes independently sampled at neutral allele probability p=.5; unrelated founder reference.
2. Each candidate receives one simulated gamete from each of its recorded direct parent groups; hypothetical direct-parent founders have independent diploid genotypes. Candidates sharing a source sire/dam can share neutral alleles. No deeper pedigree or inbreeding inferred. Require every candidate has one nonblank recorded ID/name for each parent role, one normalized name per relevant source parent ID across records, disjoint sire/dam ID sets and no parent ID overlapping the candidate set; otherwise report shallow-pedigree HOLD, retain unrelated reference. Source-label concordance is not an independent studbook audit. No true genotype data.

## Exact conditional decomposition

For sex-specific candidate count N, observed representation weights W_i, M=sum W_i>0, and fixed strata birth×early-start bin, let r_i=M_cell/(M*N_cell). This is the candidate-pool baseline standardized to the observed distribution of contributions across strata. Set d_i=W_i/M-r_i; sum d=0. G_i is simulated candidate allele dosage divided by two. For each candidate, simulate W_i independent Mendelian gametes, B_i conditional Binomial(W_i,G_i). Delta = sum B_i/M - sum r_i G_i. Under unrelated candidates, exact variance is
V_represent = p(1-p)/2 * sum d_i^2,
V_segregation = p(1-p)/(2M),
V_total = V_represent + V_segregation.
With direct-parent group labels s(i),m(i) and independent hypothetical diploid group founders, exact V_represent = p(1-p)/8 * [2 sum d_i^2 + sum_s (sum_{i:s(i)=s} d_i)^2 + sum_m (sum_{i:m(i)=m} d_i)^2]. V_segregation unchanged. This accounts only for one recorded level of candidate ancestry; incomplete relatedness may change either direction. The decomposition is conditional on W, not selection-free reproduction.

Contrast three allocation rules within fixed sex/cohort/effort cells:
- Observed W.
- Integer-balanced W: divide each observed cell's M_cell as evenly as possible among N_cell, using fixed SHA256 order of candidate source IDs for remainder; synthetic reference, not an attainable breeding intervention. Also report exact-variance distribution across 999 random balanced remainder assignments.
- 999 conditional permutations of observed W among candidates, preserving all observed zeros, count concentration, cell totals and sample size; unrelated variance invariant by construction; direct-parent-group variance may differ. Test the observed direct-parent variance against this permutation distribution, positive-tail and two-sided around null median (descriptive conditional diagnostic), not a genetic selection test.

8192 synthetic loci per ancestry model and allocation (observed/fixed balanced); shared candidate genotype draws across allocations, independent gamete draws. Report mean/SD, central 95% simulation range, ratio of simulated to exact variance, separate between-candidate and segregation contributions, observed/ balanced variance ratios, role-specific support and direct-parent group counts, raw contribution concentration (inverse-HHI only, not Ne). Monte Carlo QA variance ratio within [.85,1.15], mean within 5 exact MC standard errors. No actual allele frequencies, fitness, heritability, genetic-trend estimates, or inferred neutral residuals. Genotypes simulated solely under a fixed p=.5; actual founder frequencies, linkage, deeper pedigree and selection on loci not known.

All outputs aggregate, no IDs or individual genotypes. Same observed source used in prior analyses; no independent replication. No main merge, forecasts or wagering.
