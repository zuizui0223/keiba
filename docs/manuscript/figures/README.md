# Draft figures — manuscript v0.8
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

## Supplementary figure
[S1: Experience-stage associations](supp1-experience.svg) — PR158/159 paired contrasts, retaining male entry HOLD and female primary stage-specific uncertainty in the linked result documents. Reproduce with `node scripts/render_directional_selection_supplement.mjs --check`. Figure uses common-control stage contrast (A), same later target prior-performance attenuation (B), and early versus late assessment attenuation of entry association (C). Different estimands and units; not a causal pathway. Main six figures unchanged. Raster verification passed (run 46892658379).

[S2: Same-support cross-endpoint comparison](supp2-cross-endpoint.svg) — PR160 primary CP and CPQ, full feature-set and depth/shrinkage sensitivities. `node scripts/render_directional_selection_cross_endpoint.mjs --check`. Paired conditional sire-cluster intervals, male pooled HOLD; not mutual information. S1/S2 raster QA passed; both rendered previews visually inspected.
