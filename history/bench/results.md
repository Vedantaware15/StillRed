# StillRed 0.2 with Codex CLI

**The replication met its combined threshold.** In the 18 later
release tasks per arm, StillRed (K) scored 18/18. Relative
to native tools alone (A), the results were as follows.

Wall time was **48.3% lower**, total tokens were **50.6% lower** and fresh input plus output was **7.8% higher** with K.

**The separate generalization check met its total token threshold and missed its time threshold.**
It used three different projects and a script that could supply the same
evidence. The following changes again compare K with A.

Wall time was **21.4% lower**, total tokens were **27.6% lower** and fresh input plus output was **1.5% higher** with K. K attached a table on 24 of the 36 later turns.
In the second wording set it missed 12 of 18. Its six additions there
all came on an exact repeat of a development draft.
We retained all twelve misses. The result depends on how people ask
and which work they already automate.

[Main comparison](#same-work-new-conversations) · [One-off tasks](#one-off-tasks) ·
[Different projects](#same-final-reports-opposite-decisions) · [Direct JSON](#an-explicit-json-handoff) ·
[Misses](#incorrect-assignments-in-the-scored-02-studies) · [Replay](#verify-without-a-model)

## What we compared

Each arm had access to the same new reports per shift, a shell, Python and
a writable working folder. Conversations started fresh. Files the agent
chose to create persisted across four shifts in its own workspace.
Each matched series starts with a clean folder. One-off tasks each use a
fresh folder. The original tasks name neither StillRed nor a baseline script.
Some require file operations. The agent chooses the tools.

| Arm | What Codex receives |
| --- | --- |
| A | The task and access to the workspace, using native tools. |
| K | The task through the opt-in [filter](../stillred/brief.py). Its preparation time and appended input count, including the cost of deciding to abstain. |
| P | The task through the explicit `--no-history` bypass. We charged its preparation time and compared it with new A turns on the tooltip task. |
| J | The task and a full JSON snapshot from the CLI when a CI owner explicitly permits it on every shift. This follow-up uses new A turns. |
| N | The earlier [custom script](native.py). It supplies failure and pass evidence after shift one. K also supplies state labels, source counts and an explanation. |
| S | The [matched script](strong.py) on the new projects. It assumes trusted, validated history tasks. The evidence tables match K byte for byte when both attach, except for the source name. |

A, K and N repeat a known comparison. A, K and S run a separate test of
generalization. Each script was already written. Neither authoring nor
maintenance time was charged. Both scripts are viable options in a stable,
trusted pipeline. The comparison does not isolate a benefit from packaging.

**What the program does for the agent.** When K or J adds findings, the
program has already resolved each failure's verification state. In session
two, much of the requested answer is a projection of those rows. Session
three also requires writing the handoff. In session four, the model maps
those states to the requested release policy. If a caller only needs the
list, run `stillred status` directly. These tests measure the whole workflow
and cannot show that a model learned to reason better.

The rows below count Codex **input including cached input plus output once**.
Fresh + out subtracts all cached input. Shell counts command executions.
Nonzero counts observed nonzero exits, which can be intentional. Wall time
includes preprocessing and the CLI process. It excludes installation,
fixture production and human setup. The [fixed scoring rules](protocol.md)
check a JSON answer and, where requested, the bytes of an actual file.

## Same work, new conversations

The [replication plan](replication.md) repeats all 208 assignments of the
0.1 release. The [input families](README.md#inputs) are TOML, CommonMark
and Unicode checks. A queue is a sequence of CI artifacts for a dependency
change. We chose the upgrades and partial test selections. The agent did
not have to repair production code or set up CI.

[208 observations](evidence/replication.jsonl) · [Prior results](README.md) ·
[Input and source digests](evidence/measurements.json)

| Scope | Input | Right | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First session | A | 6/6 | 169.60 | 270,870 | 235,312 | 35,558 | 15 | 0 |
| First session | K | 6/6 | 155.01 | 243,658 | 208,958 | 34,700 | 13 | 0 |
| First session | N | 6/6 | 183.66 | 305,219 | 258,885 | 46,334 | 16 | 0 |
| Sessions 2–4 | A | 18/18 | 584.68 | 801,390 | 689,324 | 112,066 | 43 | 0 |
| Sessions 2–4 | K | 18/18 | 302.14 | 395,868 | 275,043 | 120,825 | 12 | 0 |
| Sessions 2–4 | N | 18/18 | 630.69 | 727,500 | 605,033 | 122,467 | 37 | 0 |
| All four | A | 24/24 | 754.29 | 1,072,260 | 924,636 | 147,624 | 58 | 0 |
| All four | K | 24/24 | 457.15 | 639,526 | 484,001 | 155,525 | 25 | 0 |
| All four | N | 24/24 | 814.35 | 1,032,719 | 863,918 | 168,801 | 53 | 0 |

**Decision rule.** Quality met its threshold. Time met the efficiency threshold. Total tokens met the efficiency threshold. The primary group covers sessions
2–4. A winning metric needs at least 20% savings pooled, in each block
and in two projects. No project may regress by more than 10%. K must
win at least 12 of 18 pairs on that metric. Quality covers all sessions,
including the first. The two control groups must pass separately.
The full ratios are printed by [the verifier](verify.py).

Changes below use K relative to A. Negative values mean less time or
fewer tokens. Percentages compare sums. Median Δ s takes the median
of the individual time differences, K minus the named comparison arm.
The final two columns count strict wins in matched pairs.

| Later turns | Right A · K | Time | Total tokens | Fresh + out | Median Δ s | K faster | K fewer tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pooled | 18/18 · 18/18 | -48.3% | -50.6% | +7.8% | -16.92 | 18/18 | 15/18 |
| Session 2 | 6/6 · 6/6 | -67.4% | -70.9% | +8.9% | -21.52 | 6/6 | 6/6 |
| Session 3 | 6/6 · 6/6 | -15.9% | -9.6% | -2.0% | -4.15 | 6/6 | 3/6 |
| Session 4 | 6/6 · 6/6 | -61.9% | -67.1% | +17.9% | -17.46 | 6/6 | 6/6 |
| config | 6/6 · 6/6 | -52.7% | -52.1% | -8.8% | -20.46 | 6/6 | 4/6 |
| markup | 6/6 · 6/6 | -49.4% | -52.6% | +10.2% | -16.44 | 6/6 | 6/6 |
| names | 6/6 · 6/6 | -41.9% | -47.3% | +23.5% | -15.09 | 6/6 | 5/6 |
| Block 1 | 9/9 · 9/9 | -49.6% | -53.2% | +10.8% | -17.16 | 9/9 | 7/9 |
| Block 2 | 9/9 · 9/9 | -47.3% | -48.1% | +5.1% | -16.67 | 9/9 | 8/9 |
| A earlier | 9/9 · 9/9 | -50.6% | -53.1% | +11.8% | -17.16 | 9/9 | 8/9 |
| K earlier | 9/9 · 9/9 | -46.2% | -48.2% | +4.1% | -16.67 | 9/9 | 7/9 |

### Cumulative work, including the first shift

This table includes the first session. Rows overlap. Do not add
them together. The A and K totals include both wording blocks.

| Sessions included | A · K correct | A · K seconds | A · K tokens | A · K fresh + out |
| --- | ---: | ---: | ---: | ---: |
| 1 | 6/6 · 6/6 | 169.60 · 155.01 | 270,870 · 243,658 | 35,558 · 34,700 |
| 1–2 | 12/12 · 12/12 | 382.90 · 224.51 | 584,420 · 334,757 | 73,318 · 75,824 |
| 1–3 | 18/18 · 18/18 | 581.19 · 391.21 | 835,443 · 561,667 | 113,058 · 114,786 |
| 1–4 | 24/24 · 24/24 | 754.29 · 457.15 | 1,072,260 · 639,526 | 147,624 · 155,525 |

Each project in each block gives one pair of four-session histories.
For each pair, sum seconds through the indicated session before comparing
K with A. The last two columns are the extremes across pairs. The first
task was passed through unchanged, so differences there can arise even
without a table.

| Through session | A and K matched sequences | K ahead on time | Min time change | Max time change |
| --- | ---: | ---: | ---: | ---: |
| 1 | 6 | 4 | -41.4% | +47.2% |
| 2 | 6 | 6 | -61.7% | -19.4% |
| 3 | 6 | 6 | -45.8% | -13.9% |
| 4 | 6 | 6 | -49.8% | -27.5% |

After four sessions, A minus K ranged from +28.31 to +66.92 seconds
per workspace pair. The median was **+50.49 seconds**.
A positive difference is the time available for extra setup and review
before that particular sequence breaks even. A negative difference
means it already took longer. Human effort was not timed.
At equal effort otherwise, an extra **12.38 seconds per session**
on average would erase the observed time advantage of K across these
four-session sequences. This calculation spreads the full time difference
over all sessions, with installation already complete.

Each workspace retained the files its agent produced. Supplied reports
and tasks were matched. Model-created files could differ. On session
three, 6/6 pairs passed on both arms. Handed-off files had identical
bytes in 1/6 pairs. Line order and line endings can change a file
without changing the accepted answer.

### Cache, ordering and alternatives

The net change in total tokens was -405,522. Cached input changed from
689,324 to 275,043. Uncached input changed from
105,023 to 117,661, and output
from 7,043 to 3,164. Counting only uncached input
and output, the change was **+7.8%**. Fresh input plus output alone missed the efficiency threshold.
This sensitivity check was outside the release rule.

The same logs can look different under different token weights. Give
uncached input a weight of one. Multiply cached input and output by
the two weights below, then add all three terms. These are hypothetical
units for A and K in sessions 2–4. They do not estimate a provider's
prices, a quota or a subscription bill.

| Cached multiplier | Output multiplier | A units | K units | Change |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 801,390.0 | 395,868.0 | -50.6% |
| 0 | 1 | 112,066.0 | 120,825.0 | +7.8% |
| 0 | 4 | 133,195.0 | 130,317.0 | -2.2% |
| 0.1 | 4 | 202,127.4 | 157,821.3 | -21.9% |

Of 18 A/K pairs, K used fewer uncached input plus output tokens in 12, more in 6 and the same number in 0. K used more than twice as many on these pairs (row numbers) — markup (A 17, K 18), names (A 35, K 36), names (A 63, K 62).

| Later turns | Right A · K | Time | Total tokens | Fresh + out | Median Δ s | K faster | K fewer tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.1 release | 18/18 · 18/18 | -48.6% | -50.5% | -14.4% | -17.10 | 15/18 | 12/18 |
| 0.2 replication | 18/18 · 18/18 | -48.3% | -50.6% | +7.8% | -16.92 | 18/18 | 15/18 |

The two blocks reverse the order of the comparisons **and change wording**.
The ordering rows cannot identify the effect of order alone. Tasks can
share prompt prefixes. Provider caching, service load and other work on
the computer can change timing. The longest later observation in any arm
was 119.05 s in N at row
21. It counts in full.

The file-writing task deserves its own comparison. Against A in session
three, K took 166.70 s versus 198.29 s.
Its total token count was 9.6% lower. K still
had to create a handoff file. See the full comparison with N below.

| Later turns | Right N · K | Time | Total tokens | Fresh + out | Median Δ s | K faster | K fewer tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All later | 18/18 · 18/18 | -52.1% | -45.6% | -1.3% | -14.28 | 17/18 | 15/18 |
| Decide on a rerun | 6/6 · 6/6 | -53.7% | -56.4% | -5.6% | -15.74 | 6/6 | 5/6 |
| Write a file | 6/6 · 6/6 | -41.6% | -15.1% | -3.4% | -4.57 | 5/6 | 4/6 |
| Release decision | 6/6 · 6/6 | -66.2% | -69.0% | +5.7% | -21.20 | 6/6 | 6/6 |

This table compares K with N. The slowest file-writing turn for N took
119.05 s (row 21). Across all six file-writing pairs, the total time
difference was -118.71 s. The median difference per pair was
-4.57 s. We retained all six.

N has enough information for the
tasks, as the [control test](test_design.py) demonstrates. Different
formatting may still change how much the agent verifies on its own.

## One-off tasks

The [simple questions](controls.py) and [nearby controls](followup.py)
each contain eight distinct tasks repeated twice per arm. Nearby work
includes editing the CSS for a CI badge, writing a heading and inspecting
one specified report. All workspaces also contained unrelated history.

| Scope | Input | Right | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Simple | A | 16/16 | 230.39 | 338,937 | 241,390 | 97,547 | 11 | 0 |
| Simple | K | 16/16 | 239.25 | 338,856 | 248,929 | 89,927 | 11 | 0 |
| Nearby | A | 16/16 | 235.19 | 390,908 | 307,069 | 83,839 | 15 | 0 |
| Nearby | K | 16/16 | 220.31 | 378,406 | 294,443 | 83,963 | 14 | 0 |

**Simple tasks** met the control threshold. Total wall time
was 3.8% higher with K. K was slower on 11 of 16 pairs.
The largest K/A ratio was on A row 44 and K row 43
(8.02 s and 10.86 s, +35.4%).
K spent 0.194 s preparing that input. Preparation
took 4.403 s in total, with p95 at 0.433 s.

**Nearby tasks** met the control threshold. Total wall time
was 6.3% lower with K. K was slower on 7 of 16 pairs.
The largest K/A ratio was on A row 22 and K row 21
(6.87 s and 8.75 s, +27.3%).
K spent 0.251 s preparing that input. Preparation
took 3.567 s in total, with p95 at 0.309 s.

All 32 K calls passed the original task through unchanged. A different
time or token count on identical input is not evidence of a faster model.
Each control gate requires all K answers and files correct, identical input,
p95 preparation below one second and aggregate K time at most 1.20 times A.
With 16 observations the nearest-rank p95 is the maximum.

**Looking at repeat prompts after the run.** For each of the 16 prompts,
sum the two times per arm before comparing. In this build, K ranged from
-14.1% to +17.9% relative to A. The largest increase
was on the skipped-tag question (simple 4). Its two individual changes were
+35.4% and +4.6%. On the hexadecimal conversion (nearby 5), K was slower in
all four pairs across the two releases, +23.3% in 0.1 and +7.9% in 0.2
by the same two-run measure. These short tasks can cost extra time even
when the text stays identical. Two repeats per build cannot separate
startup overhead from service variation. Skip the wrapper for known
one-off tasks.

This is a bounded result. A [separate wording replay](routing-results.md)
found a tooltip request that caused a read and a 1,734-byte addition.
[The follow-up](tooltip.md) examines that single mistake in isolation.
Keep the filter off when sharing the entire directory would be inappropriate.

### Using an explicit bypass

The [original tooltip trial](tooltip.md) found a concrete drawback.
Both blind assessments rated all 12 answers understandable and ready to
use. Every answer in K mentioned an unrequested CI rule. A had a single
answer repeated six times. Some readers may prefer a definition of
“resolved”. The fixed rubric counted that extra detail against K.
The evidence label itself describes a qualifying pass. This study cannot
separate its influence from the data rows.

We selected an existing safeguard after seeing that result. Before the
next 12 turns, we fixed the order `PA AP AP PA PA AP` and reused the same
rubric. A uses fresh native turns. P runs
`python -B -m stillred brief --no-history --explain -- REPORTS` from the
checkout. It passes the task through stdin and includes process startup
in the time. For both arms the actual task sent was the original 86
bytes. Each fresh workspace still held the same 18 XML files. Both agents
had the same independent file permissions.

Two new blind Codex conversations saw the completed responses in
separately shuffled orders. See the [answers, votes and per-turn costs](evidence/passthrough.json).
No grading time enters either experiment. All four judges used the same
service. Clean counts show judge 1 and judge 2, each out of six. Fresh means
uncached input plus output. Length is median answer length in characters
for completed responses. Distinct counts exact response strings.

| Trial and arm | Complete | Clean | Seconds | Prep p95 (s) | Tokens | Fresh | Length | Distinct |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original A | 6 | 6/6 · 6/6 | 40.753 | 0.000 | 74,664 | 30,120 | 51.0 | 1 |
| Original K | 6 | 0/6 · 0/6 | 44.572 | 0.291 | 77,977 | 33,433 | 89.5 | 6 |
| Bypass A | 6 | 6/6 · 6/6 | 34.549 | 0.000 | 74,707 | 33,747 | 51.0 | 2 |
| Bypass P | 6 | 6/6 · 6/6 | 40.414 | 0.088 | 74,708 | 30,164 | 51.0 | 1 |

P **passed the separate bypass check**.
Quality required six clean deliveries for P from both assessments. A
clean answer on A alone counts as a loss. The reverse counts as a gain.
Judge 1 recorded 0 losses and 0 gains. Judge 2 recorded 0 losses and 0 gains.
Timing required all 12 turns complete, P preparation p95 under one second
(the maximum here) and aggregate P time at most 1.20 times A.

P took longer in 4/6 pairs. The median paired change was
+0.432 s. Pair 5 alone contributed +4.792 s to the
+5.865 s aggregate difference. We kept it. Preparing all six P
inputs took 0.402 s total. The same model input does not guarantee the
same service time. The one-token difference in total use is negligible.

This checks deliberate non-intervention on a known failure case.
It does not repair the language filter. We keep the results separate. For a host with mixed tasks, [require both
need and permission](../docs/agents.md#keep-ordinary-tasks-unchanged)
before considering any report attachment.

## Same final reports, opposite decisions

For each project and wording, the [paired-history protocol](twins.md)
varies just `2-primary.xml` among the supplied reports. The tasks stay
the same. Files saved by the agent can differ between workspaces.
For each wording the two final decisions must differ. A good handoff,
the first failure list and the last reports can suffice. A full reread
on every shift is unnecessary. [All 144 observations](evidence/twins.jsonl)
come from real Codex turns on controlled local compatibility jobs.

| Scope | Input | Right | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First session | A | 12/12 | 269.93 | 462,383 | 388,326 | 74,057 | 24 | 0 |
| First session | K | 12/12 | 277.59 | 463,375 | 392,268 | 71,107 | 24 | 0 |
| First session | S | 12/12 | 310.99 | 489,232 | 418,008 | 71,224 | 24 | 0 |
| Sessions 2–4 | A | 36/36 | 1,030.96 | 1,642,543 | 1,389,876 | 252,667 | 84 | 0 |
| Sessions 2–4 | K | 36/36 | 809.84 | 1,188,402 | 931,945 | 256,457 | 51 | 0 |
| Sessions 2–4 | S | 36/36 | 675.89 | 981,302 | 753,432 | 227,870 | 37 | 0 |
| All four | A | 48/48 | 1,300.89 | 2,104,926 | 1,778,202 | 326,724 | 108 | 0 |
| All four | K | 48/48 | 1,087.43 | 1,651,777 | 1,324,213 | 327,564 | 75 | 0 |
| All four | S | 48/48 | 986.88 | 1,470,534 | 1,171,440 | 299,094 | 61 | 0 |

Quality met its threshold. Time missed the efficiency threshold. Total tokens met the efficiency threshold. Here a quality pass requires every K answer and file to be right.
A metric must win at least 24 of 36 later pairs and reach 20% overall
savings, in each wording set and in at least two projects, with no
project over 10% worse. These criteria stay separate from the main result.

| Later turns | Right A · K | Time | Total tokens | Fresh + out | Median Δ s | K faster | K fewer tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pooled | 36/36 · 36/36 | -21.4% | -27.6% | +1.5% | -5.85 | 26/36 | 28/36 |
| Session 2 | 12/12 · 12/12 | -13.8% | -14.1% | +15.0% | -4.92 | 7/12 | 9/12 |
| Session 3 | 12/12 · 12/12 | -8.7% | -19.7% | -4.2% | -3.57 | 8/12 | 8/12 |
| Session 4 | 12/12 · 12/12 | -40.1% | -48.6% | -6.6% | -9.49 | 11/12 | 11/12 |
| click | 12/12 · 12/12 | -20.2% | -28.5% | +9.1% | -5.81 | 10/12 | 10/12 |
| more-itertools | 12/12 · 12/12 | -22.9% | -30.5% | -2.2% | -5.11 | 8/12 | 10/12 |
| tomlkit | 12/12 · 12/12 | -21.1% | -23.4% | -2.2% | -6.17 | 8/12 | 8/12 |
| Block 1 | 9/9 · 9/9 | -19.1% | -24.9% | +12.9% | -6.08 | 8/9 | 8/9 |
| Block 2 | 9/9 · 9/9 | -32.7% | -34.6% | -0.2% | -9.91 | 7/9 | 6/9 |
| Block 3 | 9/9 · 9/9 | -22.7% | -25.2% | -3.6% | -4.52 | 6/9 | 6/9 |
| Block 4 | 9/9 · 9/9 | -11.8% | -26.2% | -2.6% | -0.60 | 5/9 | 8/9 |
| A earlier | 18/18 · 18/18 | -18.2% | -26.5% | -4.7% | -5.85 | 12/18 | 14/18 |
| K earlier | 18/18 · 18/18 | -24.4% | -28.7% | +7.7% | -6.15 | 14/18 | 14/18 |
| Development wording | 18/18 · 18/18 | -26.0% | -29.8% | +6.1% | -6.56 | 15/18 | 14/18 |
| Later wording | 18/18 · 18/18 | -17.1% | -25.7% | -3.1% | -2.88 | 11/18 | 14/18 |
| History 0 | 18/18 · 18/18 | -24.7% | -26.6% | +10.1% | -6.20 | 12/18 | 14/18 |
| History 1 | 18/18 · 18/18 | -18.1% | -28.7% | -7.1% | -5.03 | 14/18 | 14/18 |
| Both K and S added | 24/24 · 24/24 | -32.9% | -37.6% | +3.2% | -7.04 | 21/24 | 20/24 |
| Only S added | 12/12 · 12/12 | +3.8% | -8.1% | -1.8% | +0.81 | 5/12 | 8/12 |

History 0 and 1 use the first and second job option respectively in
[the schedule](twins.py). History 0 permits promotion for each project.
History 1 blocks it. The order varies by block and project.
Blocks one and two used the development wording. Blocks three and
four used the first valid [wording](wording.json) collected after the
filter was frozen. Its structure and common introduction were already set.
The `held_out` label describes when the set was generated. The last
request is **identical** to `earlier_drafts[0][3]`, seen in development.
All six additions in the later wording set were for that repeated request.

**Where the filter lost.** Restricting this wording set to the twelve
later tasks with new wording (sessions 2–3), K took
334.15 s versus 322.02 s for A.
Its total token count was 8.1% lower.
The filter added no evidence on those turns. This subset also changes
the mix of tasks. It cannot isolate the effect of wording.
The two other requests in sessions 2–4 were new and got zero additions.
The last two rows partition all 36 pairs by K's recorded `context` for the
same block, project and session. Only two distinct requests caused
all twelve omissions, one per affected session repeated across six histories.
Wording, session and whether the table was added vary together. These rows
are descriptive and cannot isolate the effect of adding a table.

In session two, `job just came in` describes timing. The
[filter](../stillred/brief.py) interprets `just` near `job` as a possible
scope restriction. In session three, `no header` and `just the bare filename`
are formatting requests. The same clause also mentions a lane. The filter
again backs off before reading reports. We left it unchanged for every
turn. Use [explicit JSON](#an-explicit-json-handoff) only after deciding
the entire snapshot is appropriate to share.

**Token accounting for A and K.** The net change in total tokens was -454,141. Cached input changed from
1,389,876 to 931,945. Uncached input changed from
235,990 to 242,787, and output
from 16,677 to 13,670. Counting only uncached input
and output, the change was **+1.5%**.
Using the same hypothetical weights as above gives the following totals.

| Cached multiplier | Output multiplier | A units | K units | Change |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 1,642,543.0 | 1,188,402.0 | -27.6% |
| 0 | 1 | 252,667.0 | 256,457.0 | +1.5% |
| 0 | 4 | 302,698.0 | 297,467.0 | -1.7% |
| 0.1 | 4 | 441,685.6 | 390,661.5 | -11.6% |

Of 36 A/K pairs, K used fewer uncached input plus output tokens in 25, more in 11 and the same number in 0. K used more than twice as many on these pairs (row numbers) — click (A 6, K 4), tomlkit (A 120, K 119).

Cumulative wall time across the twelve pairs of workspaces follows the
same convention as in the replication.

| Through session | A and K matched sequences | K ahead on time | Min time change | Max time change |
| --- | ---: | ---: | ---: | ---: |
| 1 | 12 | 4 | -15.8% | +14.1% |
| 2 | 12 | 7 | -45.8% | +14.8% |
| 3 | 12 | 7 | -38.6% | +10.7% |
| 4 | 12 | 11 | -31.5% | +5.2% |

After four sessions, A minus K ranged from -5.52 to +32.68 seconds
per workspace pair. The median was **+19.89 seconds**.
A positive difference is the time available for extra setup and review
before that particular sequence breaks even. A negative difference
means it already took longer. Human effort was not timed.
At equal effort otherwise, an extra **4.45 seconds per session**
on average would erase the observed time advantage of K across these
four-session sequences. This calculation spreads the full time difference
over all sessions, with installation already complete.

Each workspace retained the files its agent produced. Supplied reports
and tasks were matched. Model-created files could differ. On session
three, 12/12 pairs passed on both arms. Handed-off files had identical
bytes in 4/12 pairs. Line order and line endings can change a file
without changing the accepted answer.

### Where the matched script differs

S attached evidence on all 36 later turns. K attached it in 18/18 for the
first wording and 6/18 for the second. In blocks three and four K skipped
sessions two and three for **each project**. The corresponding K row numbers
were 78, 80, 89, 91, 100, 105, 114, 115, 125, 129, 136, 140. There were no K-only
additions. On the 24 common additions, switching the header from
`CI check` to `StillRed` is the only byte difference. It can still affect
tokenization, caching and model behavior. This is a comparison of the
two complete integrations.

| Later turns | Right S · K | Time | Total tokens | Fresh + out | Median Δ s | K faster | K fewer tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All later | 36/36 · 36/36 | +19.8% | +21.1% | +12.5% | +2.93 | 9/36 | 12/36 |
| Development wording | 18/18 · 18/18 | +13.7% | +12.1% | +16.5% | +1.18 | 6/18 | 8/18 |
| Later wording | 18/18 · 18/18 | +25.5% | +29.9% | +8.6% | +6.73 | 3/18 | 4/18 |
| History 0 | 18/18 · 18/18 | +4.4% | +6.1% | +19.0% | +1.55 | 8/18 | 7/18 |
| History 1 | 18/18 · 18/18 | +39.7% | +41.5% | +5.8% | +6.62 | 1/18 | 5/18 |
| Both K and S added | 24/24 · 24/24 | +12.2% | +12.1% | +13.4% | +1.79 | 8/24 | 10/24 |
| Only S added | 12/12 · 12/12 | +32.6% | +35.7% | +10.8% | +7.20 | 1/12 | 2/12 |

This table compares K with S. Timing variation cannot establish an advantage
over an equivalent local script. In particular, S can supply a full table
to every investigation because it assumes every task permits it. Using it
on unrelated work would expose unnecessary identifiers.

## An explicit JSON handoff

We chose this workflow after identifying the wording misses above.
The [separate plan](snapshot.md) keeps the earlier results intact.
Assume a maintainer has already selected a CI task and approved the entire
report set for the recipient. The agent still has to apply the release policy
and write any requested file.

### Run one included a host suspension

**Do not use this run to estimate a speedup.** Windows went to sleep during
native row 14 (more-itertools, block 1, session 3). The CLI recorded a
thread start only. The supervisor could not enforce a 300-second limit
while suspended. We retained the full **12,502.86 seconds** and
exit 124. The missing answer and file count as a failure. No usage was
reported. The next native turn (row 15) lacked that file and still got
the final decision right. We kept that turn too.

Across [all 96 assignments](evidence/snapshot.json), A scored 47/48
and J scored 48/48. Total preparation took 0.00 s for A and 12.15 s
for J. The mechanical rule met its threshold.
Quality met its rule. Time met the efficiency threshold.
Total tokens could not be evaluated because a measurement was missing. The sleep interval
contaminates the time comparison regardless of the mechanical result.
A missing usage record leaves token and command aggregates unavailable.

| Scope | Input | Right | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All four | A | 47/48 | 13,596.88 | n/a | n/a | n/a | n/a | n/a |
| All four | J | 48/48 | 779.29 | 1,242,241 | 920,821 | 321,420 | 42 | 0 |
| First session | A | 12/12 | 273.02 | 476,508 | 404,983 | 71,525 | 25 | 0 |
| First session | J | 12/12 | 96.99 | 157,410 | 89,088 | 68,322 | 0 | 0 |
| Sessions 2–4 | A | 35/36 | 13,323.86 | n/a | n/a | n/a | n/a | n/a |
| Sessions 2–4 | J | 36/36 | 682.31 | 1,084,831 | 831,733 | 253,098 | 42 | 0 |
| Session 2 | A | 12/12 | 263.97 | 522,862 | 435,961 | 86,901 | 27 | 0 |
| Session 2 | J | 12/12 | 199.17 | 284,423 | 208,019 | 76,404 | 9 | 0 |
| Session 3 | A | 11/12 | 12,759.15 | n/a | n/a | n/a | n/a | n/a |
| Session 3 | J | 12/12 | 240.68 | 418,070 | 333,430 | 84,640 | 18 | 0 |
| Session 4 | A | 12/12 | 300.74 | 523,734 | 438,476 | 85,258 | 26 | 0 |
| Session 4 | J | 12/12 | 242.46 | 382,338 | 290,284 | 92,054 | 15 | 0 |
| click · 2–4 | A | 12/12 | 295.14 | 520,999 | 438,014 | 82,985 | 27 | 0 |
| click · 2–4 | J | 12/12 | 227.15 | 355,948 | 275,121 | 80,827 | 14 | 0 |
| more-itertools · 2–4 | A | 11/12 | 12,734.11 | n/a | n/a | n/a | n/a | n/a |
| more-itertools · 2–4 | J | 12/12 | 221.50 | 358,162 | 277,378 | 80,784 | 14 | 0 |
| tomlkit · 2–4 | A | 12/12 | 294.62 | 524,158 | 438,228 | 85,930 | 26 | 0 |
| tomlkit · 2–4 | J | 12/12 | 233.65 | 370,721 | 279,234 | 91,487 | 14 | 0 |
| Block 1 · 2–4 | A | 8/9 | 12,716.14 | n/a | n/a | n/a | n/a | n/a |
| Block 1 · 2–4 | J | 9/9 | 205.10 | 292,322 | 228,863 | 63,459 | 12 | 0 |
| Block 2 · 2–4 | A | 9/9 | 214.76 | 390,928 | 326,119 | 64,809 | 20 | 0 |
| Block 2 · 2–4 | J | 9/9 | 188.20 | 319,222 | 252,118 | 67,104 | 14 | 0 |
| Block 3 · 2–4 | A | 9/9 | 198.54 | 371,567 | 309,857 | 61,710 | 19 | 0 |
| Block 3 · 2–4 | J | 9/9 | 142.28 | 221,677 | 161,161 | 60,516 | 7 | 0 |
| Block 4 · 2–4 | A | 9/9 | 194.42 | 375,910 | 310,831 | 65,079 | 19 | 0 |
| Block 4 · 2–4 | J | 9/9 | 146.72 | 251,610 | 189,591 | 62,019 | 9 | 0 |
| Earlier · 2–4 | A | 17/18 | 12,930.90 | n/a | n/a | n/a | n/a | n/a |
| Earlier · 2–4 | J | 18/18 | 393.30 | 611,544 | 480,981 | 130,563 | 26 | 0 |
| Additional · 2–4 | A | 18/18 | 392.96 | 747,477 | 620,688 | 126,789 | 38 | 0 |
| Additional · 2–4 | J | 18/18 | 289.00 | 473,287 | 350,752 | 122,535 | 16 | 0 |

Each workspace retained the files its agent produced. Supplied reports
and tasks were matched. Model-created files could differ. On session
three, 11/12 pairs passed on both arms. Handed-off files had identical
bytes in 7/12 pairs. Line order and line endings can change a file
without changing the accepted answer.

**How much does the interruption matter?** The first sensitivity check
omits all four sessions from the affected project and block on both sides.
The second keeps every pair completed by both arms, including row 15.
That turn could still have experienced a carryover effect. The [decision
to repeat](repeat.md) was recorded after the incident, with 18 turns on
disk. Neither subset can qualify the first run for an efficiency claim.

| Scope | Input | Right | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Omit history | A | 44/44 | 1,027.15 | 1,858,419 | 1,559,019 | 299,400 | 95 | 0 |
| Omit history | J | 44/44 | 697.65 | 1,132,021 | 837,226 | 294,795 | 38 | 0 |
| Complete pairs | A | 47/47 | 1,094.03 | 1,977,346 | 1,657,834 | 319,512 | 101 | 0 |
| Complete pairs | J | 47/47 | 758.00 | 1,214,386 | 899,914 | 314,472 | 41 | 0 |
| Omit history · 2–4 | A | 33/33 | 775.65 | 1,420,439 | 1,186,694 | 233,745 | 72 | 0 |
| Omit history · 2–4 | J | 33/33 | 608.67 | 987,612 | 755,562 | 232,050 | 38 | 0 |
| Complete pairs · 2–4 | A | 35/35 | 821.01 | 1,500,838 | 1,252,851 | 247,987 | 76 | 0 |
| Complete pairs · 2–4 | J | 35/35 | 661.01 | 1,056,976 | 810,826 | 246,150 | 41 | 0 |

| Later turns | Right A · J | Time | Total tokens | Fresh + out | Median Δ s | J faster | J fewer tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Omit history · 2–4 | 33/33 · 33/33 | -21.5% | -30.5% | -0.7% | -4.96 | 27/33 | 25/33 |
| Complete pairs · 2–4 | 35/35 · 35/35 | -19.5% | -29.6% | -0.7% | -4.65 | 27/35 | 26/35 |

### Full repeat

**Total tokens met the repeat threshold. Wall time missed it.**
We repeated all 96 assignments once. The workspaces and conversations
were new. The order, original requests, supplied inputs and three sets
of writer text matched the first run. We required all 96 turns to
complete with usage and no observed host suspension. This additional
condition was satisfied.
We checked Windows power events and the runner heartbeat. We did not
pool the two runs. Both used the same machine at different times.

Both A and J ran fresh. J received the original task followed by the full
`status --json` output in **all 48** sessions. Each handoff added
1,528–5,221 bytes including the label. Preparation took
13.35 s in total with a maximum of 1.310 s. This time
is included below. We did not measure the human decision to share.

| Scope | Input | Right | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All four | A | 48/48 | 1,240.86 | 2,074,899 | 1,741,236 | 333,663 | 107 | 0 |
| All four | J | 48/48 | 824.34 | 1,250,843 | 918,717 | 332,126 | 40 | 2 |
| First session | A | 12/12 | 252.18 | 462,669 | 391,891 | 70,778 | 24 | 0 |
| First session | J | 12/12 | 107.05 | 156,778 | 89,088 | 67,690 | 0 | 0 |
| Sessions 2–4 | A | 36/36 | 988.68 | 1,612,230 | 1,349,345 | 262,885 | 83 | 0 |
| Sessions 2–4 | J | 36/36 | 717.29 | 1,094,065 | 829,629 | 264,436 | 40 | 2 |
| Session 2 | A | 12/12 | 406.31 | 562,769 | 470,414 | 92,355 | 29 | 0 |
| Session 2 | J | 12/12 | 180.06 | 304,745 | 218,287 | 86,458 | 9 | 0 |
| Session 3 | A | 12/12 | 287.47 | 523,378 | 440,192 | 83,186 | 27 | 0 |
| Session 3 | J | 12/12 | 287.12 | 406,412 | 316,760 | 89,652 | 16 | 1 |
| Session 4 | A | 12/12 | 294.90 | 526,083 | 438,739 | 87,344 | 27 | 0 |
| Session 4 | J | 12/12 | 250.11 | 382,908 | 294,582 | 88,326 | 15 | 1 |
| click · 2–4 | A | 12/12 | 298.76 | 546,352 | 463,746 | 82,606 | 29 | 0 |
| click · 2–4 | J | 12/12 | 253.83 | 419,258 | 323,431 | 95,827 | 16 | 1 |
| more-itertools · 2–4 | A | 12/12 | 266.62 | 555,886 | 467,114 | 88,772 | 29 | 0 |
| more-itertools · 2–4 | J | 12/12 | 220.36 | 346,760 | 264,537 | 82,223 | 13 | 0 |
| tomlkit · 2–4 | A | 12/12 | 423.29 | 509,992 | 418,485 | 91,507 | 25 | 0 |
| tomlkit · 2–4 | J | 12/12 | 243.10 | 328,047 | 241,661 | 86,386 | 11 | 1 |
| Block 1 · 2–4 | A | 9/9 | 208.69 | 419,636 | 353,974 | 65,662 | 22 | 0 |
| Block 1 · 2–4 | J | 9/9 | 176.36 | 327,885 | 253,352 | 74,533 | 13 | 0 |
| Block 2 · 2–4 | A | 9/9 | 191.54 | 373,955 | 311,071 | 62,884 | 19 | 0 |
| Block 2 · 2–4 | J | 9/9 | 174.89 | 279,671 | 215,537 | 64,134 | 11 | 1 |
| Block 3 · 2–4 | A | 9/9 | 345.74 | 372,336 | 310,184 | 62,152 | 19 | 0 |
| Block 3 · 2–4 | J | 9/9 | 154.77 | 234,254 | 174,391 | 59,863 | 8 | 0 |
| Block 4 · 2–4 | A | 9/9 | 242.71 | 446,303 | 374,116 | 72,187 | 23 | 0 |
| Block 4 · 2–4 | J | 9/9 | 211.27 | 252,255 | 186,349 | 65,906 | 8 | 1 |
| Earlier · 2–4 | A | 18/18 | 400.23 | 793,591 | 665,045 | 128,546 | 41 | 0 |
| Earlier · 2–4 | J | 18/18 | 351.25 | 607,556 | 468,889 | 138,667 | 24 | 1 |
| Additional · 2–4 | A | 18/18 | 588.45 | 818,639 | 684,300 | 134,339 | 42 | 0 |
| Additional · 2–4 | J | 18/18 | 366.04 | 486,509 | 360,740 | 125,769 | 16 | 1 |

Session three required both a correct file and answer. That happened in 12/12 A
and 12/12 J turns. Final answers, including opposite decisions
in the two histories, passed in 12/12 A and 12/12 J turns.
Rows where A was correct and J was wrong, by J row number — none.
The reverse — none.

Each workspace retained the files its agent produced. Supplied reports
and tasks were matched. Model-created files could differ. On session
three, 12/12 pairs passed on both arms. Handed-off files had identical
bytes in 8/12 pairs. Line order and line endings can change a file
without changing the accepted answer.

Quality met its 48/48 rule for J.
Time missed the efficiency threshold. Total tokens met the efficiency threshold.
With A as the baseline, the same 20% minimum applies separately to each
cohort and the pooled result. At least two projects must reach 20%,
none can be over 10% worse and the same metric must win 24/36 pairs.

| Later turns | Right A · J | Time | Total tokens | Fresh + out | Median Δ s | J faster | J fewer tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pooled | 36/36 · 36/36 | -27.4% | -32.1% | +0.6% | -4.81 | 28/36 | 30/36 |
| Earlier wording | 18/18 · 18/18 | -12.2% | -23.4% | +7.9% | -3.97 | 14/18 | 15/18 |
| Additional wording | 18/18 · 18/18 | -37.8% | -40.6% | -6.4% | -5.92 | 14/18 | 15/18 |
| Session 2 | 12/12 · 12/12 | -55.7% | -45.8% | -6.4% | -8.51 | 11/12 | 12/12 |
| Session 3 | 12/12 · 12/12 | -0.1% | -22.3% | +7.8% | -3.74 | 8/12 | 9/12 |
| Session 4 | 12/12 · 12/12 | -15.2% | -27.2% | +1.1% | -4.20 | 9/12 | 9/12 |
| click | 12/12 · 12/12 | -15.0% | -23.3% | +16.0% | -4.47 | 9/12 | 9/12 |
| more-itertools | 12/12 · 12/12 | -17.4% | -37.6% | -7.4% | -4.42 | 9/12 | 11/12 |
| tomlkit | 12/12 · 12/12 | -42.6% | -35.7% | -5.6% | -4.95 | 10/12 | 10/12 |
| Block 1 | 9/9 · 9/9 | -15.5% | -21.9% | +13.5% | -3.84 | 8/9 | 7/9 |
| Block 2 | 9/9 · 9/9 | -8.7% | -25.2% | +2.0% | -4.10 | 6/9 | 8/9 |
| Block 3 | 9/9 · 9/9 | -55.2% | -37.1% | -3.7% | -6.52 | 8/9 | 7/9 |
| Block 4 | 9/9 · 9/9 | -13.0% | -43.5% | -8.7% | -5.10 | 6/9 | 8/9 |
| History 0 | 18/18 · 18/18 | -37.2% | -27.9% | +8.1% | -4.56 | 13/18 | 13/18 |
| History 1 | 18/18 · 18/18 | -15.4% | -36.3% | -6.3% | -4.81 | 15/18 | 17/18 |
| A earlier | 18/18 · 18/18 | -33.4% | -32.7% | +0.6% | -4.72 | 15/18 | 15/18 |
| J earlier | 18/18 · 18/18 | -19.8% | -31.6% | +0.6% | -4.92 | 13/18 | 15/18 |
| Earlier, sessions 2–3 | 12/12 · 12/12 | -19.9% | -27.0% | +9.3% | -4.81 | 11/12 | 11/12 |

**Timing varies substantially.** Rows A67 and J68 account for 132.34 s
of the 271.39 s net difference in sessions 2–4 (48.8%).
Leaving just that pair out changes the time comparison to -16.5%.
In the other direction J78 took 61.4% longer than A77.
These are descriptive checks. The score includes all pairs. The machine
was slow during part of this run. We cannot separate host and service
latency from the effect of supplying JSON.

Cumulative wall time includes the first session and its JSON input.

| Through session | A and J matched sequences | J ahead on time | Min time change | Max time change |
| --- | ---: | ---: | ---: | ---: |
| 1 | 12 | 12 | -65.0% | -41.4% |
| 2 | 12 | 12 | -85.7% | -33.2% |
| 3 | 12 | 12 | -77.4% | -19.5% |
| 4 | 12 | 12 | -75.7% | -14.9% |

After four sessions, A minus J ranged from +12.44 to +159.84 seconds
per workspace pair. The median was **+25.03 seconds**.
A positive difference is the time available for extra setup and review
before that particular sequence breaks even. A negative difference
means it already took longer. Human effort was not timed.
At equal effort otherwise, an extra **8.68 seconds per session**
on average would erase the observed time advantage of J across these
four-session sequences. This calculation spreads the full time difference
over all sessions, with installation already complete.

The net change in total tokens was -518,165. Cached input changed from
1,349,345 to 829,629. Uncached input changed from
246,977 to 250,310, and output
from 15,908 to 14,126. Counting only uncached input
and output, the change was **+0.6%**.
The following table uses the same hypothetical weights as before.

| Cached multiplier | Output multiplier | A units | J units | Change |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 1,612,230.0 | 1,094,065.0 | -32.1% |
| 0 | 1 | 262,885.0 | 264,436.0 | +0.6% |
| 0 | 4 | 310,609.0 | 306,814.0 | -1.2% |
| 0.1 | 4 | 445,543.5 | 389,776.9 | -12.5% |

Blocks one and two repeat the entire later set from the previous study,
including the fourth request that repeated a development draft. The row named *Earlier, sessions 2–3*
isolates sessions two and three in this first cohort, where
the earlier filter omitted the table. These are new A and J turns.

For blocks three and four, three fresh Codex conversations wrote one set
per project, four requests each. The introduction, goals and output
requirements were fixed. We retained exact repeats and compared each
request with all earlier drafts and preceding new requests. Exact matches
were 0/12. Ignoring case and whitespace, matches were 0/12.
Writer calls are outside timing, as are the other task design steps.

[Repeat assignments and writer text](evidence/repeat.json) ·
[Rebuild the JSON and regrade](snapshot.py) · [Compare two decisions](#inspect-two-opposite-release-decisions) · [Choose what to share](../docs/agents.md#choose-what-to-share)

These are known fixtures. The wording varies with the project and time.
The extra data can be too large or too sensitive for other tasks. Nothing
here tests automatic tool use, proves a win over a local script or
estimates savings on arbitrary coding work.

## Does the advantage depend on one workspace?

Each sequence covers sessions 2–4 for one project in one block. The
second column counts sequences with lower total token use than native
Codex, comparing sums over the same three tasks. Individual tasks can
still use more tokens.

For the last three columns, remove one matched sequence at a time from
both arms. Sum the remaining values for each arm, divide the assisted
sum by the native sum and subtract one. The ranges show the smallest
and largest percentage changes across those omissions.

| Comparison with A | Sequences using fewer tokens | Time change | Total token change | Fresh + output change |
| --- | ---: | ---: | ---: | ---: |
| Replication (K) | 6/6 | -50.2% to -47.3% | -51.9% to -49.7% | +2.6% to +11.5% |
| Opposite histories (K) | 12/12 | -23.6% to -19.7% | -29.5% to -26.4% | -2.6% to +3.3% |
| JSON repeat (J) | 12/12 | -29.6% to -15.0% | -34.3% to -30.3% | -3.8% to +3.8% |

Total token use fell throughout these checks. The direction can change
after removing cached input. Each range describes this sample only.
Repetitions share tasks and reports. These are neither confidence intervals
nor additional release criteria. All scored results use the full schedules.

## Additional diagnostics

These groups share the [208-turn recording](evidence/replication.jsonl)
except for humanize, which has its [own eight turns](evidence/limits.jsonl).
They do not contribute to any efficiency decision.

| Scope | Input | Right | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Rollback | A | 16/16 | 438.80 | 698,223 | 588,870 | 109,353 | 36 | 0 |
| Rollback | K | 16/16 | 349.80 | 547,547 | 451,201 | 96,346 | 26 | 0 |
| Policy | A | 4/4 | 111.58 | 171,254 | 145,296 | 25,958 | 9 | 0 |
| Policy | K | 4/4 | 81.55 | 135,068 | 109,189 | 25,879 | 6 | 0 |
| packaging | A | 8/8 | 216.56 | 354,665 | 302,470 | 52,195 | 19 | 0 |
| packaging | K | 8/8 | 180.48 | 277,497 | 212,184 | 65,313 | 13 | 0 |
| MarkupSafe | A | 8/8 | 231.50 | 416,027 | 360,115 | 55,912 | 23 | 0 |
| MarkupSafe | K | 8/8 | 223.55 | 413,034 | 361,341 | 51,693 | 23 | 0 |
| humanize | A | 4/4 | 95.00 | 156,373 | 131,176 | 25,197 | 8 | 0 |
| humanize | K | 4/4 | 104.63 | 171,186 | 144,669 | 26,517 | 9 | 0 |

| Scope | Input | Right | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| packaging first | A | 2/2 | 60.48 | 104,279 | 91,397 | 12,882 | 6 | 0 |
| packaging first | K | 2/2 | 62.53 | 104,038 | 91,277 | 12,761 | 6 | 0 |
| packaging 2–4 | A | 6/6 | 156.09 | 250,386 | 211,073 | 39,313 | 13 | 0 |
| packaging 2–4 | K | 6/6 | 117.96 | 173,459 | 120,907 | 52,552 | 7 | 0 |
| markupsafe first | A | 2/2 | 51.19 | 92,746 | 79,577 | 13,169 | 5 | 0 |
| markupsafe first | K | 2/2 | 54.28 | 107,703 | 93,369 | 14,334 | 6 | 0 |
| markupsafe 2–4 | A | 6/6 | 180.31 | 323,281 | 280,538 | 42,743 | 18 | 0 |
| markupsafe 2–4 | K | 6/6 | 169.27 | 305,331 | 267,972 | 37,359 | 17 | 0 |
| humanize first | A | 1/1 | 24.81 | 38,658 | 32,595 | 6,063 | 2 | 0 |
| humanize first | K | 1/1 | 30.50 | 52,180 | 45,726 | 6,454 | 3 | 0 |
| humanize 2–4 | A | 3/3 | 70.19 | 117,715 | 98,581 | 19,134 | 6 | 0 |
| humanize 2–4 | K | 3/3 | 74.12 | 119,006 | 98,943 | 20,063 | 6 | 0 |

- **Rollback.** After a real [pytest last-failed selection](lastfailed.py),
  an earlier case can fail again. K added context on 6/16 turns.
- **Policy.** The [four decisions](policy.py) vary which lanes remain
  blocked. The agent decides which lane matters.
- **Original names.** In the [two earlier projects](project-tests.md),
  packaging received 6/8 additions
  and MarkupSafe received 0/8.
  On packaging in sessions 2–4, fresh input plus output was
  33.7% higher with K. MarkupSafe had no earlier
  failures. Differences there cannot be credited to an evidence table.
- **humanize.** Some parameters contain spaces. K forwarded all four
  tasks unchanged. XML was still available through native tools.

## Incorrect assignments in the scored 0.2 studies

We kept all three [calibration sequences](evidence/calibration.jsonl)
on the development workload. These ran before the main replication and
do not contribute to a headline result.

| Scope | Input | Right | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| pre1 | A | 4/4 | 103.16 | 170,047 | 144,529 | 25,518 | 9 | 0 |
| pre1 | K | 4/4 | 75.37 | 118,929 | 94,378 | 24,551 | 5 | 0 |
| pre1 | S | 4/4 | 59.78 | 104,813 | 81,184 | 23,629 | 4 | 0 |
| pre2 | A | 3/4 | 103.06 | 170,976 | 137,906 | 33,070 | 9 | 0 |
| pre2 | K | 4/4 | 70.19 | 118,342 | 94,195 | 24,147 | 5 | 0 |
| pre2 | S | 4/4 | 73.31 | 118,522 | 94,231 | 24,291 | 5 | 0 |
| frozen | A | 3/4 | 102.03 | 169,746 | 144,707 | 25,039 | 9 | 0 |
| frozen | K | 4/4 | 58.46 | 91,869 | 60,730 | 31,139 | 3 | 0 |
| frozen | S | 4/4 | 79.35 | 118,638 | 94,361 | 24,277 | 5 | 0 |

Of the first 396 assignments, 2 failed. The [first JSON study](evidence/snapshot.json)
had one missing answer in 96 assignments, the interrupted turn.
The [repeat](evidence/repeat.json) had 0 failures in another 96 assignments.
To inspect actual answers and file contents, match `series` and `order` in
the linked JSONL files. For the two JSON studies, select the file first,
then match `order`. Both use the same series name.
See the separate judgments for the [tooltip test](tooltip.md) and
[bypass](evidence/passthrough.json).

| Series | Row | Arm | Project | Session | Discrepancy |
| --- | ---: | --- | --- | ---: | --- |
| pre2 | 6 | A | trial | 2 | pending |
| frozen | 6 | A | trial | 2 | pending |
| snapshot | 14 | A | more-itertools | 3 | interrupted, no answer or file |

In the second and third calibration rounds A omitted the new failures
`M0599` and `M0601` from `pending`. The request emphasized earlier failures
while the reference also required newly failing cases. Both responses
correctly recommended holding the release. The scores stand. These two
misses do not establish a better business decision.

## Verify without a model

From the source checkout on Python 3.11 or newer, use

```sh
python bench/verify.py --exact-source
python bench/upstream.py --exact-source
python bench/check_routing.py
python bench/check_tooltip.py
python -m unittest discover -s bench
```

The offline checks use the published job bank. If you also run the
optional [upstream collection](twins.md), first follow its isolation
and archive instructions. One prerequisite is missing from the original
plan. The collector creates only its destination, so create the parent
directory first. The `collected` directory must be new.

```sh
python -c "from pathlib import Path; Path('.private').mkdir(exist_ok=True)"
python bench/collect_twins.py archives .private/collected
```

### Inspect one missed request

From the repository root, run this in Python to inspect the first Click
reconciliation in the later wording set. It shows the original question,
recreates what each arm saw, checks the recorded input hash and prints
the actual answer next to the reference. Change the three arguments to
inspect another stage, project or block in the [schedule](twins.py).

```python
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, "bench")
import publication
import twins

project, stage, block = "click", 2, 3
task, files, (answer, lines) = twins.material(project, stage, block)
print(task.decode(), answer, lines)
for line in Path("bench/evidence/twins.jsonl").read_bytes().splitlines():
    row = json.loads(line)
    if (row["project"], row["stage"], row["block"]) != (project, stage, block):
        continue
    sent, route = publication.rebuilt(row["arm"], task, files)
    assert hashlib.sha256(sent).hexdigest() == row["sent_sha256"]
    print(row["order"], row["arm"], route, row["elapsed_ns"] / 1e9)
    print(sent[len(task) :].decode(), row["answer"], row["file_lines"])
```

### Inspect two opposite release decisions

Why keep the middle reports? In the first project, Click, the final
question and final job are identical across blocks 1 and 2. Only
`2-primary.xml` differs among the supplied files. One history allows
promotion and the other blocks it. To see the effect, run this Python
snippet from the repository root. It uses the first wording set in **both**
JSON studies and checks all eight original input digests. No model is needed.

```python
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, "bench")
import snapshot

for name in ("snapshot", "repeat"):
    study = json.loads(Path(f"bench/evidence/{name}.json").read_bytes())
    prior_task = prior_files = None
    for row in study["rows"]:
        block = row["block"]
        if row["project"] != "click" or row["stage"] != 4 or block > 2:
            continue
        task, files, (expected, _) = snapshot.material(study["writer"], "click", 4, block)
        if block == 1:
            prior_task, prior_files = task, files
        else:
            assert prior_task == task and files.keys() == prior_files.keys()
            assert [f for f in files if files[f] != prior_files[f]] == ["reports/2-primary.xml"]
        sent = task if row["arm"] == "A" else snapshot.replay(task, files)
        assert hashlib.sha256(sent).hexdigest() == row["sent_sha256"]
        answer = json.loads(row["answer"]) if row["complete"] else {}
        print(name, row["order"], row["arm"], expected["promote"], answer.get("promote"))
```

The columns are study, row number, arm, expected `promote` and recorded
`promote`. That boolean is just one part of the score. Both arms must also
identify the blockers, report advisory cases and count recoveries. For the
actual input, inspect `sent.decode()` inside the loop.

### What the verifier checks

The [combined verifier](verify.py) reads 1,008 archived and 396 newer
assignments, plus 12 tooltip turns, two sets of 96 JSON study turns and
12 fresh bypass turns (1,620 tasks, including native comparisons).
The four blind grading calls and the question authors are separate. Each series retains its own denominator. The [recording
checker](publication.py) verifies the [file hashes](evidence/measurements.json),
rebuilds the schedule and assignment digests and checks per-row scores.
On replication it compares the ordered requests, input digests and sent
bytes with the earlier records. The original packaging and MarkupSafe
checks have normalized XML hashes and recorded evidence. To regenerate
those inputs too, [collect the six reports](project-tests.md) and give
`--reports` to `bench/upstream.py`.

For the new cases, the verifier rebuilds the XML from the [job bank](evidence/twin-jobs.json),
runs the filter and the matched script offline, and recomputes the expected
answers from event histories. The [statistics](metrics.py) report the
release gate and generalization check separately. The [tooltip follow-up](tooltip.md)
has its own observations and question. None of its scores enter either gate.

The exact source flag compares the measured runtime, plans, inputs and
listed study code with the freeze for this release. It does not certify
the entire checkout. Two early calibration builds used different filters.
The current code reproduces the same bytes for these calibration tasks.
Task and input digests are SHA-256. The queue and signature summaries use
compact JSON with sorted keys and ASCII escaping. The input-file map for
each row keeps the original sorted-key JSON spacing. `file_lines` is the
actual order at handoff and `file_sha256` checks the original bytes,
including line endings. An empty file and a missing file are different.

The verifier also pins the bytes of [the repeat decision](repeat.md)
and checks the recorded protocol digests in order. These digests refer
to private runner records, which differ from the public plan.
The local runner checked the source, input hashes and process records.
Raw command output, host paths and session identifiers stay private.
Digests let someone with the original recordings compare them. They do not
independently authenticate a service call or prove the time of a freeze.

### Optional live replication

The timed studies used the installed Codex CLI 0.179.0 on Windows 11. The model list
reported `gpt-6.3-astra` with medium effort as default. The invocations
did not override model or effort. This alias can change. The local
default does not identify the exact model that served each request.

Review the [sharing and sandbox notes](README.md#new-live-comparison-on-windows)
first. A live run consumes your own quota and sends the task, potentially
including tool output and paths, to the model provider. Use only public,
reviewed inputs and a new private output directory for each run. The
[Windows runner](rerun.py) supports `--live all` (104), `near` (32),
`lastfailed` (32), `upstream` (32, requires `--reports`) and `policy` (8).
`calibration` runs a single 12-turn sequence on the current version.
`twins` runs the 144 paired-history assignments and `limits` runs eight.
The runner is for a new measurement. It will not overwrite the publication.
The tooltip and bypass tests and both JSON runs have offline input and
score verification.
For a new live JSON comparison, use the [separate procedure](snapshot.md)
with the published writer text. The Windows runner does not start those
turns or request model judgments.

### Separate MCP smoke check

After the timed studies, we used the bundled Codex CLI
0.180.0-alpha.5.1 for this separate check. In an empty working folder
we configured a single stdio server with
the two [TOML reports](../examples/green.py). The XML files were outside
the working folder. We asked Codex the following question.

> Which primary CI test failures remain unverified after our partial rerun? Return only a JSON array of the IDs inside the brackets of those test names. Keep the project unchanged.

The CLI recorded a completed `rerun_evidence` call. The six IDs in the
answer matched the missing tests. The following excerpt lists the effective
tool arguments, returned IDs and final answer. The hashes identify the
portable CLI and the private Codex event stream. They cannot authenticate
a model response on their own.

```json
{
  "calls": [
    {
      "tool": "rerun_evidence",
      "status": "completed",
      "group": "unresolved",
      "offset": 0,
      "ids": [
        "T0613",
        "T0733",
        "T0745",
        "T0773",
        "T0809",
        "T0817"
      ]
    }
  ],
  "answer": [
    "T0613",
    "T0733",
    "T0745",
    "T0773",
    "T0809",
    "T0817"
  ],
  "pyz_sha256": "6e2ba5899e136ecc37694a713d74935cd8b68a4a9c3511214d34031ea867f0b8",
  "stream_sha256": "25c5628c3c4c314ba4c5f9c5fa83930d8d63e8ea58c2061618857ede88b344c1"
}
```

Four earlier builds also passed this configuration check. These runs are
separate from the timing study and do not establish a discovery rate.
To repeat this on your machine, follow the [MCP guide](../docs/agents.md)
and ask the same question.
