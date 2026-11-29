# Shared amplification and local divergence separate as information coupling rises

30 November 2026 JST. [Protocol](MARKET_SYNCHRONY_MODES_PROTOCOL_20261130.md) · [complete aggregate](../evidence/market-synchrony-modes-20261130.json) · [successful replay](https://github.com/zuizui0223/keiba/actions/runs/46280144828).

81 cells (3 total feedback levels × 9 sharing allocations × 3 contexts), 128 paired finite-seed replicates per mode per cell, 20,736 paired mode simulations. At fixed total feedback lambda, local alpha=lambda(1−omega), pooled gamma=lambda omega. Common perturbation changes pooled composition; antisymmetric perturbation keeps it fixed. For synchronous reference x, p=softmax(beta theta+common news+lambda log x). The common count tangent has coefficient lambda, antisymmetric tangent lambda(1−omega); the exact uniform-share local step is 1+B/(T+B)*(k−1), with k the relevant coefficient. Uniform critical sharing omega_c=1−1/lambda for lambda>1. This is local, not global stability. Analytic oracle, finite differences (max scaled error 4.411112475288803e-9), conservation, exact full-sharing antisymmetric arrival null and two PR132 256-replicate endpoint bridges passed.

## Finite perturbations, selected fixed lambda=1.5 uniform/no-news context

| Sharing | Common gain | Antisymmetric gain | Antisymmetric local reference |
|---:|---:|---:|---:|
| 0 | 2.621582 | 2.621582 | 3.014101 |
| .2 | 2.670947 | 1.464941 | 1.560372 |
| 1/3 | 2.698315 | .952881 | 1.000000 |
| .5 | 2.721680 | .548364 | .569399 |
| 2/3 | 2.727051 | .316797 | .321604 |
| .8 | 2.733350 | .194946 | .202404 |
| 1 | 2.714917 | .100000 | .100000 |

At 1/3 the finite antisymmetric MC95 [.903596,1.002165] is unresolved, consistent with the local neutral boundary; not an exact estimated finite critical value. At .5 common MC95 [2.579035,2.864324], anti [.522492,.574236]. Stronger sharing separates common amplification from differential attenuation. Full sharing implies identical paired counterfactual new arrivals after antisymmetric seed swap, not exact equality between two independent groups.

## Context and nonlinear limits

At lambda=3, omega=.5, finite anti gains in uniform/heterogeneous/shared-news contexts: 1.337817 [1.092259,1.583376], .191064 [.183081,.199048], .433716 [.322686,.544745]. Same local coefficient alpha=1.5, very different finite behavior. Common gains 8.511084, 1.804077, 3.338110, with positive MC95 above 1 in all three. At omega=.2 uniform anti 6.243579, heterogeneous .494482, shared-news 2.136816; no universal sharing threshold outside uniform local reference. Heterogeneous lambda=3, omega=0 common finite gain 2.197144 versus deterministic local .303100; finite seeds and stochastic excursions can access different attraction regimes. This is a discrepancy, not evidence for a specific basin or phase transition. Uniform lambda=3 local common gain 69.929766 greatly exceeds feasible finite contrast gain; do not extrapolate tangent amplitude. Same-top statistic uses first index for ties.

At uniform lambda=3, anti-world pooled HHI rises .372908→.561440 from omega0 to1, while between-group TV falls .875864→.029497. This is descriptive paired-world averaging, not a causal real-market synchronization claim; the common and antisymmetric seed scenarios are separate. Across all contexts/lambda, full-sharing anti gain is .1 (mechanical remaining 80/800 initial weight), new-flow effect exactly zero, while TV stays positive. Thus full sharing removes the local seed's behavioral effect without forcing exact finite-sample equality.

No observed external dataset or actual participant response, no empirical thresholds, no real market calibration, forecasts, or wagering. All settings are fixed synthetic scenarios. Conditional MC intervals reflect model replication uncertainty only. Main and frozen ledgers unchanged. Next test a network of multiple groups, separating graph eigenmodes and local vs pooled feedback, or prioritize an actual randomized information-display experiment. Do not treat differently defined ticket pools as identical menus.

Full replay 14286 numeric values, maximum absolute discrepancy 4.204785167719771e-10. Artifact 15317468202, sha256:1d2a01c1d171f03d7beecdc62256dbeb3ccd3081771da0981bb5b79579d64e4e; metadata/upload log agree, ZIP bytes not independently extracted.
