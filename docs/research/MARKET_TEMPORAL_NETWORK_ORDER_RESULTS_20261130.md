# Temporal network order changes collective evaluation despite equal integrated sharing

30 November 2026 JST. [Protocol](MARKET_TEMPORAL_NETWORK_ORDER_PROTOCOL_20261130.md) · [compact results](../evidence/market-temporal-network-order-summary-20261130.json) · [replay](https://github.com/zuizui0223/keiba/actions/runs/46393356303).

160 fixed cells, 128 matched mirrored seed pairs each, 20,480 stochastic and 20,480 deterministic conditional expected-flow pairs. Two network pairs pooled/modular (commuting), modular/hub (noncommuting), 30 batches of each in AB, BA, alternating AB/BA; constant mean matrix has identical integrated weights. Equal weighted network integral is NOT equal realized information exposure. Same 4 groups, 8 alternatives, full network feedback, lambda1.5/3, uniform or heterogeneous/shared AR1 news, fixed RMS1 modular basis and focal amplitude d3. Shared shocks across schedules. No new real data. At synchronous reference the uniform focal share tangent is J_t=(1−eta_t)I+eta_t lambda W_t with eta_t=B/(T+B). Its ordered product differs both through stock-time weights and matrix noncommutativity. A constant eta at midpoint is a diagnostic, not a real count update. No additive attribution to nonlinear outcomes. 960 matrix oracle checks, 1920 finite differences, 208 previous PR135 numeric fields replayed.

## Uniform ability, lambda=3, initial between-community mode

| Schedule | Pooled/modular finite gain | Modular/hub finite gain | Pooled/modular tangent gain |
|---|---:|---:|---:|
| AB | .112533 | 6.291764 | .411536 |
| BA | 3.856104 | 3.322249 | 4.968112 |
| alternating AB | .600277 | 4.070785 | 1.329369 |
| alternating BA | .742415 | 3.577995 | 1.537992 |
| constant mean | .770003 | 4.141243 | 1.560372 |

Pooled/modular AB−BA gain difference −3.743571 [−3.931447,−3.555695], matched conditional MC95. Same direction at lambda1.5 uniform (−.560791) and both heterogeneous/shared-news strengths (−.322900, −1.017627). Under lambda3 uniform, deterministic finite AB−BA −4.330695 and tangent −4.556576, not numerically identical to stochastic response. Alternation/mean comparisons are scenario results, not universal order inequalities. No inferred field threshold.

## Exact linear diagnostic (terminal Frobenius difference of block orders)

| Network pair | lambda | Norm of commutator | Dynamic eta | Fixed eta |
|---|---:|---:|---:|---:|
| pooled/modular | 1.5 | 0 | .557988 | ~0 |
| pooled/modular | 3 | 0 | 4.556576 | ~0 |
| modular/hub | 1.5 | .533333 | .687889 | .341027 |
| modular/hub | 3 | .533333 | 8.748150 | 3.390326 |

Commuting networks can exhibit time-order effects under varying accumulation weights. Noncommuting networks show order effects even when eta is held constant. For uniform lambda3 modular/hub, same between-community initial mode: AB−BA finite target +2.969515 [2.630338,3.308692]; two other differential coefficients −1.245589 and −1.202262, both intervals below zero. These signs match local off-mode responses −3.614200 each, but deterministic finite target difference −.241588 contradicts stochastic mean +2.969515 and local +4.282260; do not generalize a monotone or purely deterministic rule. Common directional tangent invariant; nonlinear and finite stochastic effects distinct. Shared-news lambda3 modular/hub target +.943815 [.695214,1.192416]. All 128 matched contrasts saved; exploratory MC intervals, no multiplicity or population inference.

Previous PR135 replay log also confirmed 3,516 compact numerical fields, max discrepancy 4.196643e−14, at run 46313931096; no change to that branch. Current replay 6396 numeric fields, max discrepancy 9.414695689713426e-10; full aggregate artifact 15365262678, sha256:eab5b6c3c0729755061c9263a8a5dc045068a3d0729fdb45c0bd17c8c86e171b. ZIP bytes not independently extracted. No actual market validation, real displays, wagers or predictions. Main and frozen ledgers unchanged. Next separate information order from timing by intervening at equal accumulated stock, and investigate whether order effects hold with independent empirical information-release records rather than further subdividing the same synthetic scenarios.
