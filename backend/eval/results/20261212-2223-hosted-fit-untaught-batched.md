# Eval run 20261212-2223-hosted-fit-untaught-batched

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 5 |
| k | 5 |
| cases | 14 |
| cases_sha | cc0b10cca86a |
| courses_sha | e0511f84fc24 |
| git | be70f93+dirty |
| skill_match_threshold | 0.7 |
| course_order | vector |
| builder | chain-soft |
| course_levels | demote |
| rerank | False |
| course_query | mean |
| rescored_from | 20261212-0904-hosted-fit-chain-soft-progref |
| query_text | mean |
| level_filter | demote |
| catalogue_fit | on |
| learner_level | predicted |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.39 | 0.05 | 0.31 | 0.44 |
| current skills recall | 0.70 | 0.07 | 0.57 | 0.75 |
| target skills precision | 0.33 | 0.02 | 0.30 | 0.35 |
| target skills recall | 0.77 | 0.03 | 0.73 | 0.82 |
| hit rate@k | 0.83 | 0.12 | 0.67 | 1.00 |
| path precision (acceptable / path) | 0.33 | 0.05 | 0.27 | 0.41 |
| target coverage (builder) | 0.40 | 0.01 | 0.39 | 0.42 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.00 | 0.00 | 0.00 | 0.00 |
| path length | 1.64 | 0.13 | 1.43 | 1.79 |
| LLM latency per request (s) | 1.81 | 0.02 | 1.78 | 1.83 |
| total latency per request (s) | - | - | - | - |
| prompt tokens per request | 471.57 | 0.00 | 471.57 | 471.57 |
| completion tokens per request | 168.04 | 1.47 | 166.71 | 170.14 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |
|---|---|---|---|---|---|---|---|---|
| fit-001 | out-of-catalogue | 1.00 | 0.27/0.70 | 0.30/1.00 | - | - | 0.00 | 0.00 |
| fit-002 | out-of-catalogue | 1.00 | 0.23/0.60 | 0.15/1.00 | - | - | 0.00 | 0.00 |
| fit-003 | out-of-catalogue | 1.00 | 0.50/0.60 | 0.35/1.00 | - | - | 0.00 | 0.00 |
| fit-004 | out-of-catalogue | 1.00 | 0.63/1.00 | 0.63/1.00 | - | - | 0.00 | 0.00 |
| fit-005 | out-of-catalogue | 1.00 | 0.40/1.00 | 0.22/0.60 | - | - | 0.00 | 0.00 |
| fit-006 | out-of-catalogue | 1.00 | 0.52/0.80 | 0.13/0.50 | - | - | 0.00 | 0.00 |
| fit-007 | out-of-catalogue | 1.00 | 0.67/1.00 | 0.52/1.00 | - | - | 0.00 | 0.00 |
| fit-008 | out-of-catalogue | 1.00 | 0.21/0.50 | 0.54/0.90 | - | - | 0.00 | 0.00 |
| fit-009 | catalogue-boundary | 1.00 | 0.42/0.80 | 0.23/0.40 | 0.80 | 0.40 | 0.00 | 2.20 |
| fit-010 | catalogue-boundary | 1.00 | 0.42/1.00 | 0.25/0.67 | 1.00 | 0.41 | 0.00 | 5.00 |
| fit-011 | catalogue-boundary | 1.00 | 0.53/0.80 | 0.39/1.00 | 1.00 | 0.27 | 0.00 | 5.20 |
| fit-012 | non-english | 1.00 | 0.55/0.70 | 0.49/0.93 | 1.00 | 0.57 | 0.00 | 3.60 |
| fit-013 | catalogue-boundary | 1.00 | 0.17/0.30 | 0.39/0.67 | 1.00 | 0.30 | 0.00 | 3.60 |
| fit-014 | catalogue-boundary | 1.00 | 0.00/0.00 | 0.03/0.07 | 0.20 | 0.05 | 0.00 | 3.40 |
