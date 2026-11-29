# Information network eigenmodes govern community divergence even under full sharing

30 November 2026 JST. [Protocol](MARKET_NETWORK_EIGENMODES_PROTOCOL_20261130.md) · [committed compact summary](../evidence/market-network-eigenmodes-summary-20261130.json) · [successful replay](https://github.com/zuizui0223/keiba/actions/runs/46281020139).

240 fixed cells (4 weighted networks × 2 total feedback coefficients × 5 sharing weights × 3 representative eigenmodes × 2 contexts), 64 paired finite perturbations per cell, 15,360 pairs. Equal group capacities, identical choice menus, symmetric nonnegative row-stochastic W. For synchronous reference x, each network eigenvector v with Wv=mu*v has effective feedback k=lambda*(1−omega+omega*mu). Exact uniform no-news share tangent step = 1+B/(T+B)*(k−1). Common mode mu=1 always k=lambda. For lambda>1, mu<1, local differential stability boundary omega_c=(1−1/lambda)/(1−mu); if lambda*mu>1, no omega in [0,1] removes local amplification of that mode; equality neutral. This is a linear local threshold, not global synchrony. The four W have different diagonal weights, so omega=1 means only W-weighted information, not equal off-diagonal exposure. The model compares matrices rather than graph shape alone. Only representative modes simulated. All eigenpair, conservation, exact uniform oracle and 432 finite-difference checks passed (maximum scaled discrepancy 5.720308422985954e-9); two original PR132 bridge conditions with 256 paired replications reproduced all 48 numerical summaries.

## Uniform ability, total feedback 1.5, representative non-common slow mode

| omega | Pooled | Modular | Ring | Hub |
|---:|---:|---:|---:|---:|
| 0 | 2.812467 | 2.812467 | 2.858854 | 2.650456 |
| 1/3 | 1.039583 | 2.416634 | 1.065430 | 2.020898 |
| .5 | .592480 | 2.210579 | .598047 | 1.682617 |
| 2/3 | .326921 | 2.000065 | .315951 | 1.426758 |
| 1 | .100000 | 1.620638 | .100000 | 1.017188 |

Full sharing at lambda=1.5: modular between-block mu=.8, k=1.2, finite gain 1.620638 [1.531705,1.709571]; within-block alternating mu=0, exactly .1 mechanical seed dilution and zero new-flow effect. Hub leaf contrast mu=2/3, k=1, gain 1.017188 [.931617,1.102758] unresolved. Pooled and ring zero modes have exact paired arrival invariance at omega1; ring alternating mu=-1 gain .001921 [-.002776,.006617]. These are focal signed projections, not necessarily suppression of the entire perturbation.

## Strong feedback and context dependence

At lambda=3, omega=1, uniform modular between-block gain 9.142350 [8.617009,9.667691], hub leaf contrast 4.350456 [3.716195,4.984716], pooled/ring zero modes .1. Within the same modular matrix, within-block mode exactly .1; between-block amplification and within-block attenuation coexist. Under heterogeneous/shared-news context, lambda1.5 omega1 modular between-block gain .743359 [.621002,.865717] despite uniform k=1.2; lambda3 omega1 modular between-block gain 2.281641 [1.450913,3.112368], hub leaf gain 1.005273 [.551338,1.459209] unresolved. No universal critical sharing level.

Across uniform 120 cells: 80 amplify, 35 attenuate, 5 unresolved; 109 cells with nonneutral analytic direction and conclusive finite direction, all 109 agree. Shared-news 120: 62 amplify, 46 attenuate, 12 unresolved; comparison to uniform benchmark 91/97 agree (6 disagreements). The uniform benchmark is not a valid stability threshold in heterogeneous shared-news settings.

## Off-mode transfer

Under uniform lambda3 omega1 ring alternating mode, terminal projection .003060 but mean off-mode residual norm normalized by original mode amplitude 2.293705. Strong finite stochastic perturbations can redirect into other network directions, so decay of the initially perturbed projection is not global erasure of its consequences. These are separate statistics averaged over paired simulations; residual norm includes stochastic and nonlinear effects, not proof of a particular transfer mechanism. Next freeze full mode-to-mode response matrix with matched initial amplitudes and local/finite comparisons, test whether cross-mode leakage is reproducible or seed-specific, distinguish common amplification from redistribution among differential modes. No actual field experiment or causal inference. For real evaluation networks require measured W, same menus, equal/adjusted capacities, documented information displays, and randomized intervention. No market calibration, actual price predictions, or wagering. Main and frozen ledgers unchanged.

Replay: 3036 committed compact numerical fields, maximum absolute discrepancy 2.220446049250313e-15; full aggregate in artifact 15317637729, sha256:381b96e2c58490b0719c2ba80addf870f5a6dd6c9ac541f86d238b04b87d091d. ZIP bytes not independently extracted; no independent full-original aggregate comparison.
