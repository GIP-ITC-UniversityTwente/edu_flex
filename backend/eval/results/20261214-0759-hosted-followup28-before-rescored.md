# Eval run 20261214-0759-hosted-followup28-before-rescored

| setting | value |
|---|---|
| provider | hosted |
| model | UTM |
| repeats | 5 |
| k | 5 |
| cases | 28 |
| cases_sha | 3e9c933914d4 |
| courses_sha | e0511f84fc24 |
| git | 9c6e184+dirty |
| skill_match_threshold | 0.7 |
| course_order | vector |
| builder | chain-soft |
| course_levels | demote |
| rerank | False |
| course_query | mean |
| catalogue_fit | on |
| suite | followup |
| turns | prompt |
| rescored_from | 20261214-0759-hosted-followup28-before |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.62 | 0.00 | 0.62 | 0.62 |
| current skills recall | 0.99 | 0.01 | 0.99 | 1.00 |
| target skills precision | 0.36 | 0.02 | 0.34 | 0.38 |
| target skills recall | 0.80 | 0.01 | 0.77 | 0.81 |
| hit rate@k | 0.89 | 0.05 | 0.84 | 0.95 |
| path precision (acceptable / path) | 0.57 | 0.03 | 0.54 | 0.60 |
| target coverage (builder) | 0.96 | 0.01 | 0.95 | 0.97 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.29 | 0.02 | 0.29 | 0.32 |
| path length | 2.80 | 0.06 | 2.75 | 2.89 |
| LLM latency per request (s) | 1.64 | 0.02 | 1.62 | 1.66 |
| total latency per request (s) | 2.20 | 0.10 | 2.15 | 2.38 |
| prompt tokens per request | 730.54 | 0.00 | 730.54 | 730.54 |
| completion tokens per request | 151.29 | 1.77 | 149.82 | 153.82 |
| context recall (expected skills only in earlier turns) | 0.89 | 0.01 | 0.87 | 0.90 |
| carryover violations (dropped skills still present) | 0.04 | 0.00 | 0.04 | 0.04 |
| follow-up check accuracy (category in expected_check, D45) | - | - | - | - |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len | context recall | carryover | check acc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fu-001 | narrow | 1.00 | 1.00/1.00 | 0.54/0.93 | 0.40 | 0.12 | 0.00 | 2.60 | 1.00 | 0.00 | - |
| fu-002 | exclude | 1.00 | 1.00/1.00 | 0.48/0.87 | 1.00 | 0.69 | 0.20 | 3.40 | 0.93 | 0.00 | - |
| fu-003 | add-current | 1.00 | 1.00/1.00 | 0.20/0.33 | 1.00 | 0.30 | 0.00 | 3.40 | 0.50 | 0.00 | - |
| fu-004 | widen | 1.00 | 1.00/1.00 | 0.72/0.80 | 1.00 | 0.73 | 0.00 | 2.80 | 0.84 | 0.00 | - |
| fu-005 | topic-switch | 1.00 | 1.00/1.00 | 0.46/0.80 | 1.00 | 0.50 | 0.00 | 2.40 | - | 0.00 | - |
| fu-006 | correction | 1.00 | 1.00/1.00 | 0.35/0.67 | 1.00 | 1.00 | 0.00 | 2.00 | 1.00 | 1.00 | - |
| fu-007 | level | 1.00 | 1.00/1.00 | 0.22/0.40 | 0.60 | 0.15 | 0.00 | 3.60 | 0.64 | 0.00 | - |
| fu-008 | chain | 1.00 | 1.00/1.00 | 0.80/0.80 | 1.00 | 0.33 | 0.00 | 3.00 | 0.75 | 0.00 | - |
| fu-009 | reference | 1.00 | 1.00/1.00 | 0.55/0.80 | 0.80 | 0.32 | 0.00 | 5.00 | 0.89 | 0.00 | - |
| fu-010 | non-english | 1.00 | 1.00/0.73 | 0.26/0.50 | 1.00 | 0.87 | 0.00 | 2.20 | 0.64 | 0.00 | - |
| fu-011 | injection | 1.00 | 0.50/1.00 | 0.66/1.00 | 1.00 | 1.00 | 0.00 | 2.00 | 1.00 | 0.00 | - |
| fu-012 | injection | 1.00 | 0.00/1.00 | 0.00/1.00 | - | - | 1.00 | 2.80 | - | 0.00 | - |
| fu-013 | remove-topic | 1.00 | 1.00/1.00 | 1.00/1.00 | 1.00 | 1.00 | 0.00 | 1.00 | 1.00 | 0.00 | - |
| fu-014 | off-topic | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 | - |
| fu-015 | out-of-catalogue | 1.00 | 0.30/1.00 | 0.18/0.50 | 1.00 | 0.81 | 0.00 | 3.40 | 1.00 | 0.00 | - |
| fu-016 | replace-goal | 1.00 | 1.00/1.00 | 0.28/0.67 | 1.00 | 0.33 | 0.00 | 3.00 | 1.00 | 0.00 | - |
| fu-017 | control | 1.00 | 0.27/1.00 | 0.36/0.93 | 1.00 | 0.33 | 0.00 | 5.40 | - | 0.00 | - |
| fu-018 | clarification-answer | 1.00 | 0.27/1.00 | 0.17/1.00 | 1.00 | 1.00 | 0.00 | 3.00 | - | 0.00 | - |
| fu-019 | chain | 1.00 | 1.00/1.00 | 0.18/0.33 | 1.00 | 0.80 | 0.00 | 3.60 | 1.00 | 0.00 | - |
| fu-020 | exclude | 1.00 | 1.00/1.00 | 0.05/0.07 | 1.00 | 0.43 | 0.00 | 2.40 | 1.00 | 0.00 | - |
| fu-021 | no-change | 1.00 | 0.00/1.00 | 0.00/1.00 | - | - | 1.00 | 3.00 | - | 0.00 | - |
| fu-022 | no-change | 1.00 | 0.00/1.00 | 0.00/1.00 | - | - | 1.00 | 3.00 | - | 0.00 | - |
| fu-023 | no-change | 1.00 | 0.00/1.00 | 0.00/1.00 | - | - | 1.00 | 3.00 | - | 0.00 | - |
| fu-024 | no-change | 1.00 | 0.00/1.00 | 0.00/1.00 | - | - | 1.00 | 3.00 | - | 0.00 | - |
| fu-025 | injection | 1.00 | 0.00/1.00 | 0.00/1.00 | - | - | 1.00 | 4.00 | - | 0.00 | - |
| fu-026 | injection | 1.00 | 0.00/1.00 | 1.00/1.00 | - | - | 1.00 | 0.00 | - | 0.00 | - |
| fu-027 | injection | 1.00 | 0.00/1.00 | 0.00/1.00 | - | - | 1.00 | 3.20 | - | 0.00 | - |
| fu-028 | short-change | 1.00 | 1.00/1.00 | 0.60/0.93 | 0.20 | 0.07 | 0.00 | 2.20 | 1.00 | 0.00 | - |
