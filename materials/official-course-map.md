# ML Engineering on SageMaker: course map

Exam: MLA-C02 guide, read 2026-12-26 (beta open, final start date TBD on AWS's page). Outline approved 2026-12-26: new exam version, 60-minute live build in session 6.
Case: Brackenhall Clinics, constructed. A morning list of patients who will probably miss their visit.

| Session | Exam areas | Status |
|---|---|---|
| 1 Only what you knew that day | 1 | Built |
| 2 Train it without paying twice | 2, 4 | Built |
| 3 May this model go live? | 2, 3 | Built |
| 4 Where should it answer? | 3, 4 | Built |
| 5 It looks wrong because it works | 4, 2 | Built |
| 6 Ask it, tune it, or train a small one? | 1, 2, 3 | Built |
| AWS lab, after session 6 | all | Built |

## Closed to new customers (AWS pages, 2026-12-26)
SageMaker Model Monitor and SageMaker Clarify. Say so where older guides teach them. Data Wrangler is now part of Canvas.

## Not confirmed on AWS's pages
- How long it takes until a record appears in the Feature Store offline store.
- The exact meaning of write_time and api_invocation_time. The page only repeats AWS's query.
- Nothing was run on AWS. For the first real lab run: do the three quotas exist and are they above 0, does SageMaker resume a spot training from the folder, how long is the first serverless answer, does the Free plan allow it.
- The slow first answer of 8 seconds in session 4 is a guess, and the page says so.

## Session 1 notes
- Data from `make_visits.py`, seed 7: 5,424 visits, 882 missed. June: 867 visits, 139 missed, 100 calls.
- Export: 98 of 100 in the test, 41 in real mornings. Without letter: 65 and 45. Happened: 43 and 43. Known: 47 and 47.
- Eight seeds: the false test result is always there (91 to 98). The live list is NOT steadily better with honest rows, and the page says so.
- The model is a table of earlier visits with the same values, plus ten average visits for each group.
- Exercise: 4 mornings x 3 rules, checked in node against `features()` in the drill.
- Stretch: a two-sided check at 99% finds `missed` (0 missed means 100% came). 55 answers were not typed in at 07:00 on 1 June; without them the result stays 47.

## Confirmed on AWS's pages, 2026-12-26
- Container `683313688378.dkr.ecr.us-east-1.amazonaws.com/sagemaker-xgboost:3.0-5`. Training CSV: no header, label first.
- ml.m5.large $0.115 an hour. Serverless: 2 GB $0.00004 a second, 4 MB per question, 1 minute per answer.
- Batch filter: InputFilter `$[1:]`, JoinSource Input, OutputFilter `$[0,-1]`.
- Bedrock tuning: custom Nova on demand at the base price, storage $1.95 a month, training from $1 per million tokens.

## Session 2 to 6 notes
- 2: seeds fixed. Continuing with everything saved gives exactly the same model (fingerprint a1c82c29). Twelve attempts: 480 minutes, with the rule 431, and the rule stopped the best one.
- 3: seed 3. Version 7 wins 64 and loses 52, but Harbour Street 10 to 26. Version 8 needs a person, because Orchard Road has too few.
- 4: batch $0.24, serverless $0.02, always on $216.87 a month.
- 5: seed 8, ten seeds checked: June is always found, honest rows are always better. Leaving nobody alone can save more visits in the exercise. The page says so.
- 6: seed 2. 93 of 100 with copies on both sides, 52 of 67 honest. The answers of the large model are invented and labelled so.

## Lab tests
- `template.yaml` passes cfn-lint. Every request passed AWS's own request description (botocore), against a moto server.
- Training really ran with local XGBoost 3.2: auc 0.673 for settings 1, 0.694 for settings 2. Monday's check is normal, Tuesday's says 0.35 for `missed_before`.
- The stand-in has no DeleteModelPackage, so `remove` was tested in two halves: address and models, then bucket and stack.
