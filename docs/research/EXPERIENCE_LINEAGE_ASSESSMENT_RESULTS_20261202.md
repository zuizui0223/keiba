# Experience-stage dependence of recorded sire-group associations with archived assessment
2026-12-02 JST. [Frozen protocol](EXPERIENCE_LINEAGE_ASSESSMENT_PROTOCOL_20261202.md); [successful run](https://github.com/zuizui0223/keiba/actions/runs/46861969391); [aggregate receipt](../evidence/experience-lineage-assessment-20261202.json). All PR143/145/146/151/157 replay gates and original sequence, missing-start exclusion and ridge oracles passed.

## Matched support
Primary k=3: first three vs next three original classified JRA starts at ages 2–4. Male 4,102 depth eligible, 3,765 retained, 31 observed positive; female 3,048 eligible, 2,834 retained, 1,273 positive. No ambiguous same-day horses. Held-out supported male 2,635 (60 recorded sire groups), female 1,943 (51 groups; 943 observed positives). Sensitivity k=2: male 4,857 retained, 3,505 supported; female 4,029 retained, 2,870 supported (1,205 positives). Continuing and exactly matched horses are selective. These are first observed classified starts in the archive scope, not verified debuts.

## Direct assessment association
Gain = fixed baseline minus group-adjusted MSE of assessment standardized by training-phase target SD. Common controls are first 2k-start realized rank, speed, scalar class shift, original total early-career effort; stage controls use each stage's own realized rank/speed/class shift and original total effort. Training and evaluation are separated by birth cohort, not observation time; this is retrospective conditioning on realized outcomes, not a pre-race information set.

| k | Role | Controls/offset penalty | N | Groups | Early MSE gain | Late MSE gain | Early−late | Conditional sire-cluster 95% |
|---|---|---|---:|---:|---:|---:|---:|---|
| 2 | male | common/2 | 3505 | 69 | 0.050549 | 0.009661 | 0.040888 | [0.012345, 0.080431] |
| 2 | male | common/10 | 3505 | 69 | 0.053040 | 0.010994 | 0.042046 | [0.014259, 0.080632] |
| 2 | male | stage/2 | 3505 | 69 | 0.055946 | 0.025196 | 0.030750 | [0.005352, 0.062199] |
| 2 | male | stage/10 | 3505 | 69 | 0.056900 | 0.027692 | 0.029208 | [0.004737, 0.059087] |
| 2 | female | common/2 | 2870 | 61 | 0.048676 | 0.005969 | 0.042707 | [0.017130, 0.073847] |
| 2 | female | common/10 | 2870 | 61 | 0.050125 | 0.007817 | 0.042308 | [0.017440, 0.072987] |
| 2 | female | stage/2 | 2870 | 61 | 0.049349 | 0.024045 | 0.025304 | [0.002615, 0.050150] |
| 2 | female | stage/10 | 2870 | 61 | 0.050298 | 0.026245 | 0.024054 | [0.002504, 0.047735] |
| 3 | male | common/2 | 2635 | 60 | 0.046976 | 0.000002 | 0.046975 | [0.022859, 0.075892] |
| 3 | male | common/10 | 2635 | 60 | 0.048466 | 0.002691 | 0.045775 | [0.022646, 0.074033] |
| 3 | male | stage/2 | 2635 | 60 | 0.045679 | 0.012648 | 0.033030 | [0.012077, 0.056430] |
| 3 | male | stage/10 | 2635 | 60 | 0.046664 | 0.015983 | 0.030681 | [0.010401, 0.052439] |
| 3 | female | common/2 | 1943 | 51 | 0.041801 | 0.002304 | 0.039497 | [0.015678, 0.067117] |
| 3 | female | common/10 | 1943 | 51 | 0.042746 | 0.005769 | 0.036977 | [0.014227, 0.063020] |
| 3 | female | stage/2 | 1943 | 51 | 0.034406 | 0.021983 | 0.012422 | [-0.006282, 0.029834] |
| 3 | female | stage/10 | 1943 | 51 | 0.035685 | 0.024516 | 0.011169 | [-0.005492, 0.026813] |

Primary common/2 gains male .046976→.000002, female .041801→.002304. Relative MSE reductions 9.345%→.00058% male, 7.896%→.900% female. Paired early-minus-late contrast male .046975 [.022859,.075892], female .039497 [.015678,.067117]. Both raw-unit and relative reductions decrease in these primary panels. All cohort point contrasts positive; one female primary cohort conditional interval crosses zero. Stage-specific controls preserve positive point differences, but female k=3/2 [−.006282,.029834] includes zero (also stronger shrinkage includes zero). Male stage and both sexes k=2 stage differences have positive conditional sire intervals. Therefore the main retrospective association is stage dependent; adjustment sensitivity prevents a universal mechanism claim. Group label may proxy bloodline, selection, class, management or correlated phenotype. Late gain near zero is not equivalence or absence of family information.

## Entry association overlap
Same-support RSC entry baseline and early or late archived-assessment addition. Group gain is baseline log loss minus offset-model log loss. Late−early group gain compares attenuation after adding early vs late assessment, not causal mediation or measured mutual information.

| k | Role | Offset penalty | N | No assessment | Early | Late | Late−early | Conditional sire-cluster 95% |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 2 | male | 2 | HOLD 2/3 | — | — | — | — | — |
| 2 | male | 10 | HOLD 2/3 | — | — | — | — | — |
| 2 | female | 2 | 2870 | 0.043788 | 0.027705 | 0.036785 | 0.009079 | [0.004075, 0.015131] |
| 2 | female | 10 | 2870 | 0.036027 | 0.023682 | 0.030605 | 0.006924 | [0.002624, 0.012366] |
| 3 | male | 2 | HOLD 2/3 | — | — | — | — | — |
| 3 | male | 10 | HOLD 2/3 | — | — | — | — | — |
| 3 | female | 2 | 1943 | 0.033003 | 0.019581 | 0.027459 | 0.007878 | [0.003383, 0.012758] |
| 3 | female | 10 | 1943 | 0.027716 | 0.018043 | 0.023208 | 0.005165 | [0.001863, 0.008715] |

Female k=3/2 group gains .033003, .019581, .027459; paired contrast .007878 [.003383,.012758], all three cohort contrasts positive. Early assessment baseline log loss .616339 vs late .626303, difference −.009964, sire-cluster interval [−.018454,−.001412], dam interval includes zero. k=2 and penalty10 contrast same direction with positive sire intervals. Male pooled entry HOLD: held-out 2010 has four supported positives. No sex contrast. In the female primary comparison early attenuation .013422, late .005544; the paired difference of attenuations equals .007878. Neither real fertility nor breeding participation is observed.

## Interpretation and paper placement
The empirical pattern supports an experience-stage dependence of additional recorded sire-group association and its overlap with archived assessment. It is compatible with, but does not establish, replacement of pedigree cues by individual experience. Common controls use later realized outcomes and original total effort; score timing unverified; target variability, race sorting, career continuation, unobserved management and outcome windows matter. Fixed-model conditional resampling omits refitting and crossed-family uncertainty. Same archive/cohorts; secondary sensitivity not independent replication. No actual neutral drift, heritability, information-mediated breeding effect or odds forecasting. Include in supplementary robustness alongside PR157 and distinguish from the paper's primary empirical estimands. No raw export, new registry acquisition, main merge or submission; permissions remain unresolved.
