# Eval run 20261212-2238-hosted-long-v13-subject-rule

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 5 |
| k | 5 |
| cases | 20 |
| cases_sha | f51ffc1b3d57 |
| courses_sha | e0511f84fc24 |
| git | 1d44c8c+dirty |
| skill_match_threshold | 0.7 |
| course_order | vector |
| builder | chain-soft |
| course_levels | demote |
| rerank | False |
| course_query | mean |
| catalogue_fit | on |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.37 | 0.01 | 0.35 | 0.38 |
| current skills recall | 0.63 | 0.02 | 0.61 | 0.66 |
| target skills precision | 0.47 | 0.02 | 0.45 | 0.49 |
| target skills recall | 0.77 | 0.01 | 0.76 | 0.78 |
| hit rate@k | 0.95 | 0.04 | 0.90 | 1.00 |
| path precision (acceptable / path) | 0.50 | 0.02 | 0.46 | 0.52 |
| target coverage (builder) | 0.88 | 0.00 | 0.88 | 0.89 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.00 | 0.00 | 0.00 | 0.00 |
| path length | 4.53 | 0.15 | 4.40 | 4.75 |
| LLM latency per request (s) | 2.35 | 0.04 | 2.29 | 2.39 |
| total latency per request (s) | 3.51 | 0.16 | 3.32 | 3.73 |
| prompt tokens per request | 1206.30 | 0.00 | 1206.30 | 1206.30 |
| completion tokens per request | 223.17 | 2.18 | 220.10 | 226.25 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |
|---|---|---|---|---|---|---|---|---|
| long-001 | long | 1.00 | 0.33/0.55 | 0.67/0.80 | 1.00 | 0.62 | 0.00 | 4.00 |
| long-001-short | long-control | 1.00 | 0.49/0.80 | 0.53/0.64 | 1.00 | 0.58 | 0.00 | 3.20 |
| long-002 | long | 1.00 | 0.50/1.00 | 0.50/1.00 | 1.00 | 0.50 | 0.00 | 2.00 |
| long-002-short | long-control | 1.00 | 0.60/0.75 | 0.60/0.95 | 1.00 | 0.48 | 0.00 | 2.60 |
| long-003 | long | 1.00 | 0.38/0.75 | 0.46/0.80 | 1.00 | 0.54 | 0.00 | 6.00 |
| long-003-short | long-control | 1.00 | 0.50/0.75 | 0.60/0.75 | 1.00 | 0.67 | 0.00 | 3.00 |
| long-004 | long | 1.00 | 0.67/0.88 | 0.44/0.80 | 1.00 | 0.45 | 0.00 | 4.60 |
| long-004-short | long-control | 1.00 | 0.62/0.80 | 0.42/0.70 | 1.00 | 0.90 | 0.00 | 2.40 |
| long-005 | long | 1.00 | 0.16/0.50 | 0.46/0.75 | 1.00 | 0.58 | 0.00 | 7.00 |
| long-005-short | long-control | 1.00 | 0.21/0.55 | 0.43/0.50 | 1.00 | 0.72 | 0.00 | 7.20 |
| long-006 | long | 1.00 | 0.44/0.80 | 0.40/1.00 | 0.60 | 0.14 | 0.00 | 7.60 |
| long-006-short | long-control | 1.00 | 0.57/0.80 | 0.39/0.75 | 0.40 | 0.17 | 0.00 | 5.60 |
| long-007 | long | 1.00 | 0.16/0.50 | 0.40/1.00 | 1.00 | 0.29 | 0.00 | 7.00 |
| long-007-short | long-control | 1.00 | 0.25/0.50 | 0.53/1.00 | 1.00 | 0.27 | 0.00 | 4.40 |
| long-008 | long | 1.00 | 0.33/0.80 | 0.40/0.70 | 1.00 | 0.42 | 0.00 | 5.00 |
| long-008-short | long-control | 1.00 | 0.33/0.80 | 0.50/0.75 | 1.00 | 0.50 | 0.00 | 4.00 |
| long-009 | long | 1.00 | 0.07/0.25 | 0.35/0.50 | 1.00 | 0.50 | 0.00 | 2.00 |
| long-009-short | long-control | 1.00 | 0.02/0.05 | 0.50/0.50 | 1.00 | 0.50 | 0.00 | 4.00 |
| long-010 | long | 1.00 | 0.27/0.40 | 0.50/0.95 | 1.00 | 0.60 | 0.00 | 5.00 |
| long-010-short | long-control | 1.00 | 0.40/0.40 | 0.39/0.50 | 1.00 | 0.50 | 0.00 | 4.00 |
