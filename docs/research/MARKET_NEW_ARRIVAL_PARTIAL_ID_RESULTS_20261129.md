# Conditional identification of new-arrival support when cumulative stock is unknown

29 November 2026 JST. [Protocol](MARKET_NEW_ARRIVAL_PARTIAL_ID_PROTOCOL_20261129.md) · [successful run](https://github.com/zuizui0223/keiba/actions/runs/46265229274) · [aggregate receipt](../evidence/market-new-arrival-partial-id-20261129.json).

Seven archived prestart intervals (six races, one date), 94 runner-intervals and 614 dependent pair-intervals. Source bytes pinned; original PR126 aggregate and 82 numeric PR127 values reproduced. For p and q earlier and later cumulative share, g>1 total stock ratio, new-arrival share a=(gq-p)/(g-1). With h=1/(g-1), X=hp, Y=(1+h)q, all box/simplex/monotonicity restrictions are linear, a=Y-X. h=0 includes the g→infinity closure. Charnes–Cooper scaling yields signed within-pair flow balance bounds on positive pair-flow domain. HiGHS primal witnesses and synthetic exact oracles pass; 7758 optimization calls on archive across the two measurement models, excluding synthetic oracle calls. No per-horse results published.

| Measurement model | Individual direction resolved | Pair attention direction resolved | Signed relative pair direction resolved | Incoming signed rank resolved |
|---|---:|---:|---:|---:|
| floor | 80/94 | 490/614 | 531/614 | 482/614 |
| widened | 76/94 | 411/614 | 462/614 | 441/614 |

Directions compare incoming composition with BOTH cumulative stocks, not a race outcome, participant-level preference or causal estimate. Signed pair relative direction refers to fixed arbitrary roster numbering. If the earlier and later relative balances differ, pair flow is positive and the incoming balance is beyond the later balance in the same signed direction (weighted-average identity). No upper stock ratio is identified.

| Measurement model | Robust same stock order | Possible opposite new-arrival order | Opposed attention vs oriented signed balance | Zero pair flow feasible in closure |
|---|---:|---:|---:|---:|
| floor | 592 | 130 | 161 | 0 |
| widened | 590 | 169 | 106 | 1 |

The 130 (floor) and 169 (widened) possible reversals are existential feasible marginal bounds, not observed reversals or probabilities; wider uncertainty expands feasible reversal possibilities. No forced opposite incoming order when both stocks maintain the same robust order, since arbitrarily high growth makes incoming shares approach the later shares. Opposed attention and signed relative-change directions (161/106) are a different quantity from PR126 absolute aggregate-gap and relative-gap nonalignment. No absolute polarization claim for a signed balance that may cross zero.

| Measurement model | Later individual interval mean width | Incoming individual mean width | Later pair signed balance mean width | Incoming pair signed balance mean width |
|---|---:|---:|---:|---:|
| floor | 0.001122 | 0.040256 | 0.006448 | 0.360334 |
| widened | 0.002261 | 0.054209 | 0.012948 | 0.475226 |

Thus many directional contrasts remain conditionally identified even though levels are weakly identified. Signed pair balance ranges from -1 to 1; widths are averages of separate marginal feasible intervals, not uncertainty estimates or joint compositions. A single pair may have zero flow under widened closure; signed conditional balance is solved over positive pair-flow states only. Both quote boxes are conditional on ordinary .8 payout formula, assumed .1 truncation (widened adds .05 on both sides), constant complete roster, no refunds/cancellations/revisions/exceptional payouts or negative accumulated stock. These assumptions are not independently verified for intermediate quotes. Continuous closure is not integer ticket reconstruction. Same one-day archive, no actual total counts, published news times, causal social effects, race result predictions, or wagering advice. The next distinct empirical step is authorized time-series O1/0B41 and timed WH collection; if unavailable, report identification limits rather than repeating artificial grids. Main and frozen score ledgers unchanged.

Artifact 15311930903, sha256:4ce38fe31e76e955c5d8e961b90454d00000a74cabc45f6c400569ee5e8c5975; metadata and upload-log digest agree. ZIP not independently extracted.
