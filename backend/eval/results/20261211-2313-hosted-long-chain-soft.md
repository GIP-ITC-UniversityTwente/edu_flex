# Eval run 20261211-2313-hosted-long-chain-soft

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 5 |
| k | 5 |
| cases | 20 |
| cases_sha | f51ffc1b3d57 |
| courses_sha | e0511f84fc24 |
| git | 854cd41+dirty |
| skill_match_threshold | 0.7 |
| course_order | vector |
| builder | chain-soft |
| course_levels | demote |
| rerank | False |
| course_query | mean |
| rescored_from | 20261211-2050-hosted-long-v4-exclusion-rule-rescored |
| query_text | mean |
| level_filter | demote |
| catalogue_fit | on |
| learner_level | predicted |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.38 | 0.01 | 0.36 | 0.40 |
| current skills recall | 0.65 | 0.02 | 0.62 | 0.68 |
| target skills precision | 0.47 | 0.02 | 0.44 | 0.49 |
| target skills recall | 0.74 | 0.04 | 0.70 | 0.78 |
| hit rate@k | 0.97 | 0.03 | 0.95 | 1.00 |
| path precision (acceptable / path) | 0.49 | 0.01 | 0.47 | 0.51 |
| target coverage (builder) | 0.88 | 0.01 | 0.87 | 0.90 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.00 | 0.00 | 0.00 | 0.00 |
| path length | 4.46 | 0.15 | 4.25 | 4.65 |
| LLM latency per request (s) | 2.34 | 0.06 | 2.28 | 2.43 |
| total latency per request (s) | - | - | - | - |
| prompt tokens per request | 1115.30 | 0.00 | 1115.30 | 1115.30 |
| completion tokens per request | 220.50 | 4.06 | 215.70 | 225.75 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |
|---|---|---|---|---|---|---|---|---|
| long-001 | long | 1.00 | 0.41/0.70 | 0.61/0.72 | 1.00 | 0.63 | 0.00 | 3.60 |
| long-001-short | long-control | 1.00 | 0.44/0.70 | 0.50/0.60 | 1.00 | 0.48 | 0.00 | 6.20 |
| long-002 | long | 1.00 | 0.59/0.95 | 0.49/0.95 | 1.00 | 0.47 | 0.00 | 2.20 |
| long-002-short | long-control | 1.00 | 0.60/0.75 | 0.65/0.95 | 1.00 | 0.50 | 0.00 | 2.00 |
| long-003 | long | 1.00 | 0.38/0.75 | 0.41/0.75 | 1.00 | 0.50 | 0.00 | 4.80 |
| long-003-short | long-control | 1.00 | 0.50/0.75 | 0.69/0.85 | 1.00 | 0.46 | 0.00 | 4.80 |
| long-004 | long | 1.00 | 0.79/1.00 | 0.49/0.80 | 1.00 | 0.76 | 0.00 | 3.20 |
| long-004-short | long-control | 1.00 | 0.64/0.80 | 0.44/0.70 | 1.00 | 1.00 | 0.00 | 2.00 |
| long-005 | long | 1.00 | 0.20/0.55 | 0.46/0.75 | 1.00 | 0.45 | 0.00 | 5.60 |
| long-005-short | long-control | 1.00 | 0.25/0.60 | 0.41/0.50 | 1.00 | 0.60 | 0.00 | 5.80 |
| long-006 | long | 1.00 | 0.44/0.80 | 0.40/0.95 | 0.60 | 0.14 | 0.00 | 7.60 |
| long-006-short | long-control | 1.00 | 0.57/0.80 | 0.38/0.75 | 0.80 | 0.26 | 0.00 | 6.00 |
| long-007 | long | 1.00 | 0.17/0.50 | 0.42/1.00 | 1.00 | 0.29 | 0.00 | 7.00 |
| long-007-short | long-control | 1.00 | 0.35/0.65 | 0.40/0.70 | 1.00 | 0.29 | 0.00 | 4.80 |
| long-008 | long | 1.00 | 0.36/0.90 | 0.44/0.75 | 1.00 | 0.41 | 0.00 | 5.00 |
| long-008-short | long-control | 1.00 | 0.31/0.75 | 0.50/0.75 | 1.00 | 0.50 | 0.00 | 4.00 |
| long-009 | long | 1.00 | 0.07/0.25 | 0.33/0.50 | 1.00 | 0.50 | 0.00 | 2.00 |
| long-009-short | long-control | 1.00 | 0.02/0.05 | 0.50/0.50 | 1.00 | 0.50 | 0.00 | 4.00 |
| long-010 | long | 1.00 | 0.12/0.40 | 0.41/0.85 | 1.00 | 0.60 | 0.00 | 4.60 |
| long-010-short | long-control | 1.00 | 0.33/0.33 | 0.40/0.50 | 1.00 | 0.50 | 0.00 | 4.00 |
