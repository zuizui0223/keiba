# Same-horse comparison of archived assessment and observed offspring entry
2026-12-02 JST. [Frozen protocol](SAME_SUPPORT_ASSESSMENT_ENTRY_PROTOCOL_20261202.md); [initial execution audit](SAME_SUPPORT_ASSESSMENT_ENTRY_EXECUTION_AUDIT_20261202.md); [successful rerun](https://github.com/zuizui0223/keiba/actions/runs/46880053725); [aggregate receipt](../evidence/same-support-assessment-entry-20261202.json). All PR143/145/146/151/158/159 replay gates and synthetic logistic/ratio oracles passed. Initial run stopped at PR159 numeric replay; diagnostic-only rerun passed the unchanged tolerance. Initial discrepancy cause remains undetermined, not a biological result.

## Common-support contrast
Same target-stage context C, strictly earlier performance P (rank and relative speed), earlier archived assessment Q, same horses, cohort holdout and source-sire group support. Assessment model: standardized linear ridge MSE. Entry model: Bernoulli ridge, Brier and log loss. Sequential group offsets fitted to training residuals or logits. Fractional gain=(baseline squared error−group model squared error)/baseline squared error; differences compare model-dependent fractional improvement, NOT mutual information, heritability or inherently comparable outcome predictability.

| k | Role | Offset penalty | Features | N | Entry positives | Assessment gain (%) | Entry gain (%) | Entry−assessment (pp) | Conditional sire 95% (pp) | Entry gain conditional sire 95% (%) |
|---|---|---|---|---:|---:|---:|---:|---:|---|---|
| 2 | male | 2 | all | HOLD 2/3 | — | — | — | — | — | — |
| 2 | male | 10 | all | HOLD 2/3 | — | — | — | — | — | — |
| 2 | female | 2 | C | 2870 | 1205 | 3.153 | 7.623 | 4.469 | [0.623, 8.719] | [2.519, 13.341] |
| 2 | female | 2 | CP | 2870 | 1205 | 1.757 | 6.146 | 4.388 | [0.910, 8.050] | [1.731, 11.046] |
| 2 | female | 2 | CQ | 2870 | 1205 | -1.216 | 3.714 | 4.930 | [1.780, 8.492] | [0.314, 7.547] |
| 2 | female | 2 | CPQ | 2870 | 1205 | -0.920 | 3.615 | 4.534 | [1.581, 7.908] | [0.316, 7.353] |
| 2 | female | 2 | CPQ_current | 2870 | 1205 | — | 3.111 | — | — | [0.116, 6.600] |
| 2 | female | 10 | C | 2870 | 1205 | 3.503 | 6.342 | 2.839 | [-0.258, 6.174] | [2.093, 11.029] |
| 2 | female | 10 | CP | 2870 | 1205 | 2.251 | 5.029 | 2.778 | [0.133, 5.694] | [1.357, 8.898] |
| 2 | female | 10 | CQ | 2870 | 1205 | -0.505 | 3.189 | 3.693 | [1.187, 6.428] | [0.588, 6.085] |
| 2 | female | 10 | CPQ | 2870 | 1205 | -0.260 | 3.088 | 3.348 | [1.100, 5.775] | [0.561, 5.886] |
| 2 | female | 10 | CPQ_current | 2870 | 1205 | — | 2.719 | — | — | [0.428, 5.274] |
| 3 | male | 2 | all | HOLD 2/3 | — | — | — | — | — | — |
| 3 | male | 10 | all | HOLD 2/3 | — | — | — | — | — | — |
| 3 | female | 2 | C | 1943 | 943 | 3.940 | 6.346 | 2.406 | [-0.909, 5.708] | [1.963, 10.975] |
| 3 | female | 2 | CP | 1943 | 943 | 0.656 | 4.190 | 3.534 | [0.246, 6.825] | [0.845, 7.699] |
| 3 | female | 2 | CQ | 1943 | 943 | -2.862 | 2.322 | 5.184 | [2.583, 7.977] | [-0.514, 5.238] |
| 3 | female | 2 | CPQ | 1943 | 943 | -1.707 | 2.237 | 3.944 | [0.982, 6.905] | [-0.426, 4.958] |
| 3 | female | 2 | CPQ_current | 1943 | 943 | — | 2.110 | — | — | [-0.441, 4.796] |
| 3 | female | 10 | C | 1943 | 943 | 4.144 | 5.173 | 1.029 | [-1.380, 3.597] | [1.799, 8.730] |
| 3 | female | 10 | CP | 1943 | 943 | 1.368 | 3.525 | 2.157 | [-0.242, 4.517] | [1.042, 6.203] |
| 3 | female | 10 | CQ | 1943 | 943 | -1.666 | 2.230 | 3.896 | [2.074, 5.853] | [0.313, 4.286] |
| 3 | female | 10 | CPQ | 1943 | 943 | -0.752 | 2.137 | 2.889 | [0.788, 4.959] | [0.367, 4.025] |
| 3 | female | 10 | CPQ_current | 1943 | 943 | — | 1.984 | — | — | [0.322, 3.814] |

Primary female k=3, lambda2 (1,943 supported, 943 observed entry positives, 51 source sire groups): CP assessment fractional gain .006564, entry .041901; paired difference .035336 [.002461,.068248] (conditional sire) and [.011050,.059151] (conditional dam). All three cohort differences positive (.028807,.050099,.030057); only 2009 sire interval excludes zero. Entry CP gain conditional sire [.008453,.076993]; assessment CP interval [−.018527,.035526]. With lambda10 the CP contrast remains positive .021572 but sire interval [−.002423,.045169] includes zero. Female k=2 CP contrast .043884 [.009101,.080502] (lambda2) and .027779 [.001326,.056943] (lambda10). No equivalence test or uniform significance claim.

CPQ primary difference .039439 [.009816,.069050], but entry gain itself .022367 [−.004262,.049580] is unresolved under primary sire resampling. CPQ lambda10 positive difference and entry gain intervals. Entry-only CPQ_current includes the target-start assessment and is not a common-information endpoint contrast; primary lambda2 entry gain .021099 [−.004408,.047956], lambda10 .019844 [.003224,.038142]. Baseline C primary difference .024062 [−.009092,.057080] unresolved. Both endpoints show fractional attenuation from C to CP: assessment .032836 and entry .021562; these are separate paired estimates, not a test that attenuation differs. Male all-fold comparison HOLD (2010 supported positives=4, below frozen gate); two valid male folds do not establish a sex difference. Stronger shrinkage, shorter depth and assessment additions are secondary sensitivity lanes; no multiplicity-adjusted claims.

The narrower result is greater incremental fractional squared-error gain from source sire offsets for female observed racing-offspring entry than for later archived assessment after prior own performance, on the same recorded information and same supported individuals, under the frozen primary estimator. This provides a direct cross-endpoint bridge to PR159 and PR157/158 without treating different outcome losses as information quantities. Offset estimator, binary prevalence and outcome noise can affect the scale. No actual breeding participation, causal evaluator behavior, pedigree-specific genetic effect, genetic selection response or measured neutral drift. Source labels, retrospective quote clocks, conditioning on continuing horses, cohort/outcome time overlap, fixed-model cluster intervals and same archive remain limitations. No new provider acquisition, raw export, main merge, permission clearance or submission.
