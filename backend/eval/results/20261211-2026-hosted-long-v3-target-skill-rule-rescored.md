# Eval run 20261211-2026-hosted-long-v3-target-skill-rule-rescored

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
| rescored_from | 20261211-2026-hosted-long-v3-target-skill-rule |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.37 | 0.03 | 0.33 | 0.40 |
| current skills recall | 0.67 | 0.04 | 0.62 | 0.71 |
| target skills precision | 0.46 | 0.01 | 0.44 | 0.47 |
| target skills recall | 0.75 | 0.01 | 0.74 | 0.76 |
| hit rate@k | 0.93 | 0.03 | 0.90 | 0.95 |
| path precision (acceptable / path) | 0.52 | 0.03 | 0.46 | 0.55 |
| target coverage (builder) | 0.88 | 0.00 | 0.87 | 0.88 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.00 | 0.00 | 0.00 | 0.00 |
| path length | 4.47 | 0.21 | 4.20 | 4.75 |
| LLM latency per request (s) | 2.36 | 0.04 | 2.31 | 2.42 |
| total latency per request (s) | 3.37 | 0.23 | 3.22 | 3.76 |
| prompt tokens per request | 1135.30 | 0.00 | 1135.30 | 1135.30 |
| completion tokens per request | 223.63 | 1.65 | 221.40 | 226.05 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |
|---|---|---|---|---|---|---|---|---|
| long-001 | long | 1.00 | 0.40/0.75 | 0.49/0.68 | 1.00 | 0.59 | 0.00 | 4.40 |
| long-001-short | long-control | 1.00 | 0.51/0.75 | 0.45/0.56 | 1.00 | 0.57 | 0.00 | 5.60 |
| long-002 | long | 1.00 | 0.53/1.00 | 0.48/1.00 | 1.00 | 0.47 | 0.00 | 2.20 |
| long-002-short | long-control | 1.00 | 0.60/0.75 | 0.59/0.85 | 1.00 | 0.50 | 0.00 | 2.00 |
| long-003 | long | 1.00 | 0.38/0.75 | 0.56/0.95 | 1.00 | 0.47 | 0.00 | 5.60 |
| long-003-short | long-control | 1.00 | 0.50/0.75 | 0.60/0.80 | 1.00 | 0.63 | 0.00 | 3.20 |
| long-004 | long | 1.00 | 0.69/0.96 | 0.43/0.70 | 1.00 | 0.93 | 0.00 | 2.20 |
| long-004-short | long-control | 1.00 | 0.57/0.80 | 0.41/0.70 | 1.00 | 1.00 | 0.00 | 2.00 |
| long-005 | long | 1.00 | 0.20/0.60 | 0.50/0.85 | 1.00 | 0.54 | 0.00 | 6.20 |
| long-005-short | long-control | 1.00 | 0.23/0.55 | 0.45/0.50 | 1.00 | 0.68 | 0.00 | 6.00 |
| long-006 | long | 1.00 | 0.44/0.80 | 0.40/1.00 | 0.00 | 0.10 | 0.00 | 9.80 |
| long-006-short | long-control | 1.00 | 0.57/0.80 | 0.38/0.75 | 0.60 | 0.20 | 0.00 | 5.60 |
| long-007 | long | 1.00 | 0.17/0.50 | 0.41/1.00 | 1.00 | 0.29 | 0.00 | 7.00 |
| long-007-short | long-control | 1.00 | 0.39/0.70 | 0.47/0.85 | 1.00 | 0.31 | 0.00 | 4.40 |
| long-008 | long | 1.00 | 0.34/0.85 | 0.37/0.60 | 1.00 | 0.46 | 0.00 | 4.60 |
| long-008-short | long-control | 1.00 | 0.30/0.75 | 0.50/0.75 | 1.00 | 0.50 | 0.00 | 4.00 |
| long-009 | long | 1.00 | 0.08/0.30 | 0.36/0.50 | 1.00 | 0.50 | 0.00 | 2.00 |
| long-009-short | long-control | 1.00 | 0.05/0.15 | 0.47/0.50 | 1.00 | 0.50 | 0.00 | 3.60 |
| long-010 | long | 1.00 | 0.09/0.33 | 0.50/1.00 | 1.00 | 0.60 | 0.00 | 5.00 |
| long-010-short | long-control | 1.00 | 0.42/0.47 | 0.37/0.50 | 1.00 | 0.50 | 0.00 | 4.00 |
