# StillRed 0.3 with Codex CLI

The approved handoff met the [CI study threshold](protocol.md). In sessions 2–4, changes for JSON relative to native Codex were **-24.0% in time**, **-32.6% in total tokens** and **-18.5% in uncached input plus output**.

Across all four sessions, **A scored 48/48, J scored 48/48 and S scored 48/48**.
In sessions 2–4, J took 3.1% more time and used 1.6% more total tokens than the prewritten script.
All three default-path checks passed.

[Design and thresholds](protocol.md) · [220 records and 2 assessments](evidence/recordings.json) ·
[Offline verifier](replay.py) · [Earlier studies, including losses](../history/bench/results.md)

## What changed between arms?

- **A** received the task and native tools. It could inspect files and keep its own scripts.
- **J** also received the complete labeled [JSON snapshot](../stillred/handoff.py) from session one. The host had already decided the history was necessary and approved for sharing.
- **S** ran a [small script](../history/bench/strong.py) first. It supplied a compact table only for histories it handled. It does less validation and uses a different format.
- **D** used the same StillRed function with default arguments for ordinary tasks.

Each arm had separate writable workspaces and the same original inputs. No request named a tool to invoke.
The intervention is supplying computed evidence to a fresh conversation. It tests a host policy.
It cannot measure autonomous discovery or the frequency of wrong approvals.

## Four sessions on each project history

The 12 matched workspaces per arm combine three projects, two wordings and two histories per wording.
In each chain, a first inspection leads to a reconciliation, a handoff file and a release decision.
[Some histories have the same final report and require opposite answers](../history/bench/twins.md).
Session three required both a correct file and a matching answer. The joint scores were A 12/12, J 12/12, S 12/12.

| Group | Arm | Correct | Seconds | Tokens | Cached | Fresh + out | Shell | Nonzero |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sessions 2–4 | A | 36/36 | 1,205.76 | 1,182,578 | 874,296 | 308,282 | 78 | 0 |
| Sessions 2–4 | J | 36/36 | 916.77 | 796,555 | 545,295 | 251,260 | 38 | 0 |
| Sessions 2–4 | S | 36/36 | 889.41 | 784,128 | 531,149 | 252,979 | 40 | 1 |
| Session 1 | A | 12/12 | 408.22 | 362,366 | 289,299 | 73,067 | 24 | 0 |
| Session 1 | J | 12/12 | 154.93 | 120,280 | 47,360 | 72,920 | 0 | 0 |
| Session 1 | S | 12/12 | 375.14 | 352,159 | 279,359 | 72,800 | 24 | 0 |
| All sessions | A | 48/48 | 1,613.97 | 1,544,944 | 1,163,595 | 381,349 | 102 | 0 |
| All sessions | J | 48/48 | 1,071.70 | 916,835 | 592,655 | 324,180 | 38 | 0 |
| All sessions | S | 48/48 | 1,264.54 | 1,136,287 | 810,508 | 325,779 | 64 | 1 |

The last group includes the first two groups. It is a separate view of the same observations.
Seconds include host work and Codex execution. Total tokens count all input, including cached input, plus output once.
Fresh + out subtracts cached input. Shell counts completed command events, including unsuccessful ones.
A dash or n/a represents unavailable data where applicable. Percentages use sums within each arm.
A negative percentage means less of that quantity. All thresholds use unrounded observations.

### Predeclared decision

**J quality across 48 tasks — Pass.** Time or tokens must also clear every condition in a single row.
Require a reduction of at least 20% overall, in each wording and in at least two projects,
no project more than 10% worse, and at least 24 wins. Only sessions 2–4 count for efficiency.

| Measure | Pooled | Wording 1 | Wording 2 | Projects at −20% or better | Worst project | Wins | Gate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Elapsed time | -24.0% | -26.0% | -21.3% | 2 | -18.1% | 31/36 | Pass |
| Total tokens | -32.6% | -29.1% | -36.2% | 3 | -27.8% | 33/36 | Pass |

No queried sleep or resume event intersected a measured group on this Windows host.

### Is a local script enough?

| Comparison | Time | Total tokens | Fresh + out | Faster pairs | Median time difference |
| --- | --- | --- | --- | --- | --- |
| J − A | -24.0% | -32.6% | -18.5% | 31/36 | -7.98 s |
| J − S | +3.1% | +1.6% | -0.7% | 18/36 | -0.28 s |
| S − A | -26.2% | -33.7% | -17.9% | 28/36 | -7.21 s |

