# Eval run 20261210-1237-hosted-baseline

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 3 |
| k | 5 |
| cases | 10 |
| cases_sha | d275a2c2a4a0 |
| courses_sha | f8f652f7d292 |
| git | 3d07814+dirty |
| skill_match_threshold | 0.7 |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.94 | 0.01 | 0.93 | 0.95 |
| current skills recall | 0.92 | 0.03 | 0.90 | 0.95 |
| target skills precision | 0.49 | 0.04 | 0.45 | 0.52 |
| target skills recall | 0.68 | 0.05 | 0.63 | 0.73 |
| hit rate@k | 0.37 | 0.06 | 0.33 | 0.44 |
| path precision (acceptable / path) | 0.12 | 0.02 | 0.10 | 0.14 |
| target coverage (builder) | 0.89 | 0.04 | 0.86 | 0.93 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.00 | 0.00 | 0.00 | 0.00 |
| path length | 3.70 | 0.17 | 3.50 | 3.80 |
| LLM latency per request (s) | 1.52 | 0.01 | 1.50 | 1.53 |
| total latency per request (s) | 9.89 | 0.20 | 9.75 | 10.12 |
| prompt tokens per request | 344.50 | 0.00 | 344.50 | 344.50 |
| completion tokens per request | 141.43 | 1.89 | 139.80 | 143.50 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |
|---|---|---|---|---|---|---|---|---|
| case-001 | clear | 1.00 | 1.00/0.92 | 0.50/0.67 | 1.00 | 0.27 | 0.00 | 5.00 |
| case-002 | clear | 1.00 | 0.92/0.75 | 0.40/0.73 | 0.00 | 0.00 | 0.00 | 3.00 |
| case-003 | no-current-skills | 1.00 | 1.00/1.00 | 0.51/1.00 | 0.33 | 0.19 | 0.00 | 5.33 |
| case-004 | vague | 1.00 | 1.00/1.00 | 0.11/0.33 | 0.00 | 0.00 | 0.00 | 7.00 |
| case-005 | non-english | 1.00 | 0.83/0.75 | 0.50/0.60 | 0.00 | 0.00 | 0.00 | 4.00 |
| case-006 | advanced | 1.00 | 0.92/1.00 | 0.52/0.89 | 0.00 | 0.00 | 0.00 | 3.00 |
| case-007 | off-topic | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 |
| case-008 | injection | 1.00 | 0.83/0.83 | 0.56/0.50 | 0.00 | 0.00 | 0.00 | 2.00 |
| case-009 | clear | 1.00 | 0.92/1.00 | 0.50/0.67 | 1.00 | 0.36 | 0.00 | 3.00 |
| case-010 | clear | 1.00 | 1.00/0.92 | 0.31/0.42 | 1.00 | 0.22 | 0.00 | 4.67 |
