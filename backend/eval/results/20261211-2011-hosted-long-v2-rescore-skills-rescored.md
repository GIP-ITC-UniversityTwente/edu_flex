# Eval run 20261211-2011-hosted-long-v2-rescore-skills-rescored

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 5 |
| k | 5 |
| cases | 20 |
| cases_sha | f51ffc1b3d57 |
| courses_sha | e0511f84fc24 |
| git | acf3c70+dirty |
| skill_match_threshold | 0.7 |
| course_order | vector |
| builder | chain |
| course_levels | demote |
| rerank | False |
| course_query | mean |
| rescored_from | 20261211-2011-hosted-long-v2-rescore-skills |
| query_text | skills |
| level_filter | demote |
| learner_level | predicted |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.29 | 0.01 | 0.28 | 0.30 |
| current skills recall | 0.60 | 0.02 | 0.58 | 0.63 |
| target skills precision | 0.37 | 0.01 | 0.36 | 0.39 |
| target skills recall | 0.75 | 0.01 | 0.73 | 0.76 |
| hit rate@k | 0.98 | 0.03 | 0.95 | 1.00 |
| path precision (acceptable / path) | 0.49 | 0.02 | 0.47 | 0.51 |
| target coverage (builder) | 0.87 | 0.01 | 0.85 | 0.87 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.00 | 0.00 | 0.00 | 0.00 |
| path length | 4.93 | 0.21 | 4.65 | 5.20 |
| LLM latency per request (s) | 2.95 | 0.12 | 2.76 | 3.08 |
| total latency per request (s) | - | - | - | - |
| prompt tokens per request | 1059.30 | 0.00 | 1059.30 | 1059.30 |
| completion tokens per request | 281.48 | 13.05 | 260.85 | 294.70 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |
|---|---|---|---|---|---|---|---|---|
| long-001 | long | 1.00 | 0.19/0.55 | 0.34/0.76 | 1.00 | 0.30 | 0.00 | 6.20 |
| long-001-short | long-control | 1.00 | 0.43/0.65 | 0.50/0.60 | 1.00 | 0.50 | 0.00 | 6.00 |
| long-002 | long | 1.00 | 0.28/0.95 | 0.27/0.85 | 1.00 | 0.33 | 0.00 | 3.20 |
| long-002-short | long-control | 1.00 | 0.60/0.75 | 0.63/0.85 | 1.00 | 0.50 | 0.00 | 2.00 |
| long-003 | long | 1.00 | 0.26/0.75 | 0.31/0.75 | 1.00 | 0.48 | 0.00 | 5.00 |
| long-003-short | long-control | 1.00 | 0.50/0.75 | 0.64/0.90 | 1.00 | 0.53 | 0.00 | 3.80 |
| long-004 | long | 1.00 | 0.45/1.00 | 0.25/0.80 | 1.00 | 1.00 | 0.00 | 2.00 |
| long-004-short | long-control | 1.00 | 0.59/0.80 | 0.41/0.70 | 1.00 | 1.00 | 0.00 | 2.00 |
| long-005 | long | 1.00 | 0.13/0.55 | 0.25/0.75 | 1.00 | 0.54 | 0.00 | 7.60 |
| long-005-short | long-control | 1.00 | 0.25/0.60 | 0.43/0.50 | 1.00 | 0.79 | 0.00 | 5.00 |
| long-006 | long | 1.00 | 0.36/0.80 | 0.39/1.00 | 0.60 | 0.19 | 0.00 | 8.80 |
| long-006-short | long-control | 1.00 | 0.54/0.72 | 0.38/0.75 | 1.00 | 0.22 | 0.00 | 4.60 |
| long-007 | long | 1.00 | 0.10/0.50 | 0.19/1.00 | 1.00 | 0.23 | 0.00 | 10.00 |
| long-007-short | long-control | 1.00 | 0.18/0.45 | 0.46/0.90 | 1.00 | 0.26 | 0.00 | 4.60 |
| long-008 | long | 1.00 | 0.18/0.55 | 0.28/0.70 | 1.00 | 0.42 | 0.00 | 5.00 |
| long-008-short | long-control | 1.00 | 0.28/0.70 | 0.50/0.75 | 1.00 | 0.50 | 0.00 | 4.00 |
| long-009 | long | 1.00 | 0.06/0.25 | 0.28/0.50 | 1.00 | 0.43 | 0.00 | 3.00 |
| long-009-short | long-control | 1.00 | 0.03/0.10 | 0.50/0.50 | 1.00 | 0.67 | 0.00 | 3.00 |
| long-010 | long | 1.00 | 0.07/0.33 | 0.08/0.90 | 1.00 | 0.48 | 0.00 | 8.80 |
| long-010-short | long-control | 1.00 | 0.33/0.33 | 0.39/0.50 | 1.00 | 0.50 | 0.00 | 4.00 |
