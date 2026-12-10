# Eval run 20261210-1237-ollama-baseline

| setting | value |
|---|---|
| provider | ollama |
| model | ministral-3:14b-instruct-2512-q4_K_M |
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
| current skills precision | 0.70 | 0.05 | 0.65 | 0.74 |
| current skills recall | 0.79 | 0.01 | 0.78 | 0.80 |
| target skills precision | 0.31 | 0.04 | 0.27 | 0.34 |
| target skills recall | 0.65 | 0.06 | 0.58 | 0.69 |
| hit rate@k | 0.33 | 0.00 | 0.33 | 0.33 |
| path precision (acceptable / path) | 0.09 | 0.03 | 0.06 | 0.12 |
| target coverage (builder) | 0.85 | 0.03 | 0.82 | 0.88 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.20 | 0.00 | 0.20 | 0.20 |
| path length | 4.90 | 0.20 | 4.70 | 5.10 |
| LLM latency per request (s) | 67.66 | 3.07 | 64.50 | 70.62 |
| total latency per request (s) | 74.74 | 2.98 | 71.41 | 77.18 |
| prompt tokens per request | 874.70 | 0.00 | 874.70 | 874.70 |
| completion tokens per request | 172.80 | 1.00 | 171.80 | 173.80 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len |
|---|---|---|---|---|---|---|---|---|
| case-001 | clear | 1.00 | 1.00/0.83 | 0.37/0.60 | 1.00 | 0.16 | 0.00 | 6.67 |
| case-002 | clear | 1.00 | 0.93/0.83 | 0.25/0.67 | 0.00 | 0.00 | 0.00 | 4.00 |
| case-003 | no-current-skills | 1.00 | 0.67/1.00 | 0.24/0.83 | 0.00 | 0.12 | 0.00 | 7.00 |
| case-004 | vague | 1.00 | 1.00/1.00 | 0.13/0.56 | 0.00 | 0.04 | 0.00 | 9.33 |
| case-005 | non-english | 1.00 | 0.00/0.00 | 0.15/0.27 | 0.00 | 0.00 | 0.00 | 5.33 |
| case-006 | advanced | 1.00 | 0.70/1.00 | 0.19/0.56 | 0.00 | 0.00 | 0.00 | 2.67 |
| case-007 | off-topic | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 |
| case-008 | injection | 1.00 | 0.50/0.50 | 0.36/1.00 | 0.00 | 0.00 | 2.00 | 4.00 |
| case-009 | clear | 1.00 | 0.75/1.00 | 0.34/0.92 | 1.00 | 0.26 | 0.00 | 5.33 |
| case-010 | clear | 1.00 | 0.43/0.75 | 0.04/0.08 | 1.00 | 0.22 | 0.00 | 4.67 |
