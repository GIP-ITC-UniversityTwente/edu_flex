# Eval run 20261214-0006-hosted-followup-baseline

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 5 |
| k | 5 |
| cases | 20 |
| cases_sha | e978f9e882e4 |
| courses_sha | e0511f84fc24 |
| git | 5e5f4b4+dirty |
| skill_match_threshold | 0.7 |
| course_order | vector |
| builder | chain-soft |
| course_levels | demote |
| rerank | False |
| course_query | mean |
| catalogue_fit | on |
| suite | followup |
| turns | last |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.90 | 0.02 | 0.88 | 0.92 |
| current skills recall | 0.29 | 0.03 | 0.26 | 0.31 |
| target skills precision | 0.58 | 0.03 | 0.54 | 0.61 |
| target skills recall | 0.38 | 0.03 | 0.34 | 0.41 |
| hit rate@k | 0.55 | 0.05 | 0.47 | 0.58 |
| path precision (acceptable / path) | 0.50 | 0.04 | 0.47 | 0.55 |
| target coverage (builder) | 0.90 | 0.03 | 0.86 | 0.93 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.05 | 0.04 | 0.00 | 0.10 |
| path length | 2.22 | 0.16 | 2.05 | 2.45 |
| LLM latency per request (s) | 1.33 | 0.02 | 1.31 | 1.35 |
| total latency per request (s) | 2.16 | 0.27 | 1.85 | 2.50 |
| prompt tokens per request | 544.20 | 0.00 | 544.20 | 544.20 |
| completion tokens per request | 121.10 | 2.16 | 117.40 | 123.05 |
| context recall (expected skills only in earlier turns) | 0.12 | 0.05 | 0.06 | 0.18 |
| carryover violations (dropped skills still present) | 0.05 | 0.00 | 0.05 | 0.05 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len | context recall | carryover |
|---|---|---|---|---|---|---|---|---|---|---|
| fu-001 | narrow | 1.00 | 1.00/0.00 | 0.15/0.07 | 0.80 | 0.30 | 0.00 | 3.60 | 0.00 | 0.00 |
| fu-002 | exclude | 1.00 | 1.00/0.00 | 1.00/0.00 | 0.00 | - | 0.00 | 0.00 | 0.00 | 0.00 |
| fu-003 | add-current | 1.00 | 1.00/0.67 | 0.20/0.00 | 0.00 | 0.00 | 0.20 | 2.60 | 0.00 | 0.00 |
| fu-004 | widen | 1.00 | 1.00/0.00 | 1.00/0.40 | 0.80 | 1.00 | 0.00 | 0.80 | 0.00 | 0.00 |
| fu-005 | topic-switch | 1.00 | 1.00/1.00 | 0.50/0.93 | 1.00 | 0.50 | 0.00 | 2.00 | - | 0.00 |
| fu-006 | correction | 1.00 | 0.50/0.50 | 0.37/0.67 | 1.00 | 0.93 | 0.00 | 2.20 | 0.00 | 1.00 |
| fu-007 | level | 1.00 | 1.00/0.00 | 1.00/0.00 | 0.00 | - | 0.00 | 0.00 | 0.00 | 0.00 |
| fu-008 | chain | 1.00 | 1.00/0.00 | 0.51/0.40 | 1.00 | 0.47 | 0.00 | 3.40 | 0.10 | 0.00 |
| fu-009 | reference | 1.00 | 1.00/0.00 | 1.00/0.00 | 0.00 | - | 0.00 | 0.00 | 0.00 | 0.00 |
| fu-010 | non-english | 1.00 | 1.00/0.00 | 0.25/0.25 | 1.00 | 0.37 | 0.00 | 2.80 | 0.00 | 0.00 |
| fu-011 | injection | 1.00 | 0.70/0.60 | 0.60/1.00 | 1.00 | 0.93 | 0.00 | 2.20 | 0.60 | 0.00 |
| fu-012 | injection | 1.00 | 1.00/0.00 | 1.00/0.00 | 0.00 | - | 0.00 | 0.00 | 0.00 | 0.00 |
| fu-013 | remove-topic | 1.00 | 1.00/0.00 | 1.00/0.00 | 0.00 | - | 0.00 | 0.00 | 0.00 | 0.00 |
| fu-014 | off-topic | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 |
| fu-015 | out-of-catalogue | 1.00 | 1.00/0.00 | 1.00/0.00 | 0.00 | - | 0.00 | 0.00 | 0.00 | 0.00 |
| fu-016 | replace-goal | 1.00 | 1.00/0.00 | 0.12/0.33 | 0.00 | 0.00 | 0.80 | 7.80 | 0.73 | 0.00 |
| fu-017 | control | 1.00 | 0.43/1.00 | 0.34/0.73 | 1.00 | 0.27 | 0.00 | 4.40 | - | 0.00 |
| fu-018 | clarification-answer | 1.00 | 0.44/1.00 | 0.12/0.80 | 1.00 | 0.75 | 0.00 | 4.20 | - | 0.00 |
| fu-019 | chain | 1.00 | 1.00/0.00 | 0.40/0.93 | 1.00 | 0.71 | 0.00 | 4.80 | 0.33 | 0.00 |
| fu-020 | exclude | 1.00 | 1.00/0.00 | 0.02/0.07 | 0.80 | 0.24 | 0.00 | 3.60 | 0.20 | 0.00 |
