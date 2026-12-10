# Skill-suggestion eval run 20261210-2023-hosted-skills-profile-prompt-cleanup

| setting | value |
|---|---|
| suite | skills |
| provider | hosted |
| model | UTM |
| repeats | 5 |
| cases | 20 |
| cases_sha | 2839bc12508b |
| git | 033ba55+dirty |
| skill_match_threshold | 0.7 |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid reply rate (dict with a list of string skills) | 1.00 | 0.00 | 1.00 | 1.00 |
| off-schema rate (keys beyond the expected shape) | 0.00 | 0.00 | 0.00 | 0.00 |
| skills precision | 0.73 | 0.03 | 0.68 | 0.75 |
| skills recall | 0.84 | 0.02 | 0.82 | 0.86 |
| prerequisite precision (courses) | 0.65 | 0.02 | 0.62 | 0.68 |
| prerequisite recall (courses) | 0.82 | 0.03 | 0.79 | 0.86 |
| skills per reply | 5.03 | 0.04 | 5.00 | 5.10 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| LLM latency per request (s) | 0.56 | 0.03 | 0.55 | 0.61 |
| prompt tokens per request | 457.15 | 0.00 | 457.15 | 457.15 |
| completion tokens per request | 35.69 | 0.34 | 35.50 | 36.30 |

## Per case (mean over repeats)

| case | kind | valid | off-schema | skills P/R | prereq P/R | n skills |
|---|---|---|---|---|---|---|
| skill-c01 | course | 1.00 | 0.00 | 0.60/0.60 | 1.00/1.00 | 5.00 |
| skill-c02 | course | 1.00 | 0.00 | 0.69/1.00 | 1.00/0.67 | 5.80 |
| skill-c03 | course | 1.00 | 0.00 | 0.83/1.00 | 0.87/0.65 | 6.00 |
| skill-c04 | course | 1.00 | 0.00 | 0.76/1.00 | 1.00/0.93 | 5.00 |
| skill-c05 | course | 1.00 | 0.00 | 0.60/0.75 | 0.50/1.00 | 5.00 |
| skill-c06 | course | 1.00 | 0.00 | 1.00/1.00 | 0.00/1.00 | 5.00 |
| skill-c07 | course | 1.00 | 0.00 | 0.80/1.00 | 0.67/0.50 | 5.00 |
| skill-c08 | course | 1.00 | 0.00 | 0.44/0.80 | 1.00/1.00 | 5.00 |
| skill-c09 | course | 1.00 | 0.00 | 0.60/0.75 | 0.00/1.00 | 5.00 |
| skill-c10 | course | 1.00 | 0.00 | 0.65/0.85 | 0.47/0.47 | 5.20 |
| skill-p01 | profile | 1.00 | 0.00 | 1.00/0.83 | -/- | 5.00 |
| skill-p02 | profile | 1.00 | 0.00 | 0.67/0.80 | -/- | 6.00 |
| skill-p03 | profile | 1.00 | 0.00 | 0.75/0.60 | -/- | 4.00 |
| skill-p04 | profile | 1.00 | 0.00 | 0.80/1.00 | -/- | 5.00 |
| skill-p05 | profile | 1.00 | 0.00 | 0.76/0.76 | -/- | 5.00 |
| skill-p06 | profile | 1.00 | 0.00 | 0.80/0.80 | -/- | 5.00 |
| skill-p07 | profile | 1.00 | 0.00 | 0.92/1.00 | -/- | 4.40 |
| skill-p08 | profile | 1.00 | 0.00 | 0.84/1.00 | -/- | 5.00 |
| skill-p09 | profile | 1.00 | 0.00 | 0.58/0.70 | -/- | 4.80 |
| skill-p10 | profile | 1.00 | 0.00 | 0.51/0.55 | -/- | 4.40 |
