# External cohort intake outcome — 2026-12-05 JST

[Protocol](EXTERNAL_COHORT_INTAKE_PROTOCOL_20261205.md), [run](https://github.com/zuizui0223/keiba/actions/runs/47507643951), [aggregate receipt](../evidence/external-cohort-intake-20261205.json). Schema and HTML synthetic guards passed. All seven standard public Dryad file links returned HTTP 403 in this execution environment. Local container DNS/file retrieval also failed. Zero source data files obtained; zero schemas or empirical results validated. Successful workflow status indicates the HOLD audit completed, not successful data acquisition. Stop automated retries against these endpoints. This does not establish that the files are unavailable to a user using the repository's normal browser download.

## Published evidence and priorities
The existing studies give a concrete reason not to treat appearance in racing records as a neutral observation process: Hill et al. (2022, doi:10.1098/rspb.2022.0487) linked genomic inbreeding, particularly longer homozygous segments, to lower racing participation in the European/Australasian sample; Hill et al. (2023, doi:10.1111/age.13309) reported an association with start counts in North American runners but an unresolved entry association. The cohorts, endpoints and statistical models differ. This is published external context, not a new fitted result, a demonstrated between-region interaction, or replication of the Japanese family association. Fawcett et al. (2021, doi:10.1294/jes.32.31) distinguished mating and live births in Japanese JAIRS records; that study demonstrates the relevance of stage separation and provides a precedent for a permitted extract, not access rights to its records.

Highest-priority manual intake for independent stage accounting:
- https://doi.org/10.5061/dryad.rn8pk0pcr
- https://doi.org/10.5061/dryad.1jwstqjzf
Both have small files and explicit source documentation. Download the full dataset archives normally and retain README and original file names. British historical and parental-age datasets are secondary (https://doi.org/10.5061/dryad.qn82p and https://doi.org/10.5061/dryad.qbzkh18m0); their relative-speed and family-link coverage must be inspected first. No use of restricted Heredity 2023 underlying data.

An offline input option is added to the audit utility, not a method to bypass the server: arrange normally downloaded files under a private input root in subdirectories dryad.rn8pk0pcr, dryad.1jwstqjzf, dryad.qn82p, dryad.qbzkh18m0. Run `python scripts/audit_external_horse_cohorts.py --local-dir /private/dryad --output /private/intake.json`. Missing local files remain HOLD. Actual files, schema, documented meanings and compatibility must be verified before freezing the empirical model. No external raw export, contact, permissions, registration or new empirical analysis. Japanese manuscript v0.10 estimates unchanged.


## Execution follow-up
The local-intake implementation commit triggered one unintended ordinary push-workflow retry (47507769215); again all seven requests returned 403. The workflow was then changed to run only synthetic self-tests on pushes (47507798968, job 145635956921 success; network and upload steps skipped). Offline local intake guard passed. No further network retry initiated. Actual source bytes and schemas remain unavailable.
