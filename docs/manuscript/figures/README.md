# Draft figures — manuscript v0.14
Generated directly from pinned aggregate JSON receipts. Reproduce from repository root: `node scripts/render_directional_selection_figures.mjs`. Use `--check` for byte-for-byte regeneration and input blob checks. No raw race or horse data. SVG is editable vector output. Initial raster render was visually inspected (all six figures); interval geometry defect in Figures 3–5 corrected. Final rerender and geometry QA passed (run 46855373718), all three repaired panels visually verified; not submission-certified.

| Figure | File | Evidence |
|---|---|---|
| 1 | [Historical](fig1-historical.svg) | PR142 primary matched contexts, long HOLD |
| 2 | [Environment](fig2-environment.svg) | PR153 matched going, PR154 held-out gains, PR155 synthetic control |
| 3 | [Sorting](fig3-sorting.svg) | PR144 entry/intensity, PR146 residualized traits; gray null ranges |
| 4 | [Continuity](fig4-continuity.svg) | PR148 matched parent–offspring; gray null ranges |
| 5 | [Lineage](fig5-lineage.svg) | PR151 binary G, PR152 female pooled cohort gain; gray conditional bootstrap intervals |
| 6 | [Transmission](fig6-neutral.svg) | PR149/150 hypothetical neutral allocation variance |

The source manifest pins every input Git blob. All panels are descriptive or conditional as indicated; not causal, actual breeding participation, heritability, genetic drift, Ne, or forecasting. Full adverse results and HOLDs remain in the receipts.

## Supplementary figures
[S1: Experience-stage associations](supp1-experience.svg) — PR158/159 paired contrasts, retaining male entry HOLD and female primary stage-specific uncertainty in the linked result documents. Reproduce with `node scripts/render_directional_selection_supplement.mjs --check`. Figure uses common-control stage contrast (A), same later target prior-performance attenuation (B), and early versus late assessment attenuation of entry association (C). Different estimands and units; not a causal pathway. Main six figures unchanged. Raster verification passed (run 46892658379).

[S2: Same-support cross-endpoint comparison](supp2-cross-endpoint.svg) — PR160 primary CP and CPQ, full feature-set and depth/shrinkage sensitivities. `node scripts/render_directional_selection_cross_endpoint.mjs --check`. Paired conditional sire-cluster intervals, male pooled HOLD; not mutual information. S1/S2 raster QA passed; both rendered previews visually inspected.


[S3: Estimator and shrinkage sensitivity](supp3-estimator-robustness.svg) — PR160–162. **Figure S3. Estimator and shrinkage sensitivity on common information support.** A, fractional squared-error reduction from adding recorded sire-group terms to the identical later-target context and prior-own-performance baseline (CP); B, paired entry-minus-assessment contrast. Female primary continuing-horse panel (n=1,943; 943 observed positives; 51 sire groups), sequential, jointly estimated and curvature-calibrated models. Asterisks identify the frozen primary penalty of each successive protocol, not independent replications. Gray lines show conditional sire-cluster 95% intervals, conditional on fixed fits. Calibration matches local conditional shrinkage rather than joint effective degrees of freedom. The calibrated primary contrast includes zero; the entry gain does not. Male pooled comparisons HOLD. Full CPQ and shorter-depth lanes remain in the receipts.

[S4: Observation filters and family placement](supp4-observation-placement.svg) — PR165/166. **Figure S4. Observed offspring filters and count-preserving family placement.** A, female observed combined G divided by the respective fine rank20-conditioned null expectation for age-2 to both-age continuation (frozen primary), all to age-2, all to source-defined JRA under child-link thinning, and JRA under parent-count-vector placement. The denominator is the Monte Carlo mean for thinning and analytic expectation for count-fixed placement; ranges are central 95% conditional null ranges, not confidence intervals. B, combined, sire and dam components for the JRA parent-block test. Each permutation fixes 1,626 positive parents, 2,714 links, inverse HHI 1,386.11 and original child-birth count profiles; 378 parents in 120 mixed-binary strata. Different nulls are not a single causal trajectory. Repeat-age primary unresolved; female JRA is secondary; male count-fixed HOLD. No never-raced or registered-foal denominator.

Reproduce S3/S4 with `node scripts/render_directional_selection_late_supplement.mjs --check`. Five input receipt blobs pinned in renderer. Exact regeneration, XML/domain checks and raster QA passed (runs 47605137471, 47605137541); S3/S4 previews visually inspected. Main six and S1/S2 byte-identical.
