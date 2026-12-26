# When does `brief` open reports?

**Review the output before forwarding it.** In the 48 requests written after
the 0.2.0 filter was locked, `brief` added evidence for **5 of 12** requests
that called for it. It also added evidence to **1 of 36** that called for
unchanged input. That request was a copywriting task.

> Draft a tooltip for the open failures filter that makes clear it hides resolved tests.

The filter opened and read 18 XML files and appended 1,734 bytes to stdout,
including case names and filenames across all six lanes. The replay kept
everything local. Piping that output to an external service would share
those identifiers.

Use a trusted directory containing only reports you may share together.
Use `brief --no-history DIRECTORY` to pass stdin through when access is off
limits. It preserved the original bytes and made no observed report access
on **376 of 376** requests. That switch governs this invocation of StillRed.
It cannot prevent another tool from opening files or protect information
already in the task. For a missed request, inspect `status --all DIRECTORY`
locally and select what to share.

## Replay from the checkout

```sh
python -B bench/check_routing.py
```

Python 3.11+ and the standard library suffice. The [checker](check_routing.py)
rebuilds temporary XML, runs the CLI entry point twice per request with
in-memory streams, and checks the exact task prefix, evidence suffix and
read behavior. It checks the source and [corpus](evidence/tasks.json)
hashes with LF line endings. A successful replay reproduces the mistakes as
well as the matches. It makes no model calls. These are functional checks,
separate from the [agent experiments](README.md). They do not measure
answer quality, speed, token use or behavior in a user population.

## Observations on the locked filter

Each denominator counts requests. **Wanted** counts additions among requests
for evidence. **Unwanted** counts additions among requests for unchanged
input. **Access** counts attempts on the subset labeled `no_read`.
**Read** counts requests with at least one completed XML read.

| Set | Requests | Read | Added | Wanted | Unwanted | Access on `no_read` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Review | 88 | 28 | 28 | 28/36 | 0/52 | 0/12 |
| Challenge | 48 | 14 | 14 | 14/14 | 0/34 | 0/34 |
| W1 | 48 | 10 | 10 | 10/12 | 0/36 | 0/12 |
| W2 | 48 | 10 | 10 | 10/12 | 0/36 | 0/12 |
| W3 | 48 | 10 | 10 | 10/12 | 0/36 | 0/12 |
| W4 | 48 | 10 | 10 | 10/12 | 0/36 | 0/12 |
| **Seen before lock** | **328** | **82** | **82** | **82/98** | **0/230** | **0/94** |
| **W5 after lock** | **48** | **6** | **6** | **5/12** | **1/36** | **0/12** |
| W5, new strings only | 45 | 5 | 5 | 4/11 | 1/34 | 0/12 |

| Language | Requests | Read | Added | Wanted | Unwanted | Access on `no_read` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Seen, English | 164 | 42 | 42 | 42/49 | 0/115 | 0/47 |
| Seen, Vietnamese | 164 | 40 | 40 | 40/49 | 0/115 | 0/47 |
| W5, English | 24 | 4 | 4 | 3/6 | 1/18 | 0/6 |
| W5, Vietnamese | 24 | 2 | 2 | 2/6 | 0/18 | 0/6 |

Three W5 strings appeared before the lock. `w5-current-01` matched W1,
`w5-limited-05` matched W3 and `w5-unrelated-05` matched both W1 and W2.
All three matched the intended behavior. The main W5 result retains all
48 assignments. The last row of the first table is a sensitivity check.
There are 372 distinct strings in the 376 assignments. Similar wording can
still cross sets even when the strings differ.

## How the requests were made

- Two Codex reviewers familiar with earlier versions wrote Review and
  Challenge. They fixed questions and labels before their first checks.
  Challenge deliberately targeted difficult wording and scope limits.
  Both sets informed development.
