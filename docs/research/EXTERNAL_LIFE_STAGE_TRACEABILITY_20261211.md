# External life-stage and record-domain audit: what observed family placement cannot identify

2026-12-11 JST. Follow-up to PR174, not a new Japanese effect test. Published external aggregate arithmetic and a deliberately fictional exact counterexample. No individual-level records acquired, no new permission, no independent replication of family alignment, and no relaxation of H3.

## Prospective external evidence

Mouncey et al. (2025), Veterinary Record, doi:10.1002/vetr.5777, followed a convenience cohort recruited on seven UK/Irish studs in 2019–2020. Use the final article, not the conference abstract (different birth denominators). The published counts are 275 recruited foals, 262 alive at the end of year two, 248 entering training and 207 known to have raced worldwide by the end of year four. The final article explicitly describes the fraction racing among those entering training. Arithmetic:

- 262/275 = 95.2727% alive at year two.
- 248/262 = 94.6565% entering training among the year-two cohort.
- 207/248 = 83.4677% racing among entrants to training.
- 207/275 = 75.2727% observed racing in the birth cohort. Product of the preceding three fractions equals 207/275.
- 81/248 = 32.6613% initially trained outside the UK (248 total minus 167 UK).
- The published 82 permanent exports and eight unknown outcomes are separate, potentially overlapping attributes, not additional sequential losses.

Mouncey et al. (online 2025, issue 2026), Equine Veterinary Journal, doi:10.1111/evj.70084, analyzed 129 eligible yearlings with early-life turnout data from six studs. This is an overlapping subset of the same research project, not a second independent cohort. 98/129 (75.9690%) raced worldwide; British Horseracing Authority performance records were available for 84/129 (65.1163%). All 14 raced horses missing these performance records had trained and raced outside GB. Thus 14/98 = 14.2857% of known racers lacked the BHA performance records; the two fractions differ by 14/129 = 10.8527 percentage points. This is a record-domain contrast, not an estimate of an archive's general sensitivity or of Japanese missing offspring. The study also reports associations of early-life management with racing participation, under observational design. It does not establish family-specific ascertainment in Japan.

Sources:
- https://doi.org/10.1002/vetr.5777 (final article, Results: training and racing; Discussion: training and racing).
- https://doi.org/10.1111/evj.70084 (Results 3.1–3.2; Data Availability).
- https://pubmed.ncbi.nlm.nih.gov/41000051/
- https://pubmed.ncbi.nlm.nih.gov/40851510/

These publications supply independent context for life-stage and recording distinctions, not a replication of PR151/166/173, a pooled estimate, or a direct measurement of reproductive fitness. The individual records used in both studies were obtained under restricted arrangements; the first article lists reasonable-request access, the second identifies licensed Weatherbys/BHA data. No request or download of individual records made. Do not insert these probabilities into the Japanese cohort.

## Exact illustrative observation-stage nonidentification

Let F_i be the number of registered foals of parent i in a fixed window and q_ij the probability of observing child j in the racing archive. Conditional on the child count and independent child observations, P(E_i=1|F_i,q_i)=1-(1-q_i)^F_i when q_ij=q_i. E_i is the event that at least one child is observed; it is not the event F_i>0. Even equal q across families does not make observed binary entry independent of family when F differs. Independence is illustrative only, not an assumption about the Japanese archive.

Take eight fictional candidates, four each in families A and B, two true registered-foal-positive parents per family, and four true zeros. All candidates have identical rank and effort strata. The true binary family placement statistic G=0 because two of four true positive parents are in each family. Two incompatible latent mechanisms give the same distribution of the observed binary labels:
1. Each positive A parent has one child, each positive B parent three; per-child q=1/2 in both families.
2. Every positive parent has one child; q_A=1/2, q_B=7/8.
In both, the four true-positive parents have independent observed-entry probabilities (1/2,1/2,7/8,7/8). Conditional on exactly two observed positive parents, the three A/B count allocations (2,0), (1,1), (0,2) have unnormalized probabilities 1/256, 28/256, 49/256; hence P(same family | M=2)=50/78=25/39. This gives E(G|M=2)=25/78, since G=1/2 when both observed parents share a family, and 0 otherwise. In the original-style uniform candidate null with two observed entries among all eight candidates, P(same family)=2*C(4,2)/C(8,2)=3/7, E(G)=3/14. The ratio of the two expected G values is 175/117=1.495726. This is a fictional one-role example, not an estimate, p value, lower bound, or calibration to the Japanese observations.

The actual registered-foal binary representation is balanced in both mechanisms. Registered foal count is family-associated in mechanism 1, recording probability is family-associated in mechanism 2. The observed binary vector alone cannot separate them. Actual child counts W and the PR166 fixed-retained-count restriction provide additional information about *observed* links, not the missing true F denominator. Do not infer that the Japanese family placement was produced by either fictional mechanism. Preserve the empirical association and missing-entry bounds; this illustrates why a reproductive or causal interpretation remains HOLD.

## Acquisition status and next decisive gate

- The University of Edinburgh catalogue explicitly links the original Hill et al. 2022 dataset to https://zenodo.org/records/6642607 (https://www.research.ed.ac.uk/en/datasets/thoroughbred-horse-inbreeding-measures-and-racing-phenotypes/). This alternate published listing was not accessible to the web reader. No Dryad retries, file download or schema validation; previous PR164 HOLD remains. If obtained normally, the data can test the racing-participation stage, not automatically the same parent-family estimand.
- New Zealand Thoroughbred race and studbook extracts underpin Legg et al., doi:10.1080/00288233.2025.2492047; access requires the provider's permission. The published study addresses genetic parameters among runners, not necessarily the full parent-candidate denominator.
- NLM catalogue lists an October 2026 JRA graded-race and JBIS pedigree archive (doi:10.5281/zenodo.24487902). It is graded-race selected, overlaps the Japanese race domain, and is not a registered-foal census or independent biological validation; its underlying rights and schemas remain unverified.
- The decisive input remains the candidate-matched registered foal and racing record linkage specified in REGISTERED_OFFSPRING_VALIDATION_HANDOFF_20261205.md. First verify permission and source scope; then estimate stages on identical candidate support. Stop further empirical model variants on the already inspected archive.

No external individual bytes, independent family-effect estimate, new fitted result, causal mechanism, data-rights clearance, main merge or submission. The manuscript v0.19 and all primary/HOLD decisions remain unchanged. This note is review material for the observation-stage limitation, not an additional main result.