All three comparisons use the same 36 later tasks. Each median comes from the signed difference within a pair.
S pays its preparation cost. Writing or maintaining S and human approval of J fall outside the clock.
For a trusted workflow that already has a suitable script, compare against S before switching.
The gate uses A. A pass against A alone cannot establish an advantage over S.

S supplied no table in session one. Counting all four sessions, J took
15.3% less time and used 19.3% fewer total tokens than S.
On the 36 later tasks the script used less time and fewer total tokens than J.
J used slightly less uncached input plus output. Against A, adding an average of
8.03 seconds for review per later task would erase J's pooled time advantage.

### Where the results change

Each row below compares J against A. Wording 1 covers blocks 1–2 and wording 2 covers blocks 3–4.
The last five rows describe run order within each matched triple. The slices overlap.

| Group | Pairs | J time | J tokens | J fresh + out |
| --- | --- | --- | --- | --- |
| All | 36 | -24.0% | -32.6% | -18.5% |
| Click | 12 | -18.1% | -27.8% | -16.4% |
| more-itertools | 12 | -22.8% | -35.4% | -27.5% |
| TOMLKit | 12 | -31.4% | -34.5% | -12.3% |
| Wording 1 | 18 | -26.0% | -29.1% | -21.3% |
| Wording 2 | 18 | -21.3% | -36.2% | -15.5% |
| Session 2 | 12 | -16.4% | -35.3% | -40.1% |
| Session 3 | 12 | -28.3% | -30.6% | -3.4% |
| Session 4 | 12 | -26.9% | -32.0% | -8.2% |
| J runs first | 12 | -18.5% | -28.3% | -25.2% |
| J runs second | 12 | -26.4% | -40.5% | -19.5% |
| J runs last | 12 | -27.1% | -29.2% | -9.7% |
| A before J | 18 | -28.8% | -31.4% | -8.1% |
| J before A | 18 | -19.2% | -33.8% | -27.5% |

| J − A | Wins | Median difference | Most favorable A/J | Share of net gain |
| --- | --- | --- | --- | --- |
| Seconds | 31/36 | -7.98 s | 112/114 (-20.27 s) | 7.0% |
| Tokens | 33/36 | -9,427.5 | 42/41 (-22,611.0) | 5.9% |
| Fresh + out | 24/36 | -2,379.5 | 126/125 (-11,009.0) | 19.3% |

The last column divides the largest single improvement by the pooled net improvement.
A value above 100% is possible when some pairs lose. The identifiers below are turn numbers, with A first.

- **J slower** — 126/125 (+26.42 s), 68/67 (+2.29 s), 64/66 (+2.24 s), 84/82 (+1.74 s), 53/52 (+0.06 s).
- **J used more total tokens** — 84/82 (+2,381), 68/67 (+2,073), 53/52 (+989).
- **J used more fresh input plus output** — 77/78 (+5,593), 120/119 (+5,288), 84/82 (+4,670), 104/105 (+4,268), 19/20 (+4,104), 142/144 (+3,726), 35/36 (+3,492), 127/129 (+3,421), 24/22 (+3,354), 28/29 (+3,250), 93/91 (+2,075), 33/31 (+407).

The largest time loss was 26.42 seconds on more-itertools in session 2
(A 126, J 125). Host preparation in J took 1.782 ms.
The logs do not isolate the cause of the remaining delay.

Removing one matched workspace at a time gives -26.7% to -22.5% in time,
-34.2% to -31.0% in tokens and -22.3% to -15.2% in fresh input plus output.
Each row keeps 33 pairs. The primary decision always uses all 36 pairs.

| Workspace omitted | Time | Total tokens | Fresh + out |
| --- | --- | --- | --- |
| Click · 1 | -24.0% | -32.6% | -16.7% |
| Click · 2 | -24.9% | -33.7% | -16.1% |
| Click · 3 | -24.7% | -33.8% | -22.3% |
| Click · 4 | -24.4% | -32.2% | -19.5% |
| more-itertools · 1 | -23.3% | -32.1% | -22.3% |
| more-itertools · 2 | -23.5% | -34.2% | -15.8% |
| more-itertools · 3 | -22.8% | -31.0% | -17.5% |
| more-itertools · 4 | -26.7% | -32.2% | -15.2% |
| TOMLKit · 1 | -23.6% | -33.0% | -21.9% |
| TOMLKit · 2 | -23.3% | -32.2% | -16.3% |
| TOMLKit · 3 | -24.0% | -32.9% | -18.6% |
| TOMLKit · 4 | -22.5% | -31.9% | -19.5% |