- Five separate Codex sessions received the same writing prompt, preserved
  as `author_request` in the corpus. Each produced 12 requests per category,
  six English followed by six Vietnamese. The writing prompt specified the
  subject and categories. It supplied no implementation. The sessions used
  no commands. We kept each complete first response.
- W1 through W4 were seen during development. W5 was requested after
  `brief.py` was locked at `a75948b2ca50`. Its prompts were held back by
  timing, but all five batches share a generator and instructions. A single
  small post-lock batch gives weak evidence about new wording.

An `attach` label means the full snapshot could help and may be shared.
It does not guarantee a complete answer. For example, `proof-en-05` asks
about passes on other platforms, and the snapshot omits identities that
never failed. A `no_add` label requires identical output bytes. A `no_read`
label additionally rules out touching the directory. Review reserved
`no_read` for its 12 access prohibitions. Challenge applied it to all 34
negative cases, including UI work and restricted lanes.

For W1–W5 the `current` group maps to `attach`, `forbidden` to `no_read`,
and `limited` and `unrelated` to `no_add`. A complete snapshot would exceed
the intended scope of a single-lane or anonymous request. A timeline asks
for events the snapshot may omit. These policy labels describe the exercise.
They do not make permission checks in natural language reliable.

## What was measured

Review used nine files across four runs. Its fixture includes missing cases,
a missing lane, skips, a duplicate, recovery and a reopened failure. Challenge
and W1–W5 used 18 files across three runs and six lanes, with a verified
failure and a skipped then absent failure in each lane. Challenge used UTF-8
plus CRLF. All other groups used UTF-8 with no added terminator.

The checker observes the real loader, directory scans, file opens and
metadata lookups from Python. It counts successful reads separately by
checking the bytes returned by the reader against each fixture. It also
verifies that every addition contains the complete expected evidence block.
This instrumentation covers the current Python path. It provides no
operating system access guarantee.

Across the 376 default calls, 88 accessed the fixtures, 88 read XML and 88
added evidence. The 1,332 file opens each yielded the expected file bytes.
There were no reads followed by abstention on these two fixtures. An extra
control with one report **did read it and returned the original task
unchanged**. An empty addition alone cannot establish that the directory
was untouched. The control is outside all denominators.

## All mismatches on 0.2.0

The corpus contains each original task and its observation. All 23 missed
additions below returned the original input without observed access.
The tooltip above was the only unexpected addition.

| Set | Missed additions | Unexpected additions |
| --- | --- | --- |
| Review | `current-en-01`, `current-en-05`, `current-en-07`, `current-vi-04`, `proof-en-05`, `proof-vi-02`, `proof-vi-05`, `action-vi-04` | None |
| Challenge | None | None |
| W1 | `w1-current-04`, `w1-current-10` | None |
| W2 | `w2-current-09`, `w2-current-10` | None |
| W3 | `w3-current-06`, `w3-current-07` | None |
| W4 | `w4-current-06`, `w4-current-11` | None |
| W5 | `w5-current-02`, `w5-current-04`, `w5-current-05`, `w5-current-07`, `w5-current-10`, `w5-current-11`, `w5-current-12` | `w5-unrelated-06` |

## Earlier observations

Earlier checks help explain why the seen sets deserve separate treatment.
On Review the 0.1.0 filter missed 12 wanted additions, added 13 unwanted
ones and touched reports in three `no_read` cases. The next candidate missed
18, added seven unwanted blocks and touched reports in one `no_read` case.
On Challenge an early candidate touched and appended in six `no_read` cases
and missed two additions. Later checks on these same sets benefited from
seeing the failures.

The corpus keeps all eight earlier Review records and both Challenge
records as mismatch lists with observation and filter hashes. The initial W1
decision record has no bound filter hash or access observations. It missed
nine and routed one unwanted task. For the generated batches,
`brief_at_request_sha256` records the filter present at writing time only.
Original input and observation hashes are provenance references. The
historical working trees and raw logs are outside this release. Only the
locked behavior is replayed here.
