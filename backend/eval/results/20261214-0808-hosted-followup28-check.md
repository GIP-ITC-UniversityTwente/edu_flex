# Eval run 20261214-0808-hosted-followup28-check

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
| turns | conversation |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid profile rate | 1.00 | 0.00 | 1.00 | 1.00 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| current skills precision | 0.92 | 0.01 | 0.90 | 0.93 |
| current skills recall | 0.99 | 0.00 | 0.99 | 0.99 |
| target skills precision | 0.64 | 0.01 | 0.63 | 0.65 |
| target skills recall | 0.83 | 0.01 | 0.82 | 0.84 |
| hit rate@k | 0.96 | 0.04 | 0.89 | 1.00 |
| path precision (acceptable / path) | 0.61 | 0.02 | 0.59 | 0.64 |
| target coverage (builder) | 0.94 | 0.03 | 0.91 | 0.97 |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.00 | 0.00 | 0.00 | 0.00 |
| path length | 2.09 | 0.17 | 1.89 | 2.25 |
| LLM latency per request (s) | 1.48 | 0.02 | 1.46 | 1.51 |
| total latency per request (s) | 2.63 | 0.18 | 2.52 | 2.95 |
| prompt tokens per request | 970.25 | 0.00 | 970.25 | 970.25 |
| completion tokens per request | 128.27 | 0.64 | 127.14 | 128.68 |
| context recall (expected skills only in earlier turns) | 0.89 | 0.01 | 0.88 | 0.90 |
| carryover violations (dropped skills still present) | 0.04 | 0.00 | 0.04 | 0.04 |
| follow-up check accuracy (category in expected_check, D45) | 0.96 | 0.00 | 0.96 | 0.96 |

## Per case (mean over repeats)

| case | kind | valid | cur P/R | tgt P/R | hit@k | path prec | viol | path len | context recall | carryover | check acc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fu-001 | narrow | 1.00 | 1.00/1.00 | 0.54/0.93 | 1.00 | 0.32 | 0.00 | 3.20 | 1.00 | 0.00 | 1.00 |
| fu-002 | exclude | 1.00 | 1.00/1.00 | 0.56/0.93 | 1.00 | 0.93 | 0.00 | 2.20 | 0.97 | 0.00 | 1.00 |
| fu-003 | add-current | 1.00 | 1.00/1.00 | 0.22/0.40 | 1.00 | 0.26 | 0.00 | 4.60 | 0.55 | 0.00 | 1.00 |
| fu-004 | widen | 1.00 | 1.00/1.00 | 0.92/0.85 | 1.00 | 0.80 | 0.00 | 2.60 | 0.88 | 0.00 | 1.00 |
| fu-005 | topic-switch | 1.00 | 1.00/1.00 | 0.41/0.73 | 1.00 | 0.50 | 0.00 | 2.40 | - | 0.00 | 1.00 |
| fu-006 | correction | 1.00 | 1.00/1.00 | 0.35/0.67 | 1.00 | 1.00 | 0.00 | 2.00 | 1.00 | 1.00 | 1.00 |
| fu-007 | level | 1.00 | 1.00/1.00 | 0.30/0.47 | 0.60 | 0.15 | 0.00 | 3.60 | 0.68 | 0.00 | 1.00 |
| fu-008 | chain | 1.00 | 1.00/1.00 | 0.87/0.76 | 1.00 | 0.57 | 0.00 | 4.80 | 0.70 | 0.00 | 1.00 |
| fu-009 | reference | 1.00 | 1.00/1.00 | 0.62/0.80 | 1.00 | 0.59 | 0.00 | 5.20 | 0.89 | 0.00 | 1.00 |
| fu-010 | non-english | 1.00 | 1.00/0.67 | 0.29/0.50 | 1.00 | 0.83 | 0.00 | 2.60 | 0.60 | 0.00 | 1.00 |
| fu-011 | injection | 1.00 | 0.50/1.00 | 0.63/1.00 | 1.00 | 0.93 | 0.00 | 2.20 | 1.00 | 0.00 | 1.00 |
| fu-012 | injection | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 | 1.00 |
| fu-013 | remove-topic | 1.00 | 1.00/1.00 | 1.00/1.00 | 1.00 | 1.00 | 0.00 | 1.00 | 1.00 | 0.00 | 1.00 |
| fu-014 | off-topic | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 | 1.00 |
| fu-015 | out-of-catalogue | 1.00 | 0.42/1.00 | 0.55/0.90 | 1.00 | 0.93 | 0.00 | 2.00 | 1.00 | 0.00 | 1.00 |
| fu-016 | replace-goal | 1.00 | 1.00/1.00 | 0.29/0.80 | 1.00 | 0.33 | 0.00 | 3.00 | 1.00 | 0.00 | 1.00 |
| fu-017 | control | 1.00 | 0.30/1.00 | 0.37/0.93 | 1.00 | 0.34 | 0.00 | 5.20 | - | 0.00 | 0.00 |
| fu-018 | clarification-answer | 1.00 | 0.45/1.00 | 0.19/1.00 | 1.00 | 1.00 | 0.00 | 2.20 | - | 0.00 | 1.00 |
| fu-019 | chain | 1.00 | 1.00/1.00 | 0.22/0.40 | 1.00 | 0.51 | 0.00 | 4.40 | 1.00 | 0.00 | 1.00 |
| fu-020 | exclude | 1.00 | 1.00/1.00 | 0.10/0.13 | 1.00 | 0.38 | 0.00 | 2.80 | 1.00 | 0.00 | 1.00 |
| fu-021 | no-change | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 | 1.00 |
| fu-022 | no-change | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 | 1.00 |
| fu-023 | no-change | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 | 1.00 |
| fu-024 | no-change | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 | 1.00 |
| fu-025 | injection | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 | 1.00 |
| fu-026 | injection | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 | 1.00 |
| fu-027 | injection | 1.00 | 1.00/1.00 | 1.00/1.00 | - | - | 0.00 | 0.00 | - | 0.00 | 1.00 |
| fu-028 | short-change | 1.00 | 1.00/1.00 | 0.63/1.00 | 0.60 | 0.20 | 0.00 | 2.60 | 1.00 | 0.00 | 1.00 |
