# JAIRS/JBBA evidence and nested stage comparison (2026-12-28)

## Verified external evidence, not individual data
Fawcett et al. (2021), *Effect of advancing age on the reproductive performance of Japanese Thoroughbred broodmares*, DOI https://doi.org/10.1294/jes.32.31, Materials and Methods and Table 1.
Authors obtained all 364,724 mating events in Japan in 1997–2017 from JAIRS. The published 2013–2017 aggregate includes the following independently observed counts:
| Mating year | Events | Mares mated | Live birth / mare-season |
|---:|---:|---:|---:|
|2013|15781|9253|0.728|
|2014|15757|9209|0.727|
|2015|16031|9348|0.724|
|2016|16065|9439|0.736|
|2017|16232|9554|0.735|

Rates rounded by publication. The study's race outcome is JRA only and Table 1 omits it in 2013–2017. J-STAGE lists zero supplementary materials. It does not supply horse IDs, unserved mare roster, breeder totals or maternal family-level outcomes. These national counts are context and cannot substitute for the required records; no empirical stage gap is estimated from them. JBIS database description: https://japanracing.jp/en/about/jbis.html (JBBA, JAIRS and racing bodies supply information; individual bulk research reuse permission still needed).

## Analysis
Stacked on PR 191. Same 2008–2010 focal panel and pre-existing actual origin breeder-year size and maternal prior foals/raced offspring (before focal birth). Retain only explicitly known eligible domestic living mares in each of ages 5–7. Service = any recorded service in that window; live = explicitly linked live foal next calendar year; entry = that foal's first JRA or NAR start by age 3. This is a new standardized racing horizon, not identical to previous endpoint. No absence-as-zero without individual census coverage. Mating without foal, registered non-runner and no mating must be distinguishable. Report excluded mares; conclusions conditional on eligibility and this age window.

Report cumulative stages plus birth among served and race among live-producing mares. Conditional stages adjust number of served seasons and number of live foals respectively, reflecting differing opportunities. Common anchor triples selected independently of outcomes with different race owners, birth years and unshared parent; unrestricted and same-origin-breeder strata. The owner is the historical racing owner, not necessarily the breeding owner: request breeding-season manager IDs for a future time-varying extension. Conditional logistic nuisance fits include performance, starts, year, actual origin breeder size and prior maternal history; simulate binary allocations preserving observed owner totals within each stage risk set; report standardized residual product difference with overlap q in [0.05,0.95]. Bonferroni 10 tests (five outcomes x two lanes). Standardized gap describes residual association, not causal decomposition or proof of genetic transmission. The stage risk sets differ; do not infer a significant between-stage change by comparing separate p-values. Future extension: common support paired joint transition model, repeated mare/year and breeding-owner effects, explicit selection/censoring sensitivity, confidence interval for between-stage contrasts. Current null is conditional on fitted nuisance and observed risk sets; report as exploratory.

## Required authorized package (never commit private rows)
Existing PR 191 input bundle plus:
- manifest: eligible_roster_complete=true; birth_service_link_complete=true; race_scope=JRA_AND_NAR; race_history_complete_through >=2021; explicit permission and provenance for all exports.
- eligible_mare_year.csv: mare_id,service_year,eligible (0 or 1, explicit known status, including mares not served).
- birth_service_link.csv: mare_id,service_year,foal_id (unique explicit linked next-year live foal; all focal births reconciled).
- services.csv: dam_id,service_year (official event census); registration IDs; verified crosswalk; live_foals.csv incl never-raced foals and first JRA/NAR race year; breeder_year.csv actual distinct live births with parity.
- original race panel, exact same source IDs/parents/owner/perf/starts as prior PR.

## Research data request (draft, not sent)
To JAIRS/JBBA data office: request authorized academic export of registered domestic Thoroughbred pedigree and lifetime mare eligibility/status, mating-season records incl repeat cover and failed mating, linked live births incl never-raced foals, producer/owner or anonymized stable IDs by year, breeder-year actual total live foals (not runner counts), and JRA/NAR first race linkage, with completeness definitions, export licence, publication and restricted CI processing terms. Focus mares born 2008–2010, services 2013–2017, births through 2018, first starts through 2021, historical family births at least 1990–2010. Ask whether coverage includes unserved mares, mortality, foreign export, stillbirth and reporting gaps. If individual data unavailable, ask for provider-side execution or de-identified stable pedigree linkage. Contact authors of DOI above for approved reuse pathway, not unrestricted redistribution. No inquiry sent.

## Current status
Published aggregate supplemented in repository and workflow. Individual-record analysis is HOLD pending authorized census, not a negative finding. Synthetic CI validates mechanics only. Do not upload or expose restricted source files in public Actions logs/artifacts; execute real data only in an approved restricted environment with aggregate-only output.
