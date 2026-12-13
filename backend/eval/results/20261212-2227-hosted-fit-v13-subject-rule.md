# Eval run 20261212-2227-hosted-fit-v13-subject-rule

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 5 |
| k | 5 |
| cases | 14 |
| cases_sha | cc0b10cca86a |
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
| current skills precision | 0.50 | 0.03 | 0.47 | 0.55 |
| current skills recall | 0.67 | 0.04 | 0.61 | 0.71 |
| target skills precision | 0.46 | 0.02 | 0.43 | 0.48 |
| target skills recall | 0.86 | 0.02 | 0.85 | 0.88 |
| hit rate@k | 0.87 | 0.07 | 0.83 | 1.00 |
| path precision (acceptable / path) | 0.42 | 0.08 | 0.31 | 0.53 |
| target coverage (builder) | 0.40 | 0.01 | 0.40 | 0.41 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.00 | 0.00 | 0.00 | 0.00 |
| path length | 1.24 | 0.11 | 1.14 | 1.43 |
| LLM latency per request (s) | 1.67 | 0.03 | 1.64 | 1.71 |
| total latency per request (s) | 2.05 | 0.15 | 1.91 | 2.27 |
| prompt tokens per request | 562.57 | 0.00 | 562.57 | 562.57 |
| completion tokens per request | 154.00 | 2.58 | 151.43 | 158.07 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |
|---|---|---|---|---|---|---|---|---|
| fit-001 | out-of-catalogue | 1.00 | 0.37/0.80 | 0.35/1.00 | - | - | 0.00 | 0.00 |
| fit-002 | out-of-catalogue | 1.00 | 0.32/0.80 | 0.14/1.00 | - | - | 0.00 | 0.00 |
| fit-003 | out-of-catalogue | 1.00 | 0.60/0.60 | 0.40/1.00 | - | - | 0.00 | 0.00 |
| fit-004 | out-of-catalogue | 1.00 | 1.00/0.50 | 1.00/1.00 | - | - | 0.00 | 0.00 |
| fit-005 | out-of-catalogue | 1.00 | 0.61/0.90 | 0.64/1.00 | - | - | 0.00 | 0.00 |
| fit-006 | out-of-catalogue | 1.00 | 0.63/0.60 | 0.28/0.90 | - | - | 0.00 | 0.00 |
| fit-007 | out-of-catalogue | 1.00 | 0.73/1.00 | 0.40/1.00 | - | - | 0.00 | 0.00 |
| fit-008 | out-of-catalogue | 1.00 | 0.25/0.50 | 0.68/1.00 | - | - | 0.00 | 0.00 |
| fit-009 | catalogue-boundary | 1.00 | 0.45/0.80 | 0.32/0.53 | 1.00 | 0.50 | 0.00 | 2.00 |
| fit-010 | catalogue-boundary | 1.00 | 0.53/1.00 | 0.40/0.67 | 1.00 | 0.25 | 0.00 | 4.00 |
| fit-011 | catalogue-boundary | 1.00 | 0.53/0.80 | 0.57/1.00 | 1.00 | 0.75 | 0.00 | 3.40 |
| fit-012 | non-english | 1.00 | 0.93/1.00 | 0.63/1.00 | 1.00 | 0.63 | 0.00 | 2.80 |
| fit-013 | catalogue-boundary | 1.00 | 0.07/0.10 | 0.44/0.67 | 1.00 | 0.30 | 0.00 | 3.60 |
| fit-014 | catalogue-boundary | 1.00 | 0.00/0.00 | 0.20/0.33 | 0.20 | 0.10 | 0.00 | 1.60 |
