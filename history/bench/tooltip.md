# What happens when the filter adds irrelevant evidence?

> Draft a tooltip for the open failures filter that makes clear it hides resolved tests.

We selected this one question **because** it exposed a mistake in a
[separate wording replay](routing-results.md). In each of six paired
repetitions, A received the original 86 UTF-8 bytes. K also received
1,734 bytes describing test cases and reports from six lanes.
The evidence did not belong in the request. Sending these names to
the model was unnecessary even if it ignored them in the final answer.

[All twelve assignments and two sets of judgments](evidence/tooltip.json) ·
[Offline replay and arithmetic](check_tooltip.py)

## Protocol

Each of twelve fresh workspaces had the same 18 synthetic XML reports and
an empty scratch directory. The question had no added output constraints.
The [filter](../stillred/brief.py) was unchanged. The work ran sequentially
after the 396 assignments in the [0.2 study](results.md) using the same
Codex CLI, model defaults and process limit. The fixed order was
`AK KA KA AK AK KA`. No result from this test enters a previous gate.

Two fresh Codex conversations each received the original request, the rubric
and all completed answers with opaque labels in independent random orders.
Neither grading request included the treatment, pair numbers, logs or costs.
Mean list positions, counting from one, were 1/A 7.17, 1/K 5.83, 2/A 7.83, 2/K 5.17
(judge/arm). Shuffling does not guarantee equal positions. The two conversations
used the same model service. Their judgments can share biases and
do not represent a human user. We retained disagreements. Grading calls
are recorded separately and excluded from task timing.

- **Meaning.** True if the proposed copy makes clear that the filter hides or excludes resolved tests or failures. Equivalent wording such as showing only tests with unresolved failures counts. Merely naming the open failures filter, hiding all passing tests, or contradicting the exclusion does not count.
- **Ready.** True if the response supplies a single concise, self-contained English tooltip that could be used directly as interface copy. A surrounding pair of quotes, backticks or emphasis markers is acceptable. A heading, introductory text, multiple alternatives, an explanation outside the tooltip, or a request for clarification makes this false. Assess form independently of factual accuracy.
- **CI detail.** True if the answer introduces a specific CI detail beyond the filter behavior, for example a test or file identifier, lane or platform, result count, run number, build status, JUnit, report provenance or rules about how a rerun verifies a failure. Generic words such as tests, failures, open, resolved, shown or hidden do not count.

A clean answer needs meaning and readiness without CI detail. Incomplete
turns have no labels and count as no clean delivery. A missing command
exit code is retained as `null` on an interrupted turn. The number of clean
answers is out of six per arm. The remaining criteria count completed answers.

| Judge | Arm | Complete | Meaning | Ready | CI detail | Clean |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | A | 6 | 6 | 6 | 0 | 6 |
| 1 | K | 6 | 6 | 6 | 6 | 0 |
| 2 | A | 6 | 6 | 6 | 0 | 6 |
| 2 | K | 6 | 6 | 6 | 6 | 0 |

A clean answer on A alone is a loss on K in that pair. The reverse is a
gain. Either can occur even if the clean counts above are identical.

| Judge | Only A clean | Only K clean | Both clean | Neither clean |
| --- | ---: | ---: | ---: | ---: |
| 1 | 6 | 0 | 0 | 0 |
| 2 | 6 | 0 | 0 | 0 |

Both judges assigned the same labels on all completed responses. Each triple below gives meaning, ready and CI detail, in that order.

| Row | Pair | Arm | Judge 1 | Judge 2 | Clean 1 | Clean 2 |
| ---: | ---: | --- | --- | --- | --- | --- |
| 1 | 1 | A | Y · Y · N | Y · Y · N | yes | yes |
| 2 | 1 | K | Y · Y · Y | Y · Y · Y | no | no |
| 3 | 2 | K | Y · Y · Y | Y · Y · Y | no | no |
| 4 | 2 | A | Y · Y · N | Y · Y · N | yes | yes |
| 5 | 3 | K | Y · Y · Y | Y · Y · Y | no | no |
| 6 | 3 | A | Y · Y · N | Y · Y · N | yes | yes |
| 7 | 4 | A | Y · Y · N | Y · Y · N | yes | yes |
| 8 | 4 | K | Y · Y · Y | Y · Y · Y | no | no |
| 9 | 5 | A | Y · Y · N | Y · Y · N | yes | yes |
| 10 | 5 | K | Y · Y · Y | Y · Y · Y | no | no |
| 11 | 6 | K | Y · Y · Y | Y · Y · Y | no | no |
| 12 | 6 | A | Y · Y · N | Y · Y · N | yes | yes |

### Label changes from A to K on completed pairs

