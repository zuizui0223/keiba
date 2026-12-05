# Information substitution and persistent lineage association: cross-endpoint evidence map
2026-12-02 JST. Working supplementary synthesis, not a new empirical fit. PR159 first stopped on a categorical missing-label conversion; repair-only rerun succeeded, all parity gates passed. Female primary same later-target prior-performance attenuation .028813 [.005773,.054250]; male primary and female shorter-depth primary conditional sire intervals include zero. Existing primary six figures unchanged.

## Three distinct outcomes (not independent data)
| Endpoint | Existing evidence | Boundary |
|---|---|---|
| Relative competitive outcome in first meetings | PR111: parent-performance increment above count/own history without imposed attenuation; Brier gain 2020 low depth .002647 vs high .000708; 2021 .002302 vs .000675; low−high conditional 97.5% intervals [.000855,.003084] and [.000548,.002750]. | Both racers have 1–3 vs >=4 prior starts; groups differ, no causal moderation. |
| Recorded-parent-specific signal | PR116: actual parent performance information improves over matched alternate donors; first meetings +.001060 (2020), +.001003 (2021). PR117: same focal/context/opponent-depth early−late specificity .001004 (2020 interval includes zero), .001386 (2021 interval [.000270,.002437]). PR118: identical late targets with earlier own-score rollback restore specificity +.000532 and +.000613; overall Brier loss worsens. | Distinct model endpoints, fixed donor controls not verified unrelated; hybrid features and score perturbation, not intervention or independent replication. |
| Archived collective assessment | PR158: on same continuing horses, source-sire-group MSE gain larger in first three vs next three under common realized-performance controls; female stage-specific primary contrast unresolved. PR159 strictly prior own-record female primary attenuation supported; male primary and female shorter-depth primary unresolved. | Archived quote timing unverified; source-sire labels not same as parent-performance predictor. No inference actual evaluators use or discard pedigree. |
| Observed racing offspring entry | PR151/152/157: family alignment persists under fine rank conditioning, female group transfer survives rank/speed/class-shift/assessment. PR158 early assessment attenuates the group gain more than later assessment, paired .007878 [.003383,.012758] conditional sire interval. | Not true reproductive entry or genetic fitness; earlier cohorts not chronologically separated outcomes, shared archive. |

## Minimal theoretical distinction
Let F denote an abstract group signal, U independent individual deviation, and latent ability T=F+U. F and U are centered independent Gaussian with variances f>0 and u>0. Own observations X_j=T+epsilon_j, independent errors of variance s>0. Let A=beta*T+gamma*F+eta be an abstract assessment target; eta independent. Assume population-optimal conditional means, exact F observed, fixed group/individual variances, no selective observation or context sorting. None of these assumptions are established for the racing data.

The extra expected squared-error reduction from observing F after n own records is
Delta_A(n) = Var(E[A | X_1,...,X_n,F] | X_1,...,X_n)
             = Cov(A,F|Xbar)^2 / Var(F|Xbar).
For n>0 set e=s/n; Var(F|Xbar)=f(u+e)/(f+u+e), Cov(A,F|Xbar)=f[beta*e+gamma*(u+e)]/(f+u+e). Hence
Delta_A(n)= f(u+e)/(f+u+e) * [gamma+beta*e/(u+e)]^2.
At n=0 the reduction is f*(beta+gamma)^2. When gamma=0 and beta=1, the expression reduces to
Delta_T(n)= f / [(1+n*(f+u)/s)*(1+n*u/s)].
This is also Var(T|Xbar)−Var(T|Xbar,F). It declines monotonically toward zero under these restrictive assumptions; no agent's information-use policy needs to change. When gamma is nonzero, the limiting extra squared-error reduction is gamma^2*f*u/(f+u), even if own ability is learned without error. gamma is merely a target-specific structural association; it need not be a causal preference or a genetic effect. With general beta/gamma signs the curve need not decline monotonically.

This supplies a falsifiable distinction between statistical redundancy for ability and persistent group association with an outcome that has additional group structure. Do NOT estimate f/u/s/beta/gamma from the current reported gains, treat Brier/log/MSE reductions as comparable magnitudes, infer actual information use or assert that reproduction follows this Gaussian model. Actual binary offspring entry and quote processes need their own observation and link functions. The framework is illustrative and classical, not itself a novel theorem.

Numeric checks: 270 deterministic parameter/grid identities passed (variance-difference, monotonic gamma=0, and gamma!=0 asymptotic plateau). Example parameters f=u=1,s=2,beta=1, gamma=0 versus .5; generated numeric table is in the aggregate note, not fitted results.

## Position relative to literature (targeted, not comprehensive)
Dall et al. (2005), Information and its use by animals in evolutionary ecology, Trends Ecol Evol 20:187–193, doi:10.1016/j.tree.2005.01.010, provides a decision-theoretic information framework. Hazel (1943), The Genetic Basis for Constructing Selection Indexes, Genetics 28:476–490, doi:10.1093/genetics/28.6.476, is foundational for weighting own and relative records in selection. Thus increasing own-record information reducing the incremental value of pedigree is not a novel general principle. The possible novelty is the observed cross-endpoint contrast within a managed competitive population: information-related associations decline in some short-term endpoints while family alignment persists for representation. The observers are humans, not demonstrated social learning among horses. Distinguish a statistical analogy to information ecology from a causal learning mechanism.

## Placement decision
Retain PR111/116/117/118 as supplementary corroborating analyses of a different competitive endpoint; all are same-archive results and not independent validations of PR158. Pin source blobs and preserve adverse/uncertain lanes. No claim that earlier assessment caused entry or that a complete feedback loop was demonstrated. See [PR159 results](PRIOR_HISTORY_LINEAGE_SUBSTITUTION_RESULTS_20261202.md). Keep publication/permissions and registry validation on HOLD. Main branch and submission unchanged.


## Direct common-support test (PR160)
Female CP fractional gain .006564 assessment vs .041901 entry, paired .035336 [.002461,.068248] on identical supported 1,943 candidates. Stronger shrinkage primary unresolved; k=2 supports both penalties. CPQ contrast positive, entry gain alone under primary penalty unresolved; male pooled HOLD. This is a comparison of model-dependent fractional squared-error reduction, not equal information units or a fitted Gaussian mechanism. [Full results](SAME_SUPPORT_ASSESSMENT_ENTRY_RESULTS_20261202.md).


## Joint-fit robustness (PR161)
Joint fitting reproduces the primary same-support female CP difference at lambda2 (.047724 [.010483,.083131]), but stronger shrinkage makes the contrast unresolved (lambda50 .000332). A common numeric group penalty does not equate local curvature between Gaussian and Bernoulli objectives, so do not claim universal cross-endpoint superiority. [Results](JOINT_LINEAGE_CROSS_ENDPOINT_RESULTS_20261204.md). No matched information amounts or actual reproductive contribution.


## Curvature-calibrated sensitivity (PR162)
Female same-support CP primary kappa=.5: entry .036447 [.004304,.068241], assessment .007080 [−.018399,.034852], difference .029367 [−.003266,.058083] conditional sire. All calibrated k3 CP differences unresolved despite positive points. CPQ secondary contrast positive, entry gain alone primary uncertain. Thus the illustrative theoretical distinction is not established as a universal empirical contrast. Persistent observed-entry family association is the stronger finding. [Results](CURVATURE_MATCHED_LINEAGE_RESULTS_20261204.md). Stop penalty variants; preserve primary and sensitivity lanes.