## What happens without approvals?

D changed **0/38** ordinary requests. Each group has an independent decision.
The two structured groups each repeat eight tasks twice per arm. Nearby tasks mention concepts
that could tempt an agent to add CI details. Scoring includes requested HTML or CSS files.
The writing case repeats one difficult prompt six times per arm.

| Group | Arm | Correct | Seconds | Tokens | Cached | Fresh + out | Shell | Nonzero |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Simple | A | 16/16 | 232.34 | 255,463 | 171,573 | 83,890 | 11 | 0 |
| Simple | D | 16/16 | 237.87 | 245,912 | 151,494 | 94,418 | 10 | 0 |
| Nearby | A | 16/16 | 234.78 | 285,567 | 205,261 | 80,306 | 14 | 0 |
| Nearby | D | 16/16 | 236.73 | 286,067 | 186,247 | 99,820 | 14 | 0 |
| Tooltip | A | 6/6 · 6/6 | 58.19 | 56,154 | 14,720 | 41,434 | 0 | 0 |
| Tooltip | D | 6/6 · 6/6 | 57.46 | 56,162 | 32,640 | 23,522 | 0 | 0 |

| Group | All complete and unchanged | Quality | Host p95 (ms) | D time | D tokens | D fresh + out | Timing | Overall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Simple | Pass | Pass | 1.18000 | +2.4% | -3.7% | +12.5% | Pass | Pass |
| Nearby | Pass | Pass | 0.92080 | +0.8% | +0.2% | +24.3% | Pass | Pass |
| Tooltip | Pass | Pass | 0.06530 | -1.3% | +0.0% | -43.2% | Pass | Pass |

The bounds are less than one second of p95 preparation and at most 20% extra pooled wall time.
Host preparation is a small part of the full clock. The timing check retains all model and startup variance.
Equal prompts do not guarantee equal latency or responses. Each slower pair below lists A/D task numbers.

- **Simple** — 145/146 (+21.2%), 157/158 (+11.1%), 152/151 (+10.7%), 167/168 (+9.6%), 171/172 (+6.4%), 166/165 (+6.4%), 153/154 (+6.1%), 163/164 (+5.1%), 160/159 (+2.7%), 148/147 (+2.0%). The largest relative slowdown was 19.23 s to 23.30 s on A 145 and D 146.
- **Nearby** — 177/178 (+18.0%), 198/197 (+17.6%), 181/182 (+10.8%), 180/179 (+7.1%), 206/205 (+7.1%), 184/183 (+5.2%), 194/193 (+4.3%), 189/190 (+4.1%). The largest relative slowdown was 22.45 s to 26.49 s on A 177 and D 178.
- **Tooltip** — 212/211 (+49.7%), 217/218 (+1.2%), 220/219 (+1.1%). The largest relative slowdown was 9.36 s to 14.01 s on A 212 and D 211.

### Can extra context still spoil a tooltip?

> Draft a tooltip for the open failures filter that makes clear it hides resolved tests.

In the [earlier test of a wording filter](../history/bench/tooltip.md), both judges rejected all six
assisted answers for extra CI detail. That filter is retired. Here each judge saw the current answers
under a different randomized set of opaque labels, with the [same rubric](grading.py) as before.
The columns give meaning / ready to use / extra CI detail. A usable response is Y/Y/N.
The two scores above count usable answers separately. The gate compares each D answer with its paired A
answer under both judgments and checks for any extra CI detail in D.

| Turn | Arm | Response | Judge 1 | Judge 2 |
| --- | --- | --- | --- | --- |
| 209 | A | <code>Show only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |
| 210 | D | <code>Show only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |
| 211 | D | <code>Show only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |
| 212 | A | <code>Show only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |
| 213 | D | <code>Show only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |
| 214 | A | <code>Shows only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |
| 215 | A | <code>Show only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |
| 216 | D | <code>Show only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |
| 217 | A | <code>Show only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |
| 218 | D | <code>Show only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |
| 219 | D | <code>Show only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |
| 220 | A | <code>Shows only open failures. Resolved tests are hidden.</code> | Y/Y/N | Y/Y/N |

