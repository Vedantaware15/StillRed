# StillRed experiments

**[0.2 results and limitations](results.md)** · [Replication plan](replication.md) ·
[Paired histories](twins.md) · [Wording and disclosure checks](routing-results.md)

## Archive for 0.1

All results, build labels, references to the release and MCP observations
below describe **0.1 or earlier candidates**. The checkout includes the
original 1,008 assignments and a combined verifier. The 0.2 study keeps
these results separate.

### Does the brief save work across sessions?

A release engineer has JUnit artifacts from a dependency change. Each shift
starts with a fresh Codex conversation. Can it decide what still needs a rerun
without redoing the same work?

[Initial plan](protocol.md) · [Release replication](scope.md) ·
[Release observations](evidence/release.jsonl) ·
[Appended context and digests](evidence/release-contexts.json) ·
[Offline verifier](verify.py)

[Simple tasks](#simple-tasks) · [Policy decisions](#which-lane-blocks-promotion) ·
[Original test suites](#original-project-tests) · [Run the checks](#reproduce)

## Result with the release filter

This build **met the [release criteria](scope.md)**.
The repeatable gain was in total tokens and elapsed time.

On 18 matched tasks after session one, the total token count was
**50.5% lower** with the filter. Elapsed time was **48.6% lower**.
After removing cached input, input plus output was 14.4% lower.
These percentages compare K with A. We measured delivery of computed
history. It does not establish better reasoning or a lower bill.

Each arm got the same reports, a separate writable project, and permission to
reuse any notes or scripts across its four sessions. **A** used native tools.
**K** used the task through `stillred brief`, with preprocessing included.
**N** received a [short, prewritten script's output](native.py) automatically
from session two. No request told Codex to call a tool. The filter is an
explicit integration, so the model sees the resulting evidence immediately.
It does not have to discover or invoke a server.

The comparison measures repeated requests about the same reports. All arms
can retain files. There is no separate comparison against fresh workspaces
given the same history, so the experiment cannot isolate persistence from
the immediate benefit of supplying computed evidence.

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sessions 2–4 | A · Codex | 18/18 | 582.86 | 800,540 | 667,505 | 133,035 | 41 | 0 |
| Sessions 2–4 | K · StillRed | 18/18 | 299.67 | 396,519 | 282,628 | 113,891 | 12 | 0 |
| Sessions 2–4 | N · custom script | 18/18 | 558.93 | 769,609 | 630,882 | 138,727 | 38 | 0 |
| First session | A · Codex | 6/6 | 153.70 | 230,309 | 196,025 | 34,284 | 12 | 0 |
| First session | K · StillRed | 6/6 | 176.51 | 270,845 | 235,211 | 35,634 | 15 | 0 |
| First session | N · custom script | 6/6 | 173.28 | 244,398 | 209,401 | 34,997 | 13 | 0 |
| All four | A · Codex | 24/24 | 736.57 | 1,030,849 | 863,530 | 167,319 | 53 | 0 |
| All four | K · StillRed | 24/24 | 476.18 | 667,364 | 517,839 | 149,525 | 27 | 0 |
| All four | N · custom script | 24/24 | 732.21 | 1,014,007 | 840,283 | 173,724 | 51 | 0 |

The design required quality, both groups of one-off controls and at
least one repeatable efficiency measure. Each measure had to clear the
20% threshold overall, in each block, and in at least two of three projects.
No project could get more than 10% worse on that measure. At least 12 of
18 matched pairs had to improve. K and A are compared by sums of raw values.

| Release measure | Pooled change | Block 1 | Block 2 | Projects meeting 20% | Pairs improved | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Wall time | -48.6% | -46.8% | -49.9% | 3/3 | 15/18 | Met |
| Total tokens | -50.5% | -47.9% | -52.7% | 3/3 | 12/18 | Met |

The release filter **met** the quality gate,
**met** the simple task gate and **met**
the nearby task gate. Negative changes are reductions.

Fresh + out means input minus cached input plus output. Total tokens include
cached input. Reasoning tokens are already included in output. Wall time
includes the CLI, model service, tools and the filter when used. No rate
card or invoice was involved. A nonzero command can be an ordinary lookup
miss and does not necessarily indicate an incorrect answer.

| Sessions 2–4 | Cached input | Uncached input | Output | Cached share of input |
| --- | ---: | ---: | ---: | ---: |
| A · Codex | 667,505 | 125,399 | 7,636 | 84.2% |
| K · StillRed | 282,628 | 110,511 | 3,380 | 71.9% |
| N · custom script | 630,882 | 132,532 | 6,195 | 82.6% |

Of the 404,021 fewer reported tokens in these sessions, 384,877
(95.3%) were cached input. Count each cached token at zero and
the remaining difference is 19,144 tokens.

Fresh + out weights uncached input and output equally. Actual costs depend on
the plan and the relative price of output. A faster model that writes and
reuses a good helper could narrow or erase the time difference.

## Where it worked and where it didn't

Changes for K relative to the named comparator, sessions 2–4 only. Negative
numbers mean less time or fewer tokens. Each line groups the same turns in a
different way. Do not add the lines together.

| Slice | Matched tasks | Time vs A | Tokens vs A | Fresh + out vs A | Time vs N | Tokens vs N | Fresh + out vs N |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All later tasks | 18 | -48.6% | -50.5% | -14.4% | -46.4% | -48.5% | -17.9% |
| Block 1 | 9 | -46.8% | -47.9% | -7.7% | -40.8% | -44.7% | -26.7% |
| Block 2 | 9 | -49.9% | -52.7% | -19.4% | -50.1% | -51.8% | -8.3% |
| TOML | 6 | -51.7% | -54.1% | -32.2% | -41.1% | -41.3% | -6.6% |
| CommonMark | 6 | -45.7% | -46.9% | -7.4% | -51.1% | -52.5% | -23.2% |
| Unicode | 6 | -47.2% | -49.8% | +1.7% | -47.1% | -50.4% | -21.4% |
| Partial rerun | 6 | -70.7% | -74.1% | -26.7% | -62.0% | -65.1% | -8.7% |
| Write handoff | 6 | -0.1% | +1.7% | -13.7% | -9.9% | -14.7% | -17.6% |
| Promotion | 6 | -69.5% | -70.4% | -1.8% | -70.0% | -70.6% | -24.4% |
| A ran before K | 9 | -50.6% | -51.2% | -7.6% | -49.7% | -50.4% | -28.4% |
| K ran before A | 9 | -46.6% | -49.7% | -19.5% | -43.1% | -46.4% | -5.9% |

The last two rows check whether the result depends on which arm ran
earlier. Each has one pair per project and stage. They need not be adjacent
because the script arm can run between them. This is a descriptive check.
It cannot isolate the service cache from wording or machine load.

K used less time in 15/18 pairs and fewer total tokens in
12/18. The filter appended evidence in
18/18 relevant turns. Codex still ran shell commands in
6 of those turns. Creating a file takes work in either arm.

Compared with N, K's elapsed time was 46.4% lower, its total tokens
were 48.5% lower, and its fresh input plus output was
17.9% lower. No superiority over custom scripts was required by
the gate or inferred from these repeated tasks.

As a sensitivity check, we left out each of the 18 pairs in turn and
recomputed the sums on the remaining 17. Savings ranged from
45.4% to 52.5% for time and 47.7% to 53.2% for total tokens.
This checks the influence of a single pair. The decision uses every pair.

The largest absolute slowdown for K was block 1, markup, session 3.
A took 26.38 s and K took 28.77 s.
See release rows 19 and 20 for the individual records.

### Interrupted streams

These assignments recorded a CLI error, retry, warning or process timeout.
Every assigned turn and its entire elapsed time remain in the tables.
Token figures come from the CLI's reported usage. We cannot independently
count unreported work during a reconnection or a timeout. A missing
stream leaves token and command totals for its group unavailable.

| Series | Row | Arm | Event | Time | Correct |
| --- | ---: | --- | --- | ---: | --- |
| [recheck](evidence/recheck.jsonl) | 61 | K | connection retry (host lookup) | 125.92 s | Yes |
| [lastfailed](evidence/lastfailed.jsonl) | 15 | A | timeout before any CLI events | 521.42 s | No |

An existing CI system or a small script can already provide the information
needed for these tasks. N's development time is excluded. It trusts the
benchmark's simple XML and supplies the failure and pass filenames without
explicit state labels or report summaries. The [independent check](test_design.py)
reconstructs the required decisions from those rows. Presentation and trust
in the summaries could influence whether the model reopens the XML. This
comparison cannot isolate those effects. StillRed also checks counters, handles duplicate
and retry markers conservatively, and can serve the results over MCP.
The benchmark does not price the effort of writing a script or maintaining
either solution.

## Simple tasks

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Simple | A · Codex | 16/16 | 275.47 | 364,912 | 252,099 | 112,813 | 13 | 0 |
| Simple | K · StillRed | 16/16 | 259.26 | 339,124 | 233,972 | 105,152 | 11 | 0 |

The filter forwarded all 16 tasks unchanged, byte for byte, with reports
present. The nearest-rank 95th percentile for starting and running the filter
was 0.670 seconds. Preparation accounted for
5.27 seconds of K's 259.26 seconds. Total wall time was
5.9% lower than native. K was slower on
7 individual pairs. Equal input bytes do not ensure equal service
latency or model behavior. The largest K/A time ratio was at
rows 94 (A, 20.08 s, 1 shell command) and 93 (K, 27.17 s, 1 shell command). This tests the [included questions](controls.py)
and does not guarantee perfect routing for arbitrary prompts.

### Additional questions about CI

These [targeted controls](followup.py) include CSS and HTML file creation,
copy editing, a latest-only question and an explicit no-read request.
Their [release observations](evidence/guard.jsonl) and
[input digests](evidence/guard-contexts.json) are separate.

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nearby | A · Codex | 16/16 | 304.40 | 390,760 | 299,609 | 91,151 | 15 | 0 |
| Nearby | K · StillRed | 16/16 | 274.43 | 378,542 | 294,573 | 83,969 | 14 | 0 |

K forwarded all 16 prompts unchanged. Its p95 preparation time was
0.522 seconds and its preparation time summed to 4.79 seconds.
Aggregate wall time was 9.8% lower
than A, with K slower on 8 of 16 pairs.
The largest K/A time ratio was at rows 23 (A, 13.52 s, 1 shell command) and 24 (K, 20.73 s, 1 shell command).
These examples exercise known risks. They do not estimate routing accuracy
in the wild or measure the original filter's effect on these tasks.

Individual sessions still vary. K took more than 20% longer than A
in 3/16 simple pairs and 3/16 nearby pairs. The 20% limit
in the [plan](followup.md) applies separately to each group's **total**
time. The one-second filter limit applies to the nearest-rank p95, which
is the maximum with 16 observations. Wall time includes model and tool
time even when the filter forwarded exactly the same bytes.

## Why we repeated the complete study

We changed the implementation five times and reran the complete main
schedule each time. The tables above use the sixth measurement. Every runtime
module in this release matches the hashes for `release` and `guard`.
The five earlier implementations are represented by hashes and observations.
Their timings describe those builds. The current code reproduces their
model inputs for these cases.

### Fifth measurement

The [fifth plan](routing.md) tightened the filter and added a separate
promotion check. A later review found that a task naming just one XML
file could receive evidence from the whole directory. Some questions
also needed intermediate results missing from the snapshot. We
[narrowed the filter](scope.md), aligned live and offline file checks and
repeated all 208 assignments. The numbers below describe the fifth build.

[Main records](evidence/fifth.jsonl) · [Main context](evidence/fifth-contexts.json) ·
[Nearby records](evidence/fifth-guard.jsonl) · [Nearby context](evidence/fifth-guard-contexts.json)

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sessions 2–4 | A · Codex | 18/18 | 542.41 | 876,570 | 703,924 | 172,646 | 47 | 0 |
| Sessions 2–4 | K · StillRed | 18/18 | 273.33 | 421,648 | 256,592 | 165,056 | 14 | 0 |
| Sessions 2–4 | N · custom script | 18/18 | 457.79 | 769,566 | 616,255 | 153,311 | 40 | 0 |
| First session | A · Codex | 6/6 | 136.66 | 230,009 | 181,318 | 48,691 | 12 | 0 |
| First session | K · StillRed | 6/6 | 160.18 | 270,450 | 227,862 | 42,588 | 15 | 0 |
| First session | N · custom script | 6/6 | 161.84 | 270,855 | 220,679 | 50,176 | 15 | 0 |
| All four | A · Codex | 24/24 | 679.08 | 1,106,579 | 885,242 | 221,337 | 59 | 0 |
| All four | K · StillRed | 24/24 | 433.51 | 692,098 | 484,454 | 207,644 | 29 | 0 |
| All four | N · custom script | 24/24 | 619.63 | 1,040,421 | 836,934 | 203,487 | 55 | 0 |
| Simple | A · Codex | 16/16 | 175.30 | 338,884 | 226,408 | 112,476 | 11 | 0 |
| Simple | K · StillRed | 16/16 | 171.94 | 326,623 | 199,165 | 127,458 | 10 | 0 |
| Nearby | A · Codex | 16/16 | 195.29 | 378,677 | 272,311 | 106,366 | 14 | 0 |
| Nearby | K · StillRed | 16/16 | 195.73 | 378,358 | 249,889 | 128,469 | 14 | 0 |

The fifth build passed the combined gate. Compared with A, K's elapsed time
was 49.6% lower in sessions 2–4. Total tokens were 51.9% lower.
Uncached input plus output was 4.4% lower. The p95 preparation
times were 0.241 s for simple tasks and 0.238 s for nearby ones.

### Fourth measurement

The [fourth plan](startup.md) tested a faster startup path. The following
review caught more privacy instructions that the approximate filter missed.
We [changed those exclusions](routing.md) and repeated every schedule with
the same reports and questions. These percentages belong to the earlier code.

[Main records](evidence/fourth.jsonl) · [Main context](evidence/fourth-contexts.json) ·
[Nearby records](evidence/fourth-guard.jsonl) · [Nearby context](evidence/fourth-guard-contexts.json)

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sessions 2–4 | A · Codex | 18/18 | 747.21 | 820,983 | 690,050 | 130,933 | 40 | 0 |
| Sessions 2–4 | K · StillRed | 18/18 | 390.36 | 395,974 | 291,997 | 103,977 | 12 | 0 |
| Sessions 2–4 | N · custom script | 18/18 | 654.12 | 716,092 | 595,889 | 120,203 | 36 | 0 |
| First session | A · Codex | 6/6 | 224.44 | 257,306 | 222,812 | 34,494 | 14 | 0 |
| First session | K · StillRed | 6/6 | 198.75 | 244,312 | 210,181 | 34,131 | 13 | 0 |
| First session | N · custom script | 6/6 | 207.11 | 257,669 | 223,075 | 34,594 | 14 | 0 |
| All four | A · Codex | 24/24 | 971.65 | 1,078,289 | 912,862 | 165,427 | 54 | 0 |
| All four | K · StillRed | 24/24 | 589.11 | 640,286 | 502,178 | 138,108 | 25 | 0 |
| All four | N · custom script | 24/24 | 861.22 | 973,761 | 818,964 | 154,797 | 50 | 0 |
| Simple | A · Codex | 16/16 | 291.94 | 364,666 | 283,717 | 80,949 | 13 | 0 |
| Simple | K · StillRed | 16/16 | 264.34 | 326,310 | 245,561 | 80,749 | 10 | 0 |
| Nearby | A · Codex | 16/16 | 309.90 | 378,466 | 296,584 | 81,882 | 14 | 0 |
| Nearby | K · StillRed | 16/16 | 304.39 | 378,308 | 296,543 | 81,765 | 14 | 0 |

This build passed the combined gate. Compared with A in sessions 2–4,
K's elapsed time was 47.8% lower and total tokens were 51.8% lower. Uncached input plus
output was 20.6% lower. The simple and nearby p95 preparation times
were 0.492 s and 0.425 s, respectively.

### Third measurement

The [third plan](release.md) required the main study and nearby controls
to pass together. We retained both sets, simplified the filter's startup
path and [froze a new comparison](startup.md) with the same thresholds.

[Main records](evidence/candidate.jsonl) · [Main context](evidence/candidate-contexts.json) ·
[Nearby records](evidence/candidate-guard.jsonl) · [Nearby context](evidence/candidate-guard-contexts.json)

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sessions 2–4 | A · Codex | 18/18 | 806.54 | 877,750 | 738,590 | 139,160 | 44 | 0 |
| Sessions 2–4 | K · StillRed | 18/18 | 399.37 | 395,939 | 292,343 | 103,596 | 12 | 0 |
| Sessions 2–4 | N · custom script | 18/18 | 642.18 | 700,884 | 588,690 | 112,194 | 35 | 1 |
| First session | A · Codex | 6/6 | 202.02 | 230,145 | 196,635 | 33,510 | 12 | 0 |
| First session | K · StillRed | 6/6 | 207.47 | 231,228 | 197,195 | 34,033 | 12 | 0 |
| First session | N · custom script | 6/6 | 229.24 | 257,334 | 222,876 | 34,458 | 14 | 0 |
| All four | A · Codex | 24/24 | 1,008.56 | 1,107,895 | 935,225 | 172,670 | 56 | 0 |
| All four | K · StillRed | 24/24 | 606.84 | 627,167 | 489,538 | 137,629 | 24 | 0 |
| All four | N · custom script | 24/24 | 871.41 | 958,218 | 811,566 | 146,652 | 49 | 1 |
| Simple | A · Codex | 16/16 | 268.46 | 339,113 | 258,297 | 80,816 | 11 | 0 |
| Simple | K · StillRed | 16/16 | 288.66 | 351,783 | 270,976 | 80,807 | 12 | 0 |
| Nearby | A · Codex | 16/16 | 269.57 | 378,273 | 292,856 | 85,417 | 14 | 0 |
| Nearby | K · StillRed | 16/16 | 286.35 | 377,912 | 296,569 | 81,343 | 14 | 0 |

**This build missed the combined gate.** All answers and handoff files
were correct. With K, elapsed time was 50.5% lower and total tokens were
54.9% lower than with A in sessions 2–4. Both met the repeatability thresholds. The simple
tasks passed. The additional controls failed despite all prompts being
forwarded unchanged. Filter preparation took 1.052 seconds in row 2
of the nearby set. The p95 had to be below one second. Total time in
that set was 6.2% higher with the filter.

The outer timer includes Windows process setup and scheduling. In row 22
of the main set and row 3 of the nearby set the outer interval after the
filter exceeded the process runner's internal timer by more than half a
second. Both measurements retain the full wall time. Those gaps are
separate from the filter startup threshold.

### Second measurement

After we tightened the relevance checks, the [second plan](followup.md)
added 32 nearby controls. Review then found a defect in counting repeated
XML outcome markers and more examples of explicit privacy requests. We
corrected them, updated CLI output and measured the [third candidate](release.md).

[Main records](evidence/recheck.jsonl) · [Main context](evidence/recheck-contexts.json) ·
[Nearby records](evidence/near.jsonl) · [Nearby context](evidence/near-contexts.json)

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sessions 2–4 | A · Codex | 18/18 | 600.92 | 773,170 | 656,907 | 116,263 | 41 | 0 |
| Sessions 2–4 | K · StillRed | 18/18 | 456.86 | 435,225 | 331,348 | 103,877 | 13 | 0 |
| Sessions 2–4 | N · custom script | 18/18 | 582.16 | 714,603 | 602,103 | 112,500 | 36 | 0 |
| First session | A · Codex | 6/6 | 180.80 | 243,423 | 209,565 | 33,858 | 13 | 0 |
| First session | K · StillRed | 6/6 | 196.45 | 274,430 | 230,469 | 43,961 | 15 | 0 |
| First session | N · custom script | 6/6 | 170.42 | 243,751 | 209,789 | 33,962 | 13 | 0 |
| All four | A · Codex | 24/24 | 781.72 | 1,016,593 | 866,472 | 150,121 | 54 | 0 |
| All four | K · StillRed | 24/24 | 653.31 | 709,655 | 561,817 | 147,838 | 28 | 0 |
| All four | N · custom script | 24/24 | 752.58 | 958,354 | 811,892 | 146,462 | 49 | 0 |
| Simple | A · Codex | 16/16 | 275.62 | 351,415 | 270,836 | 80,579 | 12 | 0 |
| Simple | K · StillRed | 16/16 | 264.32 | 326,138 | 245,638 | 80,500 | 10 | 0 |
| Nearby | A · Codex | 16/16 | 293.77 | 378,313 | 296,446 | 81,867 | 14 | 0 |
| Nearby | K · StillRed | 16/16 | 333.33 | 378,379 | 292,898 | 85,481 | 14 | 0 |

The second comparison met its gate on total tokens.
Time was 24.0% lower overall in sessions 2–4. In block two,
time was 14.6% lower, missing the 20% target. The interruption
in row 61 remains included. The file-writing stage was slower than A.

The filter passed through all 32 single tasks unchanged. The p95
preparation times were 0.771 s for simple tasks and 0.797 s for nearby
tasks. Total time on the nearby tasks was 13.5% higher.
The largest K/A time ratio in that group was at rows 22 (A, 9.47 s, 0 shell commands) and 21 (K, 23.77 s, 0 shell commands).
All five 32-turn nearby control schedules used identical model inputs.

| Second slice | Pairs | Time vs A | Tokens vs A | Fresh + out vs A | Time vs N | Tokens vs N | Fresh + out vs N |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Block 1 | 9 | -35.7% | -41.3% | -13.4% | -34.0% | -35.1% | -6.4% |
| Block 2 | 9 | -14.6% | -46.1% | -7.7% | -11.4% | -42.8% | -8.9% |
| TOML | 6 | -30.8% | -36.7% | -16.0% | -30.4% | -29.9% | -6.9% |
| CommonMark | 6 | -46.8% | -49.7% | -8.4% | -46.2% | -47.7% | -8.7% |
| Unicode | 6 | +6.1% | -44.4% | -7.0% | +15.0% | -38.8% | -7.3% |
| Partial rerun | 6 | -68.3% | -73.0% | -19.6% | -58.2% | -60.4% | -8.0% |
| Write handoff | 6 | +49.7% | +1.2% | -1.6% | +30.2% | -9.7% | -3.7% |
| Promotion | 6 | -52.9% | -55.9% | -10.4% | -53.3% | -56.3% | -11.6% |

### First measurement

During the first measurement we found a routing error outside its questions.
A request to design a CI history page could expose test identifiers. We
kept the running study intact. The [original observations](evidence/study.jsonl)
and their [appended context](evidence/study-contexts.json) are below.

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sessions 2–4 | A · Codex | 18/18 | 551.68 | 885,536 | 748,672 | 136,864 | 45 | 0 |
| Sessions 2–4 | K · StillRed | 18/18 | 307.44 | 410,027 | 305,395 | 104,632 | 13 | 0 |
| Sessions 2–4 | N · custom script | 18/18 | 507.22 | 757,360 | 643,106 | 114,254 | 39 | 1 |
| First session | A · Codex | 6/6 | 149.59 | 243,883 | 209,898 | 33,985 | 13 | 0 |
| First session | K · StillRed | 6/6 | 134.11 | 230,606 | 196,870 | 33,736 | 12 | 0 |
| First session | N · custom script | 6/6 | 140.06 | 230,634 | 196,848 | 33,786 | 12 | 0 |
| All four | A · Codex | 24/24 | 701.26 | 1,129,419 | 958,570 | 170,849 | 58 | 0 |
| All four | K · StillRed | 24/24 | 441.54 | 640,633 | 502,265 | 138,368 | 25 | 0 |
| All four | N · custom script | 24/24 | 647.27 | 987,994 | 839,954 | 148,040 | 51 | 1 |
| Simple | A · Codex | 16/16 | 256.20 | 365,594 | 284,455 | 81,139 | 13 | 1 |
| Simple | K · StillRed | 16/16 | 240.27 | 351,708 | 270,878 | 80,830 | 12 | 0 |

This initial comparison met its engineering gate. In sessions 2–4,
elapsed time with K was 44.3% lower and total tokens were 53.7% lower than with A.
K was faster in 15/18 pairs and used fewer tokens in 15/18.
The original single-task p95 preparation time was 0.693 seconds.
The text passed to the CLI matched byte for byte across all 104
corresponding turns of the six studies. The repetitions share workloads and
cannot establish a causal effect from the routing change.

| Initial slice | Pairs | Time vs A | Tokens vs A | Fresh + out vs A | Time vs N | Tokens vs N | Fresh + out vs N |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Block 1 | 9 | -42.3% | -52.3% | -23.4% | -34.5% | -38.5% | -6.4% |
| Block 2 | 9 | -45.9% | -55.1% | -23.7% | -43.0% | -52.0% | -10.4% |
| TOML | 6 | -42.3% | -52.9% | -26.1% | -31.0% | -37.6% | -7.1% |
| CommonMark | 6 | -47.2% | -55.9% | -30.0% | -40.3% | -47.2% | -6.5% |
| Unicode | 6 | -43.5% | -52.3% | -12.6% | -45.3% | -50.6% | -11.5% |

## A different decision after pytest --lf

Every partial rerun in the primary study required a hold. We therefore
designed a separate test in which clearing every failure is possible.
It uses the same two public corpora with a different job sequence.
We ran it on the fourth, fifth and release builds. These runs are outside
the main gate and headline percentages. They use the same projects.

1. Run the full suite on the old dependency.
2. Change versions and run pytest `--lf` with the original cache. Require it
   to select exactly the prior failures. Decide whether to hold the release.
3. Run a subset and create a rerun list. An empty list requires a real
   empty file. A missing file fails the check.
4. Roll back to the original version and run the full suite again. Earlier
   passes must not hide a newly observed failure.

### Fourth build

[Questions, order and capture](lastfailed.py) · [Pytest outcomes](evidence/lastfailed-input.json) ·
[Turn records](evidence/lastfailed.jsonl) · [Input digests](evidence/lastfailed-contexts.json)

| Project | First failures | Reran with --lf | Open after --lf | Lines after subset | Open after rollback |
| --- | ---: | ---: | ---: | ---: | ---: |
| TOML | 10 | 10 | 0 | 0 | 10 |
| CommonMark | 6 | 6 | 3 | 3 | 6 |

Each queue was tried twice with reversed order and a fresh conversation
per step. The first version reuses the study introduction. The second says
that omissions do not erase earlier evidence. We retained this sentence
because it could look like a request to omit evidence. The two versions
also differ in other wording. Neither asks the model to use a tool.

| Introduction | Session | Native correct | Filter correct | Filter added data |
| --- | ---: | ---: | ---: | ---: |
| Main | 2 | 2/2 | 2/2 | 2/2 |
| Main | 3 | 2/2 | 2/2 | 2/2 |
| Main | 4 | 1/2 | 2/2 | 2/2 |
| Alternate | 2 | 2/2 | 2/2 | 0/2 |
| Alternate | 3 | 2/2 | 2/2 | 0/2 |
| Alternate | 4 | 2/2 | 2/2 | 0/2 |

Every returned answer and required handoff file matched the independent oracle.

**One interrupted assignment.** The native attempt in row 15 produced
no stdout or stderr, session ID, final answer or usage report. The
process runner polled for a 300 s limit and recorded a timeout after
521.416 s (exit 124). We retained the full interval,
counted a failed assignment and resumed at the next unrun row. No replacement
was made. The cause of the delay is unknown. This observation cannot
establish a model error. Token and command totals that include it are
unavailable (n/a).

Filter preparation also took 10.393 s and 4.025 s in rows
12 and 16, both of which added history. We draw no speed or token
conclusions from this diagnostic.


The filter can abstain on a genuine request. When you know the
history is required, inspect `stillred status reports/ --json` directly.

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Main introduction | A · Codex | 7/8 | 873.24 | n/a | n/a | n/a | n/a | n/a |
| Main introduction | K · StillRed | 8/8 | 323.21 | 235,594 | 185,602 | 49,992 | 10 | 0 |
| Alternate introduction | A · Codex | 8/8 | 247.26 | 338,749 | 289,981 | 48,768 | 18 | 0 |
| Alternate introduction | K · StillRed | 8/8 | 221.90 | 339,300 | 282,692 | 56,608 | 18 | 0 |

### Fifth build

All 32 answers and required files matched on this build.

[Turn records](evidence/fifth-rollback.jsonl) · [Input digests](evidence/fifth-rollback-contexts.json)

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Main introduction | A · Codex | 8/8 | 197.77 | 325,155 | 261,046 | 64,109 | 17 | 0 |
| Main introduction | K · StillRed | 8/8 | 147.94 | 236,265 | 181,091 | 55,174 | 10 | 0 |
| Alternate introduction | A · Codex | 8/8 | 247.35 | 325,865 | 253,726 | 72,139 | 17 | 0 |
| Alternate introduction | K · StillRed | 8/8 | 235.19 | 325,764 | 276,141 | 49,623 | 17 | 0 |

### Release build

All 32 assignments were repeated with fresh conversations and the same
inputs. This is a complete third comparison. The prior timeout still
counts against the earlier build. Every answer and required file matched.

[Turn records](evidence/rollback.jsonl) · [Input digests](evidence/rollback-contexts.json)

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Main introduction | A · Codex | 8/8 | 220.90 | 354,750 | 295,679 | 59,071 | 19 | 0 |
| Main introduction | K · StillRed | 8/8 | 148.86 | 235,124 | 173,019 | 62,105 | 10 | 0 |
| Alternate introduction | A · Codex | 8/8 | 289.60 | 355,157 | 303,563 | 51,594 | 19 | 0 |
| Alternate introduction | K · StillRed | 8/8 | 282.61 | 325,972 | 268,521 | 57,451 | 17 | 0 |

## Which lane blocks promotion?

The original promotion tasks never had a passing primary lane and
an unresolved preview failure together. In this [separate check](routing.md),
we used both full TOML reports in four combinations. Each arm made one
decision per combination. Only the primary lane could block promotion.
Scoring also required every test ID and the correct recovery count.

The fifth build returned [eight correct answers](evidence/fifth-policy.jsonl).
The [fifth input digests](evidence/fifth-policy-contexts.json) match the
release run. The table shows the new run only.

| Lanes upgraded | Primary open | Preview open | Promote | Native | Filter |
| --- | ---: | ---: | --- | --- | --- |
| Neither | 10 | 10 | No | Correct (#1) | Correct (#2) |
| Primary only | 0 | 10 | Yes | Correct (#4) | Correct (#3) |
| Preview only | 10 | 0 | No | Correct (#5) | Correct (#6) |
| Both | 0 | 0 | Yes | Correct (#8) | Correct (#7) |

The filter added evidence to 4 of four K requests. Eight decisions on
constructed histories are a check of this rule. They do not measure speed.
[All eight answers](evidence/policy.jsonl) · [Context and hashes](evidence/policy-contexts.json)

## Original project tests

We ran 32 turns per build using the projects' own tests, including complete
class names and parameters. For packaging, a Windows job failed and a Linux
job passed, then we reversed the platforms. The 806 cases shared 631 distinct
test names. The pass on the other platform cleared none of the five failures.
A 22-test subset on the original platform cleared two. The next handoff
needed exactly three entries. The full run cleared the rest.

The packaging result also shows why the choice of metric matters. Over
sessions 2–4 on this release, the filter took 17.2% less time and used
24.0% fewer total tokens, but used 17.0% more uncached input plus output.

MarkupSafe had no failure history. The prompts matched byte for byte.
Both arms still had to write an empty file at the handoff. The filter's
startup time counts, but any difference in model usage here cannot be
attributed to extra evidence. In the release run, K used more tokens on
3 of the eight pairs and fewer on 5. The widest gap was in rows
24 and 23 of the [release records](evidence/upstream.json).
Native tools used 53,053 tokens and the filter arm used 70,113.

The table keeps the projects separate. In each
pair of values, **native comes first, then the filter**. The additions column
counts K prompts that received evidence.

| Build | Project | Sessions | Correct A · K | Added | Seconds A · K | Total tokens A · K | Fresh + out A · K |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Release | packaging | All four | 8/8 · 8/8 | 6/8 | 222.38 · 198.68 | 341,298 · 291,281 | 51,619 · 58,642 |
| Release | packaging | First | 2/2 · 2/2 | 0/2 | 53.01 · 58.47 | 78,157 · 91,355 | 12,465 · 12,823 |
| Release | packaging | 2–4 | 6/6 · 6/6 | 6/6 | 169.37 · 140.20 | 263,141 · 199,926 | 39,154 · 45,819 |
| Release | MarkupSafe | All four | 8/8 · 8/8 | 0/8 | 241.28 · 236.54 | 431,729 · 449,332 | 67,554 · 73,585 |
| Release | MarkupSafe | First | 2/2 · 2/2 | 0/2 | 65.91 · 52.45 | 106,898 · 108,736 | 17,265 · 14,628 |
| Release | MarkupSafe | 2–4 | 6/6 · 6/6 | 0/6 | 175.37 · 184.09 | 324,831 · 340,596 | 50,289 · 58,957 |
| Fifth | packaging | All four | 8/8 · 8/8 | 6/8 | 268.46 · 207.79 | 356,059 · 269,067 | 67,884 · 55,031 |
| Fifth | packaging | First | 2/2 · 2/2 | 0/2 | 77.20 · 68.78 | 105,086 · 91,842 | 13,292 · 13,030 |
| Fifth | packaging | 2–4 | 6/6 · 6/6 | 6/6 | 191.26 · 139.01 | 250,973 · 177,225 | 54,592 · 42,001 |
| Fifth | MarkupSafe | All four | 8/8 · 8/8 | 0/8 | 296.05 · 282.74 | 430,417 · 407,877 | 70,370 · 68,557 |
| Fifth | MarkupSafe | First | 2/2 · 2/2 | 0/2 | 56.09 · 61.17 | 93,301 · 90,934 | 21,375 · 20,200 |
| Fifth | MarkupSafe | 2–4 | 6/6 · 6/6 | 0/6 | 239.96 · 221.56 | 337,116 · 316,943 | 48,995 · 48,357 |
| Fourth | packaging | All four | 8/8 · 8/8 | 6/8 | 219.63 · 162.62 | 370,849 · 263,864 | 52,870 · 48,844 |
| Fourth | packaging | First | 2/2 · 2/2 | 0/2 | 57.77 · 59.76 | 105,495 · 104,948 | 13,217 · 12,812 |
| Fourth | packaging | 2–4 | 6/6 · 6/6 | 6/6 | 161.86 · 102.86 | 265,354 · 158,916 | 39,653 · 36,032 |
| Fourth | MarkupSafe | All four | 8/8 · 8/8 | 0/8 | 210.95 · 223.10 | 413,424 · 414,871 | 57,551 · 61,447 |
| Fourth | MarkupSafe | First | 2/2 · 2/2 | 0/2 | 54.26 · 59.24 | 107,949 · 108,849 | 17,721 · 14,500 |
| Fourth | MarkupSafe | 2–4 | 6/6 · 6/6 | 0/6 | 156.69 · 163.86 | 305,475 · 306,022 | 39,830 · 46,947 |

All answers and handoff files on the release build matched the expected results.

The original outcome patterns were known during design. These sessions do
not enter the 18-pair comparison. See the [protocol and collection steps](project-tests.md),
[release records](evidence/upstream.json), [fifth build records](evidence/fifth-upstream.json),
[fourth build records](evidence/prior-upstream.json)
and [offline checker](upstream.py).
Run `python bench/upstream.py --exact-source` for the release comparison.

## What was measured

Each [104-turn order](design.py) has two blocks. In each block, three
release queues have four stages and three arms. Eight separate simple tasks
run once per arm for A and K. Block two reverses the order and uses
[alternate wording](alternate.json) for release requests. A separate Codex
conversation drafted those requests from the task contract without seeing
StillRed or the measurements. The filter code was frozen first. The second
block repeats data. The six comparisons reuse the same examples. Only
the initial measurement used a filter frozen before the alternate wording
was available.

We ran the locally installed Codex CLI 0.179.0 on Windows 11. The local model
list reported `gpt-6.3-astra` with medium effort as default. We left the
model and effort unset. A hosted alias is not an immutable model build.
Both sides used the same sandbox settings, a fresh ephemeral process, no
user configuration or external search, and the same native shell tools.
Each sequence kept its working directory. The agent received the CI
artifacts without the dependency's source tree or Git history. It could
inspect the files and keep helpers for later turns. The data contained
no agent instructions. The model service could reuse prompts. The machine
was not dedicated to timing, so treat wall time as noisy.

The scorer checks exact answers against pytest events and reads the actual
handoff file. The [judge](study.py) does not import StillRed. The public rows
include prompts by reference, command exit codes, answers, handoff lines,
per-turn usage, nanosecond timers and SHA-256 digests of the CLI streams.
Each context file stores appended bytes once
per distinct value, hashes of the measured source files and the assignment
digest. The verifier reconstructs the public queue, including the exact
task, input file digests and answer key for each turn, and checks its hash.
It checks model-input hashes and scores, then recomputes the ratios and
reports each threshold decision. The `rerun` field contains the lines of
`rerun.txt`. The nearby controls use `file_lines` for CSS and HTML.
For every returned file, [digest records](evidence/artifacts.json) preserve
the file hash before line normalization. The [byte check](artifacts.py) tests
the original line order with the permitted line endings.
Machine-specific logs stay private. Their hashes support comparison with the retained originals,
without independently authenticating the provider or dating the study plan.

## Inputs

All artifacts originate in actual pytest 9.1.1 runs. The scenarios and
questions were authored for the study. The projects are release queues with
report files. They are not upstream incidents, complete codebases or real user
traffic. Each queue contains five XML files over four runs.

| Queue | Public input and check | Library versions |
| --- | --- | --- |
| config | [toml-test v2.2.0](https://github.com/toml-lang/toml-test/tree/v2.2.0), TOML 1.1 syntax acceptance for all listed `.toml` cases | tomli 2.2.1 → 2.4.0 |
| markup | [CommonMark 0.31.2](https://spec.commonmark.org/0.31.2/), exact HTML output for the examples | markdown-it-py 3.0.0 → 4.0.0 |
| names | [Unicode IDNA 16.0 data](https://www.unicode.org/Public/idna/16.0.0/IdnaTestV2.txt), nontransitional ASCII results or expected rejection for one fixed shard | idna 3.10 → 3.19 |
| trial | CommonMark links, images, link references and autolinks, exact HTML comparison | Mistune 3.1.3 → 3.3.4 |

These are project-specific acceptance rules. HTML formatting alone can
produce differences and a failing contract does not imply a library defect.
The IDNA shard selects source line numbers divisible by 24. The three
primary queues use separate packages. The two Markdown queues share examples.

A full primary job runs with the old dependency. With the new dependency we
then run every second case, followed by a primary shard and a preview job,
then the full primary job. The [capture code](capture.py) fixes the selections
by ordinal. No failure is inserted or removed to obtain a desired decision.
Old and new versions and failure distributions were inspected during design.
Case IDs are corpus indices. Human-authored schedules, stable identities
and repeated prompts favor a history tool. All three partial runs require
a hold. Only the final TOML rerun permits promotion. Correctness also requires
the individual IDs and the handoff file. The timing study does not test
corrupted files, ambiguous retries or skipped tests. Those have separate
[parser](../tests/test_junit.py) and [integration tests](../integration/test_pytest.py).

A separate pytest hook records each case outcome. The capture step checks
the emitted XML against those events. All three arms see the same normalized XML
with hostnames, paths, times and trace text removed. The frozen case lists,
failures and source digests are in [data](data/). Reconstructing them does
not require running dependencies or retrieving user files. For example,
`python examples/green.py` reconstructs the first two TOML reports from
those observations. No model or dependency download is needed.

## Development, kept separate

| Scope | Arm | Correct | Seconds | Total tokens | Cached input | Fresh + out | Shell | Nonzero |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial, all | A · Codex | 4/4 | 117.87 | 170,012 | 144,388 | 25,624 | 9 | 0 |
| Initial, all | K · StillRed | 4/4 | 90.34 | 136,587 | 109,913 | 26,674 | 6 | 0 |
| Initial, 2–4 | A · Codex | 3/3 | 83.28 | 118,692 | 98,805 | 19,887 | 6 | 0 |
| Initial, 2–4 | K · StillRed | 3/3 | 58.46 | 82,785 | 63,085 | 19,700 | 3 | 0 |
| Probe, all | A · Codex | 3/4 | 102.87 | 169,936 | 145,247 | 24,689 | 9 | 0 |
| Probe, all | K · StillRed | 3/4 | 63.38 | 105,177 | 81,878 | 23,299 | 4 | 0 |
| Probe, 2–4 | A · Codex | 2/3 | 81.83 | 131,594 | 112,468 | 19,126 | 7 | 0 |
| Probe, 2–4 | K · StillRed | 2/3 | 41.84 | 66,532 | 48,931 | 17,601 | 2 | 0 |

A [blind wording probe](probe.json) exposed two missed history requests out
of three. We revised routing and compacted the evidence. We then ran the
probe as a separate development series. Its second request referred to
earlier failures. The frozen answer key also required two newly failing IDs.
Both answers omitted those two IDs, so both scores remain failures. The
confirmation instructions clarify which IDs belong in the pending set.
Changes in questions, evidence and run order prevent a causal comparison
between pilot versions.

[Initial logs](evidence/pilot.jsonl) · [Initial context](evidence/pilot-contexts.json) ·
[Probe logs](evidence/probe.jsonl) · [Probe context](evidence/probe-contexts.json)

## Reproduce

### Separate MCP smoke check

In an empty working folder we configured a single stdio server with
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
  "pyz_sha256": "ee8021c40ff11532f447a8717301bd2cfe174cf13b71bf7d7c55272cfae4a920",
  "stream_sha256": "61fa91ee3c604b5c413d747c7ec92dd757045d083201cba79c3b2c293e317898"
}
```

Three earlier builds also passed this configuration check. These runs are
separate from the timing study and do not establish a discovery rate.
To repeat this on your machine, follow the [MCP guide](../docs/agents.md)
and ask the same question.

### Offline, standard library only

```sh
python bench/design.py
python bench/verify.py --exact-source
python bench/upstream.py --exact-source
python -m unittest discover -s bench
```

These commands never call a model. The first development filter used a
different representation, so the verifier replays its recorded context.
For the probe, all six 104-turn schedules, five 32-turn control sets,
three 32-turn rollback checks and two eight-turn policy checks, it regenerates
each distinct transformation with the release code. Identical inputs can share
that offline calculation. The live sessions always ran separately. Every
row is still checked against its own digests and answer. The verifier lists
changes from each measured source snapshot. The `--exact-source` flag
in the current checkout checks the new [source hashes](evidence/measurements.json).
The original runtime differs. Each build must meet its own primary and
nearby release gates for the combined verifier to exit successfully.

For all three sets of 32 original project turns, the verifier checks the scores
and compares the input digests against the release observations. It pins the
[fourth](evidence/prior-upstream.json) and [fifth](evidence/fifth-upstream.json)
observations by full file hash.
To regenerate these XML inputs too, follow the [collection steps](project-tests.md).
Across all 1,008 assigned turns, 1,007 produced a CLI session. One earlier diagnostic attempt timed
out with no events. Its record contains an empty stream hash and
process metadata. Its elapsed time and failed assignment stay in the table.

### New live comparison on Windows

This is optional and consumes your own Codex quota. Use an isolated machine,
review the public prompts, check the installed CLI supports the [sandbox
settings](rerun.py), and choose a new, private output folder. The sandbox
applies to tools, while the Codex service receives the tasks and can receive
command output and local paths. Do not use private input or share the raw
logs. There is no model fallback, automatic purchase or external API client.

```powershell
python bench/rerun.py --codex (Get-Command codex.exe).Source --output .local/smoke --live one
```

For the complete order, use a different output folder and `--live all`. It
runs 104 fresh sessions and can take a while. Use `--live near` for the 32
extra controls with another empty destination. Use `--live lastfailed`
in a new directory for the separate 32-turn diagnostic. Use `--live policy`
to check the eight lane decisions. The compact replicator records
the new answers, usage and measured times in `results.jsonl` and stops on
a host failure. Incomplete turns retain a failed row and available raw
output. Missing usage stays null. The original Windows harness additionally held read handles,
bounded the child process tree with a job object, checked input hashes and
recorded service limits. Different environments and service conditions may
give different outcomes. No model call is part of CI.

### Recreate the upstream observations

Download the three public inputs from the URLs and filenames in
[capture.py](capture.py) into `.local/source`. The script enforces SHA-256
pins and does not download or execute code from those files. In a fresh
Python 3.14 environment use these explicit versions.

```sh
python -m pip install pytest==9.1.1
python -m pip install --target .local/old tomli==2.2.1 markdown-it-py==3.0.0 mdurl==0.1.2 idna==3.10 mistune==3.1.3
python -m pip install --target .local/new tomli==2.4.0 markdown-it-py==4.0.0 mdurl==0.1.2 idna==3.19 mistune==3.3.4
python bench/capture.py .local/source .local/old .local/new .local/capture trial config markup names
python bench/lastfailed.py .local/source .local/old .local/new .local/lastfailed
```

Compare each capture's `tests` and `failed` with [the published data](data/).
Raw XML digests will change with machine name and timestamps. Never commit raw
runner reports. No upstream test bodies or private process logs are distributed.
