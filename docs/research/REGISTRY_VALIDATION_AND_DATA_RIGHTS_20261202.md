# Registered-offspring validation and source permissions — submission gate

2026-12-02. No contact sent; no new provider data acquired. Public repository research drafts and existing aggregate outputs do not establish permission to publish or redistribute underlying records. Before public release beyond existing material, seek written authorization from appropriate providers and original dataset contributors, clarify the status of existing public aggregate material, and verify source provenance. No automated bulk queries to restricted sites. This is a practical audit, not a legal opinion.

## Official sources and access
- Official JRA overview of JBIS and JAIRS database services: https://japanracing.jp/en/about/jbis.html . JAIRS lists broodmare breeding records and registered foals by sire, plus pedigrees and import/export. These are candidate validation sources, not independently acquired records.
- JBIS data coverage: https://www.jbis.or.jp/help/data/ ; providers include JRA, NAR, JAIRS and JBBA; historical missingness acknowledged.
- JBIS terms Article 8: https://www.jbis.or.jp/terms/ . Restricts information use and modification beyond specified purposes; obtain explicit permission for academic analysis/publication and any repository artifacts.
- netkeiba terms Article 14: https://www.netkeiba.com/info/kiyaku.html ; scraping guidance https://support.keiba.netkeiba.com/hc/ja/articles/39720493823129 . Do not bulk scrape or infer permission from a third-party mirror. 
- Original Kaggle landing pages https://www.kaggle.com/datasets/ayuser/horse-racing-in-japan and https://www.kaggle.com/datasets/takamotoki/jra-horse-racing-dataset were reachable but did not expose readable licensing metadata in the checked view. Explicit upstream permissions remain unverified.
- Ishige et al. 2026, https://doi.org/10.1294/jes.37.77, reports actual SNP-based genomic inbreeding increases across 2000/2018/2022 foals; not validation of our synthetic variance or the mechanism of observed racing representation.

## Minimal requested licensed extract
Existing candidates: horses born 2008–2010 with >=3 early JRA starts as originally defined; do not select only positives. Registry parent identifier, sex, date/year of birth, direct sire/dam identifier, breeding registration date and status; offspring identifier and birth year, registered parent IDs, registrations and race participation/first-start age (JRA/NAR or explicit no observed start within window); death, export, import and incomplete-follow-up status when available. Request permission for pseudonymized internal linkage and publication of aggregate figures, methods/code and reproducibility metadata. Raw IDs remain restricted unless specifically licensed. Prefer secure provider-side linkage if necessary. Parent age 6–8 and child age 2–3 windows must be identical to previous estimand. Clarify what zero means, completeness, jurisdiction, deceased, exported, nonregistered or unraced offspring, and whether registrations capture live births.

## Freeze analysis before obtaining records
B=registered breeding participation in window; F=distinct registered offspring born in window, irrespective of racing; W=distinct racing-record offspring. Require W linked as subset of F after identity/window audit (report exceptions, not silently discard). Separate B, I(F>0), F conditional positive, I(W>0) conditional I(F>0), and W/F for F>0. Compare candidate support and ascertainment by sex, rank/effort, family and calendar cohort. Repeat standardized differentials and lineage entry G on identical eligible support for B, I(F>0), I(W>0); conditional permutation preserving birth/effort and finer rank blocks. Refit held-out sire-group models for B and I(F>0), and I(W>0) conditional on registered offspring. Candidate families split across cohort; use fixed train/test windows, report all HOLD and coverage. For matched parent samples, contrast true registered contribution and racing contribution. No causal partition from these comparisons; unobserved management, race opportunity and time-window truncation remain. Do not infer true genetic response from observed offspring count. Need multigeneration verified pedigree and genetic data/animal model for that claim.

## Draft inquiry (not sent)
件名：学術研究における軽種馬の繁殖・血統登録データの利用について

ご担当者様

競走馬の競走成績と血統構造、後代の競走参加との関連を、進化生態学の観点から検討する学術研究を進めております。

2008～2010年生まれの競走馬について、競走成績と繁殖登録の有無、親馬の6～8歳時に出生・登録された産駒、および当該産駒の競走参加状況を区別して解析したいと考えております。研究利用に必要なデータの提供方法、利用許諾の手続き、費用、利用条件についてご教示いただけますでしょうか。

また、個体識別子を含む原データは利用条件に沿って管理し、学術論文では集計した結果のみを公表する方針です。集計結果・図表・解析コードの公開可否、出典表記の方法、原データを第三者に提供しない形での再現性確保についても確認させていただけますと幸いです。

研究概要や対象データ項目の詳細は、必要に応じてお送りいたします。何卒よろしくお願い申し上げます。

## Release decision
HOLD: source permissions, registry access, observation-stage identification, actual genetic response, independent replication. Existing public drafts are not approved release. Do not send the inquiry, change repository visibility, or upload raw registry records without user authorization.


## 2026-12-05 handoff
[Registered-offspring validation handoff](REGISTERED_OFFSPRING_VALIDATION_HANDOFF_20261205.md) freezes the exact foal/mating/observation windows, private file schema, unknown-versus-zero rules, child-link subset gate and descriptive stage accounting. [Synthetic QA](REGISTRY_STAGE_VALIDATION_QA_20261205.md) passed (380 exact partial-HHI boundary cases). Official annual father-group registration summaries have been located as contextual sources, not candidate-matched validation. JAIRS's use notice requires permission for external use; no new external numerical data or derived provider statistics committed. The original inquiry draft remains unsent. Both registry and upstream racing archive permission gates remain unresolved.