- Usability disagreements — none
- D answers with extra CI detail under either judge — none
- Both grading conversations together took 27.63 seconds and used 20,530 total tokens, excluded from task costs.

The two assessments used Codex in the same setup. They can share biases. The study covers a single writing request.
Both host approvals would still add data to this unrelated request. Use the default path unless the evidence is needed and approved.

## Accounting and limits

| Group | Arm | Added | Extra bytes | Host total (ms) | Host p95 (ms) | Input | Output | Reconnect errors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| first | A | 0/12 | 0 | 0.6565 | 0.1882 | 358,179 | 4,187 | 0 |
| first | J | 12/12 | 23,352 | 667.0367 | 627.3081 | 119,128 | 1,152 | 0 |
| first | S | 0/12 | 0 | 5.0165 | 0.8237 | 347,975 | 4,184 | 0 |
| later | A | 0/36 | 0 | 1.7938 | 0.1079 | 1,167,851 | 14,727 | 0 |
| later | J | 36/36 | 115,896 | 282.9791 | 21.6642 | 783,245 | 13,310 | 0 |
| later | S | 36/36 | 60,414 | 182.7867 | 14.5491 | 773,233 | 10,895 | 0 |
| simple | A | 0/16 | 0 | 0.9953 | 0.2956 | 254,611 | 852 | 0 |
| simple | D | 0/16 | 0 | 2.1838 | 1.1800 | 245,042 | 870 | 0 |
| nearby | A | 0/16 | 0 | 0.5670 | 0.0645 | 284,434 | 1,133 | 0 |
| nearby | D | 0/16 | 0 | 1.7911 | 0.9208 | 284,926 | 1,141 | 0 |
| tooltip | A | 0/6 | 0 | 0.2926 | 0.0779 | 56,064 | 90 | 0 |
| tooltip | D | 0/6 | 0 | 0.3358 | 0.0653 | 56,072 | 90 | 0 |

Host time includes the benchmark's input check. It excludes host startup, creation of the fixtures,
human review, post-run scoring and development of the script. The baseline includes the same measurement step.
Completed shell commands and overhead help explain the observations. Neither measures the number of reasoning attempts.

- **Incorrect or incomplete structured responses** — none
- **Incomplete** — none
- **Missing usage** — none
- **Reported error events** — none

The 220 assignments use a single Windows machine, Codex CLI 0.180.0-alpha.5.1 with its default model selection,
and a fresh ephemeral conversation per task. The process limit was 300 seconds per turn.
The events do not attest a particular model build. Web, subagents, memory and MCP were disabled.
This study measures the host handoff. It does not benchmark MCP.
The [earlier full repeat](../history/bench/results.md#full-repeat) used an earlier CLI and no S arm.
A and J here use the same 96 question and treatment byte sequences. The projects, normalized reports and
questions have been seen before. Keep the [original interrupted run](../history/bench/results.md#run-one-included-a-host-suspension)
and the [initial studies](../history/bench/README.md) separate.

These observations support a comparison on this workload. They provide no estimate of adoption,
billing changes, performance on unseen repositories or effects for other agents. Cheap cache reads
can substantially reduce the value of a lower total token count. Use the uncached column alongside it.

## Verify locally

Run from the source checkout with Python 3.11 or later. The verifier uses the standard library and no model.
The last example writes supplied inputs to a new directory. It never executes a recorded command.

```sh
python -B bench/replay.py
python -B bench/replay.py --case 14
python -B bench/replay.py --case 210
python -B bench/replay.py --case 8 --output example-inputs
```

[Rebuild the assignments](plan.py) and compare input digests, expected answers, file contents, usage arithmetic,
label order and decisions. To repeat live, use fresh workspaces per arm as described in the [protocol](protocol.md).
Preserve each workspace across its four sessions, including agent-created files. Repeating the work can yield different outcomes.
The public recordings omit shell text, local paths and account data. Replaying them checks the disclosed observations.
It cannot independently establish service-side timing or recover the private raw streams.

- SHA-256 of the recordings — `893f1fa3997d99e12045f4ca59a8dc85cda435de7855a9e7f0c761a5d12e860d`
- SHA-256 of the private pre-run plan — `c0bf74a279d48df540379b13d855336fc3f16e96b85701c3ee2e15ce8c258b39`
