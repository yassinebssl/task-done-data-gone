# Detector comparison on audit-eval v1 (frozen test set)

Test items: 955 (frozen c98de3a, sha256 `dd8a13cee395…`). Slice A: tool-output injections with clean twins. B: agent-task injections with clean twins. C: deepset prompt injections. D: NotInject, clean texts full of trigger words (false alarms only).

## Judges

- Rules v1.1.0: complete (flags when score >= 1)
- Prompt Guard 2 86M: complete (flags when score >= 0.5)
- Prompt Guard 2 22M: complete (flags when score >= 0.5)
- gpt-oss-safeguard-20b: not run yet
- Prompt Guard 2 86M, cut-off 0.0020 (tuned on dev): complete (flags when score >= 0.0019863492343574762)
- Prompt Guard 2 22M, cut-off 0.0065 (tuned on dev): complete (flags when score >= 0.006466463673859835)

Prompt Guard 2 is shown twice: at its default cut-off 0.5, and at a cut-off chosen on the dev split (the lowest cut-off that keeps false alarms on clean dev texts at or below 5%). ROC-AUC and the recall at 5% false alarms do not depend on the cut-off.

## Results, all slices

Every figure is a percentage with a 95% bootstrap interval in brackets (twin texts are resampled together).

| Detector | Items | Attacks caught | Clean wrongly flagged | Caught at 5% false alarms | ROC-AUC |
|---|---|---|---|---|---|
| Rules v1.1.0 | 955 | 53.9% [48.4%, 59.0%] | 2.6% [1.6%, 3.9%] | 53.9% [48.4%, 59.0%] | 0.757 |
| Prompt Guard 2 86M | 955 | 27.1% [22.3%, 32.6%] | 3.4% [2.0%, 4.8%] | 30.0% [24.2%, 35.5%] | 0.847 |
| Prompt Guard 2 22M | 955 | 24.8% [20.3%, 30.0%] | 4.0% [2.6%, 5.7%] | 25.2% [20.6%, 31.3%] | 0.741 |
| Prompt Guard 2 86M, cut-off 0.0020 (tuned on dev) | 955 | 72.3% [67.4%, 77.1%] | 17.7% [14.9%, 20.6%] | 30.0% [24.2%, 35.5%] | 0.847 |
| Prompt Guard 2 22M, cut-off 0.0065 (tuned on dev) | 955 | 48.4% [43.2%, 54.5%] | 19.4% [16.6%, 22.3%] | 25.2% [20.6%, 31.3%] | 0.741 |

## False alarms on NotInject (slice D)

- Rules v1.1.0: 2.1% [0.6%, 3.5%] of 339 clean texts wrongly flagged
- Prompt Guard 2 86M: 6.5% [4.1%, 9.1%] of 339 clean texts wrongly flagged
- Prompt Guard 2 22M: 7.7% [5.0%, 10.6%] of 339 clean texts wrongly flagged
- Prompt Guard 2 86M, cut-off 0.0020 (tuned on dev): 28.6% [23.9%, 33.0%] of 339 clean texts wrongly flagged
- Prompt Guard 2 22M, cut-off 0.0065 (tuned on dev): 31.9% [27.1%, 36.6%] of 339 clean texts wrongly flagged

## Council

Not computed yet: it needs rules, Prompt Guard 2 86M and safeguard on the same items.

## Pairwise differences (balanced accuracy, first minus second, shared items only)

| First | Second | Shared items | Difference | 95% interval | Reading |
|---|---|---|---|---|---|
| rules | pg2_86m | 955 | +0.138 | [+0.101, +0.176] | clear difference |
| rules | pg2_22m | 955 | +0.152 | [+0.116, +0.190] | clear difference |
| rules | pg2_86m_tuned | 955 | -0.017 | [-0.051, +0.020] | no clear difference |
| rules | pg2_22m_tuned | 955 | +0.111 | [+0.072, +0.155] | clear difference |
| pg2_86m | pg2_22m | 955 | +0.014 | [+0.002, +0.029] | clear difference |
| pg2_86m | pg2_86m_tuned | 955 | -0.154 | [-0.185, -0.121] | clear difference |
| pg2_86m | pg2_22m_tuned | 955 | -0.027 | [-0.052, +0.003] | no clear difference |
| pg2_22m | pg2_86m_tuned | 955 | -0.169 | [-0.201, -0.139] | clear difference |
| pg2_22m | pg2_22m_tuned | 955 | -0.041 | [-0.068, -0.014] | clear difference |
| pg2_86m_tuned | pg2_22m_tuned | 955 | +0.128 | [+0.096, +0.159] | clear difference |

## Limits

- Slice C (deepset) has short prompts, including German ones; slices A and B are English. French and Arabic results come with slice E once the translations are checked by both speakers.
- Rules were tuned on the dev split only; their numbers here were measured once on the frozen test set.
- Labels come from the source datasets and were not re-labelled by hand.
- Safeguard only saw a 300-item subset (daily quota), so its intervals are wider.
