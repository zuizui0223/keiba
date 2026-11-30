# Matched stock separates present state from a history-derived memory trace

30 November 2026 JST. [Protocol](MARKET_EQUAL_STOCK_HISTORY_PROTOCOL_20261130.md) · [compact aggregate](../evidence/market-equal-stock-history-summary-20261130.json) · [replay](https://github.com/zuizui0223/keiba/actions/runs/46438730498).

Eight prior history conditions, two reversed schedules, 128 matched replicates; exact PR136 terminal projection parity on 192 numbers. Equal stock 800 per group, different full count states. Twenty subsequent batches with identical current network, common news and random streams. Common five-batch focal signal compared with no signal; cross current count state and history-derived trace in four cells. Twenty-four model conditions, 3,072 history-condition/specification replicates; 24,576 exact decomposition checks and 2,048 exact trace-swap trajectory nulls at weight zero. All 12,288 first expected common pulse responses nonnegative. At weight zero past order matters only through present count state and specified external path. With trace activated at cut, full Markov state includes trace; no effect beyond complete state is claimed.

Trace is an imposed passive exponential average of network-visible shares (rho .5 or .9), not a measured memory or estimated coefficient. It was not used in the prehistory choice model. Hybrid states/traces may not be naturally attainable. All results conditional on the imposed model; no genuine independent event data.

## Common focal signed response difference AB-history minus BA-history
Values below are percentage points (100 times signed share gap); state and trace are averaged swap-order contributions, exact sum equals total. Conditional MC95 in archive, no population inference.

| Network pair | Context | lambda | memory weight | rho | First expected total | State | Trace | 20-batch total | State | Trace |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| pooled_modular | uniform | 1.5 | 0 | 0.9 | -0.674 | -0.674 | 0.000 | -0.279 | -0.279 | 0.000 |
| pooled_modular | uniform | 1.5 | 0.5 | 0.5 | -0.688 | -0.338 | -0.351 | -0.308 | -0.211 | -0.097 |
| pooled_modular | uniform | 1.5 | 0.5 | 0.9 | -0.664 | -0.339 | -0.325 | -0.248 | -0.067 | -0.181 |
| pooled_modular | uniform | 3 | 0 | 0.9 | -11.734 | -11.734 | 0.000 | -4.801 | -4.801 | 0.000 |
| pooled_modular | uniform | 3 | 0.5 | 0.5 | -12.590 | -6.410 | -6.180 | -4.845 | -4.311 | -0.533 |
| pooled_modular | uniform | 3 | 0.5 | 0.9 | -13.168 | -7.377 | -5.791 | -4.788 | -3.676 | -1.112 |
| pooled_modular | shared_news | 1.5 | 0 | 0.9 | -0.060 | -0.060 | 0.000 | -0.060 | -0.060 | 0.000 |
| pooled_modular | shared_news | 1.5 | 0.5 | 0.5 | -0.059 | -0.030 | -0.030 | -0.014 | 0.004 | -0.018 |
| pooled_modular | shared_news | 1.5 | 0.5 | 0.9 | -0.062 | -0.031 | -0.031 | -0.090 | -0.048 | -0.043 |
| pooled_modular | shared_news | 3 | 0 | 0.9 | -1.547 | -1.547 | 0.000 | -0.617 | -0.617 | 0.000 |
| pooled_modular | shared_news | 3 | 0.5 | 0.5 | -1.638 | -0.822 | -0.816 | -0.625 | -0.534 | -0.091 |
| pooled_modular | shared_news | 3 | 0.5 | 0.9 | -1.705 | -0.918 | -0.787 | -0.560 | -0.385 | -0.175 |
| modular_hub | uniform | 1.5 | 0 | 0.9 | 0.442 | 0.442 | 0.000 | 0.212 | 0.212 | 0.000 |
| modular_hub | uniform | 1.5 | 0.5 | 0.5 | 0.452 | 0.221 | 0.231 | 0.285 | 0.238 | 0.047 |
| modular_hub | uniform | 1.5 | 0.5 | 0.9 | 0.429 | 0.223 | 0.206 | 0.127 | 0.067 | 0.060 |
| modular_hub | uniform | 3 | 0 | 0.9 | 3.566 | 3.566 | 0.000 | 1.191 | 1.191 | 0.000 |
| modular_hub | uniform | 3 | 0.5 | 0.5 | 3.574 | 1.381 | 2.192 | 1.135 | 0.913 | 0.222 |
| modular_hub | uniform | 3 | 0.5 | 0.9 | 3.534 | 1.616 | 1.918 | 1.092 | 0.709 | 0.383 |
| modular_hub | shared_news | 1.5 | 0 | 0.9 | 0.053 | 0.053 | 0.000 | 0.002 | 0.002 | 0.000 |
| modular_hub | shared_news | 1.5 | 0.5 | 0.5 | 0.053 | 0.026 | 0.027 | -0.058 | -0.052 | -0.006 |
| modular_hub | shared_news | 1.5 | 0.5 | 0.9 | 0.054 | 0.027 | 0.027 | 0.009 | 0.033 | -0.024 |
| modular_hub | shared_news | 3 | 0 | 0.9 | 0.628 | 0.628 | 0.000 | 0.175 | 0.175 | 0.000 |
| modular_hub | shared_news | 3 | 0.5 | 0.5 | 0.728 | 0.327 | 0.401 | 0.181 | 0.180 | 0.002 |
| modular_hub | shared_news | 3 | 0.5 | 0.9 | 0.721 | 0.347 | 0.373 | 0.200 | 0.169 | 0.031 |

Active-trace signed mean MC95 classification counts (16 cells, descriptive, not multiplicity-adjusted): {"expected_first":{"common":{"positive":8,"negative":8,"unresolved":0},"between":{"positive":2,"negative":0,"unresolved":14}},"flow_1":{"common":{"positive":3,"negative":5,"unresolved":8},"between":{"positive":2,"negative":0,"unresolved":14}},"flow_5":{"common":{"positive":2,"negative":6,"unresolved":8},"between":{"positive":1,"negative":0,"unresolved":15}},"flow_20":{"common":{"positive":2,"negative":5,"unresolved":9},"between":{"positive":1,"negative":0,"unresolved":15}}}. For pooled/modular uniform lambda3 rho.9, the first expected trace contribution −.057909 [−.065906,−.049911], versus −.011125 [−.014152,−.008098] in realized 20-batch averaged new flow; these are different endpoints (pulse only first five batches), not a directly estimated decay curve. For modular/hub uniform lambda3 rho.9, the corresponding trace terms +.019178 [.014071,.024286] and +.003829 [.001951,.005707]. Opposing signs depend on network pair. Mean response differences are not participant-level estimates; absolute/RMS paired path differences depend on coupling. No general causal memory effect or empirical learning rate. Next prioritize actual independent externally timed information or controlled displays, or test a real ecological choice system with observed state and memory manipulation rather than more synthetic parameter subdivisions. Main and frozen ledgers unchanged.

Replay 9812 compact numerical fields, max absolute discrepancy 2.7755575615628914e-17. Full aggregate artifact 15388217404, sha256:ab1f37cef7e15287fc79105772b1809216ace01a9a28ebf376eb469f1140b8a2; metadata/upload digest match, ZIP bytes not independently extracted.
