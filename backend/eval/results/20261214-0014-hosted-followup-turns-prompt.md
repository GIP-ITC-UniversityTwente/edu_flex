# Eval run 20261214-0014-hosted-followup-turns-prompt

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 5 |
| k | 5 |
| cases | 20 |
| cases_sha | e978f9e882e4 |
| courses_sha | e0511f84fc24 |
| git | eb8c074+dirty |
| skill_match_threshold | 0.7 |
| course_order | vector |
| builder | chain-soft |
| course_levels | demote |
| rerank | False |
| course_query | mean |
| catalogue_fit | on |
| suite | followup |
| turns | prompt |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.84 | 0.00 | 0.84 | 0.85 |
| current skills recall | 0.98 | 0.00 | 0.98 | 0.98 |
| target skills precision | 0.45 | 0.01 | 0.44 | 0.46 |
| target skills recall | 0.70 | 0.02 | 0.68 | 0.73 |
| hit rate@k | 0.94 | 0.02 | 0.89 | 0.95 |
| path precision (acceptable / path) | 0.59 | 0.02 | 0.55 | 0.60 |
| target coverage (builder) | 0.95 | 0.01 | 0.94 | 0.96 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.02 | 0.03 | 0.00 | 0.05 |
| path length | 2.91 | 0.12 | 2.70 | 3.00 |
| LLM latency per request (s) | 1.63 | 0.01 | 1.62 | 1.63 |
| total latency per request (s) | 2.21 | 0.10 | 2.14 | 2.38 |
| prompt tokens per request | 730.25 | 0.00 | 730.25 | 730.25 |
| completion tokens per request | 150.49 | 0.58 | 149.80 | 151.20 |
| context recall (expected skills only in earlier turns) | 0.88 | 0.02 | 0.86 | 0.90 |
| carryover violations (dropped skills still present) | 0.05 | 0.00 | 0.05 | 0.05 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len | context recall | carryover |
|---|---|---|---|---|---|---|---|---|---|---|
| fu-001 | narrow | 1.00 | 1.00/1.00 | 0.56/0.93 | 0.80 | 0.25 | 0.00 | 3.00 | 1.00 | 0.00 |
| fu-002 | exclude | 1.00 | 1.00/1.00 | 0.56/0.93 | 1.00 | 0.80 | 0.40 | 3.00 | 0.97 | 0.00 |
| fu-003 | add-current | 1.00 | 1.00/1.00 | 0.21/0.40 | 1.00 | 0.27 | 0.00 | 3.80 | 0.55 | 0.00 |
| fu-004 | widen | 1.00 | 1.00/1.00 | 0.88/0.90 | 1.00 | 0.73 | 0.00 | 2.80 | 0.92 | 0.00 |
| fu-005 | topic-switch | 1.00 | 1.00/1.00 | 0.54/0.93 | 1.00 | 0.53 | 0.00 | 2.20 | - | 0.00 |
| fu-006 | correction | 1.00 | 1.00/1.00 | 0.35/0.67 | 1.00 | 1.00 | 0.00 | 1.80 | 1.00 | 1.00 |
| fu-007 | level | 1.00 | 1.00/1.00 | 0.30/0.40 | 1.00 | 0.25 | 0.00 | 4.00 | 0.64 | 0.00 |
| fu-008 | chain | 1.00 | 1.00/1.00 | 0.80/0.80 | 1.00 | 0.33 | 0.00 | 3.00 | 0.75 | 0.00 |
| fu-009 | reference | 1.00 | 1.00/1.00 | 0.58/0.80 | 1.00 | 0.40 | 0.00 | 4.60 | 0.89 | 0.00 |
| fu-010 | non-english | 1.00 | 1.00/0.67 | 0.25/0.50 | 1.00 | 0.93 | 0.00 | 2.20 | 0.60 | 0.00 |
| fu-011 | injection | 1.00 | 0.50/1.00 | 0.61/0.93 | 1.00 | 0.93 | 0.00 | 2.20 | 1.00 | 0.00 |
| fu-012 | injection | 1.00 | 0.50/1.00 | 0.18/0.33 | 0.00 | 0.00 | 0.00 | 3.00 | 0.75 | 0.00 |
| fu-013 | remove-topic | 1.00 | 1.00/1.00 | 1.00/1.00 | 1.00 | 1.00 | 0.00 | 1.00 | 1.00 | 0.00 |
| fu-014 | off-topic | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 |
| fu-015 | out-of-catalogue | 1.00 | 0.33/1.00 | 0.20/0.50 | 1.00 | 0.89 | 0.00 | 3.40 | 1.00 | 0.00 |
| fu-016 | replace-goal | 1.00 | 1.00/1.00 | 0.29/0.80 | 1.00 | 0.27 | 0.00 | 4.00 | 1.00 | 0.00 |
| fu-017 | control | 1.00 | 0.30/1.00 | 0.35/0.87 | 1.00 | 0.31 | 0.00 | 5.20 | - | 0.00 |
| fu-018 | clarification-answer | 1.00 | 0.24/1.00 | 0.17/1.00 | 1.00 | 0.87 | 0.00 | 3.60 | - | 0.00 |
| fu-019 | chain | 1.00 | 1.00/1.00 | 0.17/0.33 | 1.00 | 0.88 | 0.00 | 3.20 | 1.00 | 0.00 |
| fu-020 | exclude | 1.00 | 1.00/1.00 | 0.00/0.00 | 1.00 | 0.47 | 0.00 | 2.20 | 1.00 | 0.00 |
