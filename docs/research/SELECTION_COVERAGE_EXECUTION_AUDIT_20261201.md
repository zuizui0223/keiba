# PR146 execution-only solver correction (2026-12-01)

Run 46619554007 (job 142545393089) passed synthetic tests, source acquisition and PR143/145 replay guards, then stopped with HOLD_SPEED_RIDGE in the pooled reference fit. No new trait association result or artifact was emitted. The trace does not distinguish iteration limit from residual failure.

Replace the fixed preconditioned conjugate-gradient solve with sparse direct solution of the identical normal equations (X'X + diag(p)) c = X'(y - mean(y)). Keep all features, penalties, training folds, support, mean centering, residual guard <=1e-6, candidate cohorts, permutations, and endpoints unchanged. Add small dense-reference solver equivalence check. No effect-dependent changes or threshold relaxation. The original failure is retained as a reproducibility record, not a biological result. If the corrected fit fails, the speed lane remains HOLD; do not interpret that as an absence of association.

No raw data, main merge, or forecast.
