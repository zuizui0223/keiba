# PR152 execution-only solver repair (2026-12-02)

Run 46815405632 (job 143235659178) passed synthetic tests and acquisition; stopped at HOLD_BASELINE_SOLVER in the first all-candidate transfer call. The trace did not identify whether the optimizer success flag or gradient tolerance failed. No new transfer estimate or artifact emitted.

Keep the identical Bernoulli logistic ridge objective, feature transformations, intercept, slope penalty, cohorts, label support, group offsets and outcomes. If L-BFGS-B does not satisfy the original convergence gate, refine the same small convex objective with damped dense Newton iterations and exact Hessian. Preserve max absolute gradient <=1e-4, require finite coefficients and record solver/gradient/iterations. Add a rare-event, correlated-feature synthetic test. No effect-dependent threshold or feature changes. This is not an empirical null finding. No main merge.
