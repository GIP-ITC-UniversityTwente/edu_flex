# Eval run 20261211-1950-hosted-long-v1-rescore-skills

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 5 |
| k | 5 |
| cases | 20 |
| cases_sha | fc13cff50410 |
| courses_sha | e0511f84fc24 |
| git | acf3c70+dirty |
| skill_match_threshold | 0.7 |
| course_order | vector |
| builder | chain |
| course_levels | demote |
| rerank | False |
| course_query | mean |
| rescored_from | 20261211-1937-hosted-long-v1 |
| query_text | skills |
| level_filter | demote |
| learner_level | predicted |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.30 | 0.01 | 0.29 | 0.32 |
| current skills recall | 0.64 | 0.02 | 0.62 | 0.67 |
| target skills precision | 0.35 | 0.01 | 0.33 | 0.37 |
| target skills recall | 0.70 | 0.02 | 0.67 | 0.72 |
| hit rate@k | 0.99 | 0.02 | 0.95 | 1.00 |
| path precision (acceptable / path) | 0.45 | 0.01 | 0.44 | 0.47 |
| target coverage (builder) | 0.83 | 0.01 | 0.83 | 0.84 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.00 | 0.00 | 0.00 | 0.00 |
| path length | 5.89 | 0.12 | 5.75 | 6.05 |
| LLM latency per request (s) | 2.71 | 0.02 | 2.67 | 2.73 |
| total latency per request (s) | - | - | - | - |
| prompt tokens per request | 1054.15 | 0.00 | 1054.15 | 1054.15 |
| completion tokens per request | 261.33 | 3.52 | 258.25 | 267.05 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |
|---|---|---|---|---|---|---|---|---|
| long-001 | long | 1.00 | 0.24/0.65 | 0.26/0.68 | 1.00 | 0.32 | 0.00 | 8.80 |
| long-001-short | long-control | 1.00 | 0.44/0.70 | 0.47/0.60 | 1.00 | 0.50 | 0.00 | 5.60 |
| long-002 | long | 1.00 | 0.24/1.00 | 0.30/0.80 | 1.00 | 0.29 | 0.00 | 5.40 |
| long-002-short | long-control | 1.00 | 0.61/0.70 | 0.75/0.95 | 1.00 | 0.45 | 0.00 | 2.40 |
| long-003 | long | 1.00 | 0.23/0.75 | 0.26/0.85 | 1.00 | 0.47 | 0.00 | 6.40 |
| long-003-short | long-control | 1.00 | 0.50/0.75 | 0.59/0.80 | 1.00 | 0.55 | 0.00 | 4.00 |
| long-004 | long | 1.00 | 0.42/1.00 | 0.20/0.55 | 1.00 | 0.70 | 0.00 | 3.20 |
| long-004-short | long-control | 1.00 | 0.59/0.80 | 0.41/0.70 | 1.00 | 1.00 | 0.00 | 2.00 |
| long-005 | long | 1.00 | 0.21/0.75 | 0.24/0.75 | 1.00 | 0.68 | 0.00 | 7.40 |
| long-005-short | long-control | 1.00 | 0.25/0.60 | 0.35/0.50 | 1.00 | 0.52 | 0.00 | 4.80 |
| long-006 | long | 1.00 | 0.34/0.80 | 0.18/0.75 | 1.00 | 0.19 | 0.00 | 10.40 |
| long-006-short | long-control | 1.00 | 0.56/0.76 | 0.38/0.75 | 0.80 | 0.21 | 0.00 | 4.80 |
| long-007 | long | 1.00 | 0.13/0.50 | 0.14/0.60 | 1.00 | 0.33 | 0.00 | 9.00 |
| long-007-short | long-control | 1.00 | 0.18/0.45 | 0.45/0.90 | 1.00 | 0.27 | 0.00 | 4.40 |
| long-008 | long | 1.00 | 0.23/0.80 | 0.15/0.65 | 1.00 | 0.20 | 0.00 | 10.00 |
| long-008-short | long-control | 1.00 | 0.34/0.80 | 0.50/0.75 | 1.00 | 0.50 | 0.00 | 4.00 |
| long-009 | long | 1.00 | 0.06/0.25 | 0.14/0.50 | 1.00 | 0.28 | 0.00 | 10.00 |
| long-009-short | long-control | 1.00 | 0.02/0.05 | 0.52/0.60 | 1.00 | 0.68 | 0.00 | 3.20 |
| long-010 | long | 1.00 | 0.16/0.40 | 0.27/0.75 | 1.00 | 0.43 | 0.00 | 8.00 |
| long-010-short | long-control | 1.00 | 0.33/0.33 | 0.40/0.50 | 1.00 | 0.50 | 0.00 | 4.00 |
