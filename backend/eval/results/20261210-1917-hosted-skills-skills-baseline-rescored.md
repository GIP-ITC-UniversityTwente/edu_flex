# Skill-suggestion eval run 20261210-1917-hosted-skills-skills-baseline-rescored

| setting | value |
|---|---|
| suite | skills |
| provider | hosted |
| model | UTM |
| repeats | 5 |
| cases | 20 |
| cases_sha | 2839bc12508b |
| git | d66dded+dirty |
| skill_match_threshold | 0.7 |
| rescored_from | 20261210-1917-hosted-skills-skills-baseline |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid reply rate (dict with a list of string skills) | 1.00 | 0.00 | 1.00 | 1.00 |
| off-schema rate (keys beyond the expected shape) | 0.50 | 0.00 | 0.50 | 0.50 |
| skills precision | 0.70 | 0.01 | 0.69 | 0.71 |
| skills recall | 0.82 | 0.02 | 0.79 | 0.85 |
| prerequisite precision (courses) | 0.66 | 0.04 | 0.62 | 0.72 |
| prerequisite recall (courses) | 0.80 | 0.02 | 0.77 | 0.82 |
| skills per reply | 5.05 | 0.04 | 5.00 | 5.10 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| LLM latency per request (s) | 0.60 | 0.02 | 0.57 | 0.61 |
| prompt tokens per request | 548.90 | 0.00 | 548.90 | 548.90 |
| completion tokens per request | 41.53 | 0.32 | 41.00 | 41.80 |

## Per case (mean over repeats)

| case | kind | valid | off-schema | skills P/R | prereq P/R | n skills |
|---|---|---|---|---|---|---|
| skill-c01 | course | 1.00 | 0.00 | 0.58/0.60 | 1.00/1.00 | 5.20 |
| skill-c02 | course | 1.00 | 0.00 | 0.77/1.00 | 1.00/0.67 | 5.20 |
| skill-c03 | course | 1.00 | 0.00 | 0.79/0.92 | 0.80/0.60 | 5.80 |
| skill-c04 | course | 1.00 | 0.00 | 0.68/1.00 | 0.93/0.67 | 5.00 |
| skill-c05 | course | 1.00 | 0.00 | 0.60/0.75 | 0.50/1.00 | 5.00 |
| skill-c06 | course | 1.00 | 0.00 | 1.00/1.00 | 0.00/1.00 | 5.00 |
| skill-c07 | course | 1.00 | 0.00 | 0.80/1.00 | 0.67/0.50 | 5.00 |
| skill-c08 | course | 1.00 | 0.00 | 0.40/0.67 | 1.00/1.00 | 5.00 |
| skill-c09 | course | 1.00 | 0.00 | 0.64/0.80 | 0.00/1.00 | 5.00 |
| skill-c10 | course | 1.00 | 0.00 | 0.64/0.80 | 0.70/0.53 | 5.00 |
| skill-p01 | profile | 1.00 | 1.00 | 0.80/0.67 | -/- | 5.00 |
| skill-p02 | profile | 1.00 | 1.00 | 0.61/0.64 | -/- | 5.20 |
| skill-p03 | profile | 1.00 | 1.00 | 0.60/0.60 | -/- | 5.00 |
| skill-p04 | profile | 1.00 | 1.00 | 0.80/1.00 | -/- | 5.00 |
| skill-p05 | profile | 1.00 | 1.00 | 0.80/0.80 | -/- | 5.00 |
| skill-p06 | profile | 1.00 | 1.00 | 0.80/0.80 | -/- | 5.00 |
| skill-p07 | profile | 1.00 | 1.00 | 0.80/0.96 | -/- | 5.00 |
| skill-p08 | profile | 1.00 | 1.00 | 0.80/1.00 | -/- | 5.00 |
| skill-p09 | profile | 1.00 | 1.00 | 0.52/0.65 | -/- | 4.60 |
| skill-p10 | profile | 1.00 | 1.00 | 0.60/0.75 | -/- | 5.00 |
