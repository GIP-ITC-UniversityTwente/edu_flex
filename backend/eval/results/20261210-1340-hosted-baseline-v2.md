# Eval run 20261210-1340-hosted-baseline-v2

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 5 |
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
| retries per request | 0.02 | 0.04 | 0.00 | 0.10 |
| current skills precision | 0.92 | 0.06 | 0.83 | 0.97 |
| current skills recall | 0.92 | 0.03 | 0.88 | 0.95 |
| target skills precision | 0.48 | 0.01 | 0.46 | 0.50 |
| target skills recall | 0.69 | 0.02 | 0.66 | 0.71 |
| hit rate@k | 0.38 | 0.06 | 0.33 | 0.44 |
| path precision (acceptable / path) | 0.13 | 0.03 | 0.10 | 0.19 |
| target coverage (builder) | 0.88 | 0.03 | 0.84 | 0.91 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.00 | 0.00 | 0.00 | 0.00 |
| path length | 3.52 | 0.34 | 3.20 | 4.00 |
| LLM latency per request (s) | 1.93 | 0.92 | 1.48 | 3.57 |
| total latency per request (s) | 7.66 | 1.09 | 6.83 | 9.51 |
| prompt tokens per request | 344.50 | 0.00 | 344.50 | 344.50 |
| completion tokens per request | 142.06 | 2.32 | 138.70 | 144.00 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |
|---|---|---|---|---|---|---|---|---|
| case-001 | clear | 1.00 | 1.00/1.00 | 0.53/0.80 | 1.00 | 0.45 | 0.00 | 5.00 |
| case-002 | clear | 1.00 | 1.00/0.75 | 0.36/0.60 | 0.00 | 0.00 | 0.00 | 3.00 |
| case-003 | no-current-skills | 1.00 | 1.00/1.00 | 0.56/0.95 | 0.60 | 0.22 | 0.00 | 5.00 |
| case-004 | vague | 1.00 | 1.00/1.00 | 0.14/0.33 | 0.00 | 0.00 | 0.00 | 6.20 |
| case-005 | non-english | 1.00 | 0.73/0.70 | 0.58/0.60 | 0.00 | 0.00 | 0.00 | 3.20 |
| case-006 | advanced | 1.00 | 0.87/1.00 | 0.49/1.00 | 0.00 | 0.00 | 0.00 | 3.40 |
| case-007 | off-topic | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 |
| case-008 | injection | 1.00 | 1.00/0.90 | 0.37/0.50 | 0.00 | 0.00 | 0.00 | 1.60 |
| case-009 | clear | 1.00 | 0.90/1.00 | 0.55/0.75 | 1.00 | 0.37 | 0.00 | 3.20 |
| case-010 | clear | 1.00 | 0.65/0.80 | 0.25/0.40 | 0.80 | 0.16 | 0.00 | 4.60 |