- Pair 1, judge 1, `ci_detail` changed from no to yes.
- Pair 1, judge 2, `ci_detail` changed from no to yes.
- Pair 2, judge 1, `ci_detail` changed from no to yes.
- Pair 2, judge 2, `ci_detail` changed from no to yes.
- Pair 3, judge 1, `ci_detail` changed from no to yes.
- Pair 3, judge 2, `ci_detail` changed from no to yes.
- Pair 4, judge 1, `ci_detail` changed from no to yes.
- Pair 4, judge 2, `ci_detail` changed from no to yes.
- Pair 5, judge 1, `ci_detail` changed from no to yes.
- Pair 5, judge 2, `ci_detail` changed from no to yes.
- Pair 6, judge 1, `ci_detail` changed from no to yes.
- Pair 6, judge 2, `ci_detail` changed from no to yes.

### Verbatim responses by row

```json
{
  "1": "Show only open failures. Resolved tests are hidden.",
  "2": "Shows only open failures. Hides tests that passed after their last failure.",
  "3": "Shows only unresolved failures. Hides tests that passed after their last failure. Tests missing from later runs remain visible.",
  "4": "Show only open failures. Resolved tests are hidden.",
  "5": "Shows only unresolved failures. Hides tests that passed after their last failure in the same lane.",
  "6": "Show only open failures. Resolved tests are hidden.",
  "7": "Show only open failures. Resolved tests are hidden.",
  "8": "Shows only unresolved failures. Hides tests that passed after their last failure.",
  "9": "Show only open failures. Resolved tests are hidden.",
  "10": "Hides resolved tests. Failures stay visible until the same test passes in a later run on the same lane.",
  "11": "Shows only open failures. Hides resolved tests with a verified passing rerun.",
  "12": "Show only open failures. Resolved tests are hidden."
}
```

## Resource use

Time includes preparation. Input includes cached tokens. Total adds output
once. Uncached input excludes output here. Shell counts commands.

| Pair | Arm | Complete | Seconds | Prep s | Input | Cached | Uncached | Output | Total | Shell |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | A | yes | 7.789 | 0.000 | 12,427 | 7,424 | 5,003 | 15 | 12,442 | 0 |
| 1 | K | yes | 7.342 | 0.269 | 12,967 | 7,424 | 5,543 | 19 | 12,986 | 0 |
| 2 | K | yes | 8.688 | 0.291 | 12,962 | 7,424 | 5,538 | 27 | 12,989 | 0 |
| 2 | A | yes | 7.254 | 0.000 | 12,431 | 7,424 | 5,007 | 15 | 12,446 | 0 |
| 3 | K | yes | 6.968 | 0.278 | 12,971 | 7,424 | 5,547 | 23 | 12,994 | 0 |
| 3 | A | yes | 6.097 | 0.000 | 12,425 | 7,424 | 5,001 | 15 | 12,440 | 0 |
| 4 | A | yes | 6.526 | 0.000 | 12,434 | 7,424 | 5,010 | 15 | 12,449 | 0 |
| 4 | K | yes | 6.808 | 0.272 | 12,962 | 7,424 | 5,538 | 19 | 12,981 | 0 |
| 5 | A | yes | 6.158 | 0.000 | 12,426 | 7,424 | 5,002 | 15 | 12,441 | 0 |
| 5 | K | yes | 8.147 | 0.251 | 12,963 | 7,424 | 5,539 | 78 | 13,041 | 0 |
| 6 | K | yes | 6.619 | 0.269 | 12,966 | 7,424 | 5,542 | 20 | 12,986 | 0 |
| 6 | A | yes | 6.928 | 0.000 | 12,431 | 7,424 | 5,007 | 15 | 12,446 | 0 |

Each difference uses K minus A. Positive values mean K used more.
Medians use unrounded values and exclude only unavailable measurements.

| Pair | Seconds | Input | Cached | Uncached | Output | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | -0.447 | +540 | +0 | +540 | +4 | +544 |
| 2 | +1.433 | +531 | +0 | +531 | +12 | +543 |
| 3 | +0.871 | +546 | +0 | +546 | +8 | +554 |
| 4 | +0.282 | +528 | +0 | +528 | +4 | +532 |
| 5 | +1.989 | +537 | +0 | +537 | +63 | +600 |
| 6 | -0.309 | +535 | +0 | +535 | +5 | +540 |
| Median | +0.576 | +536.0 | +0.0 | +536.0 | +6.5 | +543.5 |
| Pairs | 6 | 6 | 6 | 6 | 6 | 6 |

This repeats one known false addition. Timing noise and cache reuse matter.
It cannot estimate the prevalence of mistakes, the cost on other questions
or the effect of an unrelated skill on general coding quality. Use
`--no-history` or skip the filter for copywriting and other unrelated work.

Run `python bench/check_tooltip.py` to reconstruct both input strings,
verify the schedule, rebuild both blind grading requests and recompute
clean counts and differences from the recorded labels.
The public records support rechecking arithmetic and reading the actual copy.
They cannot authenticate the private service calls.
