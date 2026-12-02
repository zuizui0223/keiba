# Individual-by-context transfer for absolute and relative log speed

2026-12-02 JST. [Protocol](CONTEXT_SPEED_TRANSFER_PROTOCOL_20261202.md), [successful run](https://github.com/zuizui0223/keiba/actions/runs/46818297980), [aggregate receipt](../evidence/context-speed-transfer-20261202.json). PR148 and PR153 source/join/going/weather/course summary parity passed. 488255 matched classified starts. Dense-equivalence and additive loss synthetic oracles passed. All solver residual gates passed.

| Held-out year | Added terms | Horses | Starts | Absolute gain | Other-field gain | Relative gain | Cross gain | Absolute conditional horse 95% | Relative conditional horse 95% |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 2018 | population_rider | 2337 | 5862 | -1.016326 | -0.350728 | -0.343350 | -0.322248 | [-2.596540, 0.625117] | [-1.415485, 0.905268] |
| 2018 | course | 3655 | 12080 | -0.129433 | 0.039275 | -0.331982 | 0.163274 | [-0.555770, 0.335175] | [-0.643670, 0.003092] |
| 2018 | weather | 4152 | 18138 | -0.433969 | -0.350382 | -0.310637 | 0.227051 | [-0.772914, -0.091973] | [-0.577573, -0.051652] |
| 2018 | going | 3839 | 16525 | -0.287131 | -0.169946 | -0.145364 | 0.028179 | [-0.628193, 0.061626] | [-0.428339, 0.137745] |
| 2018 | rider | 2337 | 5862 | -1.086598 | -0.245701 | -0.630426 | -0.210471 | [-1.641905, -0.465503] | [-1.098438, -0.153500] |
| 2019 | population_rider | 2294 | 5727 | -0.074191 | -0.379437 | 0.842464 | -0.537217 | [-1.549633, 1.340792] | [-0.211721, 1.888099] |
| 2019 | course | 3522 | 11516 | -0.402345 | -0.089551 | -0.503913 | 0.191119 | [-0.806704, -0.060976] | [-0.766361, -0.228244] |
| 2019 | weather | 3996 | 16645 | -0.182861 | -0.289763 | -0.433450 | 0.540351 | [-0.508413, 0.147806] | [-0.670758, -0.213591] |
| 2019 | going | 3836 | 16143 | -0.030929 | -0.289050 | -0.321858 | 0.579979 | [-0.344216, 0.309667] | [-0.579818, -0.038516] |
| 2019 | rider | 2294 | 5727 | -0.610942 | -0.317203 | -0.964836 | 0.671097 | [-1.106131, -0.104721] | [-1.381711, -0.576314] |
| 2020 | population_rider | 2260 | 5657 | -1.080280 | -0.518923 | 0.709376 | -1.270733 | [-2.733413, 0.644825] | [-0.506144, 1.950929] |
| 2020 | course | 3543 | 11413 | -0.627608 | -0.317263 | -0.351963 | 0.041618 | [-1.087284, -0.168319] | [-0.691685, -0.037074] |
| 2020 | weather | 4107 | 16930 | -0.168501 | -0.266214 | -0.383071 | 0.480784 | [-0.583272, 0.257109] | [-0.677932, -0.116571] |
| 2020 | going | 3842 | 15120 | -0.373180 | -0.114113 | -0.253238 | -0.005829 | [-0.765506, 0.011920] | [-0.558434, 0.047192] |
| 2020 | rider | 2260 | 5657 | -0.590759 | -0.455807 | -0.612558 | 0.477606 | [-1.187036, -0.014708] | [-1.031334, -0.167731] |

Gains = baseline MSE - alternative MSE, times 1e6; all four components on identical supported rows with horse-equal weights. Absolute gain equals sum of other-field, relative and cross gains. Conditional intervals omit refitting/crossed dependence; unadjusted exploratory comparisons. Day and race-weighted sensitivity retained in receipt. No common-support comparisons across different axes.

All 12 horse×axis additions worsen both absolute and relative point MSE under horse-equal weights, across three held-out years. Some conditional intervals include zero and a few race-equal gains have different signs; not proof of universal adverse effect or absence of interaction. 2020 horse×rider: absolute gain -0.590759e-6; relative -0.612558e-6; relative conditional horse/day ranges entirely negative. Population rider terms versus no-rider baseline show mixed relative gains (2018 -.343350, 2019 +.842464, 2020 +.709376 times 1e-6), absolute point gains negative all three years; absolute/relative conditional horse intervals all include zero. No causal rider effect or compatibility estimate. 
PR153's matched mean going switches are compatible with these results: a repeatable shared field response need not entail a portable individual-specific deviation. PR144 rank transfer adverse under a distinct fixed estimator. Retain nonrandom bookings, selection into races, class/field composition, aging, finite training support, choice of penalties and time separation as limitations. Residuals are not neutral genetic variation. 

## Decision
Before attributing limited transfer to biological contingency, calibrate whether the identical design could detect a known stable horse×context signal on its actual training/test exposures. A synthetic signal injection with exact linear-estimator identity, fixed scale grid, independent balanced sign draws and support strata can distinguish lack of power from estimator mismatch, without tuning on test outcomes. Separate recent/older observations and depth; do not use a positive control to claim absence of real interactions. No actual forecasts, raw export or main merge.
