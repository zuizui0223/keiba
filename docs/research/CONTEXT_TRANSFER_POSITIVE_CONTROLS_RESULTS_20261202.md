# Positive-control calibration of individual context transfer
2026-12-02 JST. [Frozen protocol](CONTEXT_TRANSFER_POSITIVE_CONTROLS_PROTOCOL_20261202.md); [parity diagnostic](CONTEXT_POSITIVE_CONTROLS_EXECUTION_AUDIT_20261202.md); [successful rerun](https://github.com/zuizui0223/keiba/actions/runs/46821136316); [receipt](../evidence/context-positive-controls-20261202.json).
The initial run stopped on PR154 course parity. Rerun at identical numeric tolerance, feature/penalty/support definitions and signal grid, with diagnostic logging only, passed all original gates. The first failure's underlying cause is not established (no field-level mismatch logged in that run). No empirical effect was revised. PR148/153 and primary 2020 PR154 parity, synthetic indexing/normalization and paired-sign identity passed.

| Axis | Imposed signal | Mean Q | Range of Q | Absolute gain positive at .0025 | Relative gain positive at .0025 | Relative gain positive at .01 | Relative crossing amplitude (100 × log RMS) |
|---|---|---:|---|---:|---:|---:|---|
| course | stable | 0.199965 | [0.193110, 0.205391] | 8/8 | 8/8 | 8/8 | [0.1309, 0.1350] |
| course | renewed | -0.028095 | [-0.033486, -0.022694] | 0/8 | 0/8 | 0/8 | none |
| weather | stable | 0.259112 | [0.253199, 0.263331] | 8/8 | 8/8 | 8/8 | [0.1206, 0.1230] |
| weather | renewed | -0.033738 | [-0.046531, -0.024329] | 0/8 | 0/8 | 0/8 | none |
| going | stable | 0.202117 | [0.198871, 0.206643] | 8/8 | 8/8 | 8/8 | [0.1107, 0.1128] |
| going | renewed | -0.049636 | [-0.054116, -0.043693] | 0/8 | 0/8 | 0/8 | none |
| rider | stable | 0.179913 | [0.177137, 0.182188] | 8/8 | 8/8 | 8/8 | [0.1834, 0.1860] |
| rider | renewed | -0.032672 | [-0.040027, -0.025424] | 0/8 | 0/8 | 0/8 | none |

Q is the horse-equal signal-only squared-error gain for a unit training-RMS imposed relative-speed signal; paired +/- perturbation gain is G(a)=G(0)+a²Q for both absolute and relative targets. Stable Q positive in all 32 draws, renewed Q negative in all 32. All stable sign-paired gains positive at .0025 (8/8 per axis for each target); no renewed gains positive even at .01. The ranges are eight chosen synthetic realizations, not confidence intervals, a statistical power estimate or a biological upper bound. Observed held-out RMS gains remain adverse in PR154. This calibrates detection of a stable additive signal by the fixed estimator on the actual exposure structure, not all forms of compatibility. It cannot establish whether actual individual responses are weak or time-varying; renewed signals are an illustrative contrast, not a fitted mechanism. Synthetic target changes are not coherent counterfactual race fields; other-finisher median held fixed by construction. No genetic neutrality, race forecasting, causal interpretation or raw export.

Paper placement: include calibration with adverse transfer in Fig. 2; no claim that real responses decay, and no conclusion of absence of compatibility.
