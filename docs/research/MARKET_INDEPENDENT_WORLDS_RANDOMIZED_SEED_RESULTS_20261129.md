# Common information cancels in matched allocation, local news does not

29 November 2026 JST. [Protocol](MARKET_INDEPENDENT_WORLDS_RANDOMIZED_SEED_PROTOCOL_20261129.md) · [full aggregate](../evidence/market-independent-worlds-randomized-seed-20261129.json) · [successful replay](https://github.com/zuizui0223/keiba/actions/runs/46275565100).

Two synthetic groups with identical menus, common external AR1 information, common pooled popularity coefficient gamma, local stock coefficient alpha and independent local AR1 news sigma. Sixteen cells × 256 paired seed-swap replicates, plus 512 independent null calibration trajectories at each gamma. Conditional hypergeometric score U and variance V; exact cross-group relative-log-odds cancellation error 1.0658141036401503e-14. Under no local utility difference, group allocation conditional on pooled counts is hypergeometric. The self-normalized aggregate score is not assumed standard normal. Zero-variance trajectories retained as unresolved; first execution stopped on that support gate before full output, repaired as documented before final calculation. Conditional score limits calibrated on resolved null runs.

| gamma | alpha | sigma | Mean score (resolved) | Positive detection / 256 | Negative detection / 256 | Post-batch10 unresolved | First batch randomized flow effect | End randomized flow effect [MC95] |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | -1 | 0 | -2.685990 | 0 | 199 | 0 | -0.112874 | -0.010128 [-0.010248,-0.010008] |
| 0 | 0 | 0 | -0.199284 | 6 | 5 | 0 | 0.000000 | 0.000000 [0.000000,0.000000] |
| 0 | 0.5 | 0 | 2.091718 | 141 | 0 | 0 | 0.049154 | 0.020921 [0.019985,0.021858] |
| 0 | 1.5 | 0 | 10.997231 | 252 | 0 | 0 | 0.145589 | 0.103863 [0.091419,0.116307] |
| 0 | -1 | 0.8 | 2.238393 | 153 | 0 | 0 | -0.103271 | -0.009976 [-0.010100,-0.009852] |
| 0 | 0 | 0.8 | 5.649441 | 243 | 0 | 0 | 0.000000 | 0.000000 [0.000000,0.000000] |
| 0 | 0.5 | 0.8 | 8.645280 | 254 | 0 | 0 | 0.046956 | 0.018837 [0.018006,0.019667] |
| 0 | 1.5 | 0.8 | 17.614470 | 255 | 0 | 0 | 0.141113 | 0.101640 [0.092082,0.111198] |
| 1.5 | -1 | 0 | -2.481331 | 0 | 174 | 0 | -0.112874 | -0.009836 [-0.009996,-0.009676] |
| 1.5 | 0 | 0 | -0.155344 | 5 | 8 | 0 | 0.000000 | 0.000000 [0.000000,0.000000] |
| 1.5 | 0.5 | 0 | 1.186287 | 67 | 0 | 0 | 0.049154 | 0.007658 [0.006618,0.008698] |
| 1.5 | 1.5 | 0 | 4.735355 | 196 | 0 | 58 | 0.145589 | 0.032924 [0.024941,0.040907] |
| 1.5 | -1 | 0.8 | 2.074806 | 141 | 1 | 0 | -0.103271 | -0.009995 [-0.010176,-0.009814] |
| 1.5 | 0 | 0.8 | 4.151865 | 207 | 0 | 0 | 0.000000 | 0.000000 [0.000000,0.000000] |
| 1.5 | 0.5 | 0.8 | 5.377504 | 207 | 0 | 0 | 0.046956 | 0.009216 [0.007915,0.010518] |
| 1.5 | 1.5 | 0.8 | 9.584782 | 211 | 0 | 27 | 0.141113 | 0.053712 [0.042173,0.065252] |

With gamma=0, alpha=0, local news alone yields 243/256 positive score detections although the randomized initial-seed effect on new arrivals is identically zero. Negative alpha=-1 with local news yields 153/256 apparent positive detections but randomized seed response remains negative. With no local news and gamma=0, positive alpha=.5 and 1.5 are detected in 141 and 252 of 256, respectively. Strong pooled feedback can concentrate arrivals on one option, erasing comparison support; gamma=1.5, alpha=1.5, sigma=0 has 58/256 unresolved post-batch10 scores. In this same condition positive end flow effect .032924 remains smaller than .103863 without pooled feedback. All alpha=0 paired trajectories show exact new-flow invariance even with common pooled feedback and local news; their terminal stock contrasts retain a mechanical .01 seed contribution, not a behavioral effect. Seed-swap estimate is a paired synthetic intervention, not a randomized field experiment; conditional MC95 and Wilson95 describe model replication uncertainty, not empirical inference. No independent observed group-specific displays, participant data or race data were obtained. Different ticket pools do not automatically meet matched choice-menu or shared-information assumptions. Real validation requires an independently randomized display or observed externally timed group-specific information with defensible common opportunity and interference structure. Do not infer real social learning, forecasts or wagering. Main and frozen ledgers unchanged.

Full replay: 1396 numerical values, maximum discrepancy 7.105427357601002e-15. Artifact 15316410004, sha256:1401e556d4d7b998f9b2ad8abc1027e032435024bbac90221bb43d1e70a5e1cb; ZIP not independently extracted.
