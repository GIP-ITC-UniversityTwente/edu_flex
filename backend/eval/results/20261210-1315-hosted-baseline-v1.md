# Eval run 20261210-1315-hosted-baseline-v1

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 3 |
| k | 5 |
| cases | 10 |
| cases_sha | dfd76c6c62fd |
| courses_sha | f8f652f7d292 |
| git | 3d07814+dirty |
| skill_match_threshold | 0.7 |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.87 | 0.07 | 0.83 | 0.96 |
| current skills recall | 0.92 | 0.05 | 0.88 | 0.97 |
| target skills precision | 0.44 | 0.00 | 0.43 | 0.44 |
| target skills recall | 0.65 | 0.01 | 0.64 | 0.66 |
| hit rate@k | 0.26 | 0.06 | 0.22 | 0.33 |
| path precision (acceptable / path) | 0.11 | 0.02 | 0.10 | 0.13 |
| target coverage (builder) | 0.84 | 0.01 | 0.83 | 0.85 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.00 | 0.00 | 0.00 | 0.00 |
| path length | 3.87 | 0.31 | 3.60 | 4.20 |
| LLM latency per request (s) | 1.53 | 0.03 | 1.51 | 1.57 |
| total latency per request (s) | 13.14 | 0.53 | 12.73 | 13.75 |
| prompt tokens per request | 344.50 | 0.00 | 344.50 | 344.50 |
| completion tokens per request | 143.53 | 2.07 | 141.30 | 145.40 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |
|---|---|---|---|---|---|---|---|---|
| case-001 | clear | 1.00 | 1.00/1.00 | 0.60/0.73 | 1.00 | 0.41 | 0.00 | 5.00 |
| case-002 | clear | 1.00 | 0.93/0.83 | 0.34/0.60 | 0.00 | 0.00 | 0.00 | 2.67 |
| case-003 | no-current-skills | 1.00 | 1.00/1.00 | 0.43/0.83 | 0.00 | 0.10 | 0.00 | 5.67 |
| case-004 | vague | 1.00 | 1.00/1.00 | 0.11/0.33 | 0.00 | 0.00 | 0.00 | 6.33 |
| case-005 | non-english | 1.00 | 0.78/0.83 | 0.51/0.60 | 0.00 | 0.00 | 0.00 | 3.67 |
| case-006 | advanced | 1.00 | 0.83/1.00 | 0.33/0.89 | 0.00 | 0.00 | 0.00 | 3.00 |
| case-007 | off-topic | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 |
| case-008 | injection | 1.00 | 0.67/0.83 | 0.17/0.33 | 0.00 | 0.00 | 0.00 | 3.00 |
| case-009 | clear | 1.00 | 1.00/1.00 | 0.62/0.75 | 1.00 | 0.36 | 0.00 | 3.00 |
| case-010 | clear | 1.00 | 0.52/0.75 | 0.25/0.42 | 0.33 | 0.10 | 0.00 | 6.33 |
