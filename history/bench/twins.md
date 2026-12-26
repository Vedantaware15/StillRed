# Same final reports, opposite release decisions

## Question and frozen plan

Can an optional local evidence table help a fresh Codex session reconcile
multiple jobs when the latest files alone cannot answer the question?
What remains of the advantage when a developer already has a script that
supplies the same table?

For each project, build a pair of histories with the **same tasks, same
filenames, same first, third and fourth jobs**. Change only `2-primary.xml`.
Require opposite final release decisions. Duplicate passes, skips, reopened
failures and new failures test specific edge cases. Use three settings.

- **A** gets the original task and the reports. Native tools are available.
- **K** gets the same task through `stillred brief`. Charge it for the filter
  even on a miss.
- **S** gets the task through a [matched Python script](strong.py) on every
  turn, including the first. It is already written. It assumes trusted, valid
  inputs and permission to share them. When both attach a table, compare
  the exact bytes after changing just the eight-character source label
  `CI check` to `StillRed`. Keep the actual labels during the live runs.
  A neutral source name can still change the model's behavior or cache use.
  Report all differences including asymmetric abstentions.

Do not ask a model to call tools. Give every setting its own persistent
workspace. Preserve any files the model creates across four separate
conversations. In particular, a good third-shift handoff may help any
setting decide the fourth. Only the sequence of reports is fixed by the
experiment. A different model-generated handoff can change later inputs.
A correct handoff, first-shift failure list and last reports suffice to solve
these particular final tasks without rereading all the XML.

Use two wording sets and both sides of each pair for every setting, giving
3 projects × 2 histories × 2 wordings × 4 shifts × 3 settings = 144 turns.
The primary comparison here covers **36 matched later turns** per setting.
A sequence always progresses from shift one through four in order. The
[plan](twins.py) rotates the three settings, reverses order in the second
block of each wording pair and alternates which history comes first.
The task never includes the variant or the expected decision.

Three early drafts from isolated Codex conversations informed development.
The first provides the first wording set. The other two were inspected during
development and remain available for inspection. Use the first valid new set generated after the filter freeze
for the remaining two blocks, with no optimization on those questions.
The writer receives the common introduction and output requirements,
without project code, captures or results. Keep [the exact text](wording.json).
These are constructed release tasks. The operator saw the tests and their
outcomes while designing the cases.

## Inputs

All cases come from unmodified upstream test files. Version substitution,
job selection and the quarantine policy are deliberate. These are local
compatibility runs, not claims about any upstream project's own CI.

| Test suite | Earlier library | Same-version library | What changes at run 2 |
| --- | --- | --- | --- |
| [Click](https://pypi.org/project/click/8.2.1/) | [8.1.8](https://pypi.org/project/click/8.1.8/) | 8.2.1 | All tests versus just the argument selection |
| [more-itertools](https://pypi.org/project/more-itertools/10.8.0/) | [10.5.0](https://pypi.org/project/more-itertools/10.5.0/) | 10.8.0 | The update versus a different subset on the old version |
| [TOMLKit](https://pypi.org/project/tomlkit/0.14.0/) | [0.13.0](https://pypi.org/project/tomlkit/0.13.0/) | 0.14.0 | Complementary selection versus a quarantine |

Click reopens cases on a rollback. The iterator job uses real pytest
`--keep-duplicates` to emit two passes for the same identity. Neither can
clear an open failure. They also cannot undo a previously recorded pass.
In the TOMLKit quarantine, a pytest hook deliberately marks cases outside
the encoder group as skipped. The third run reports only the canary lane.
Every pass and failure is an observed runner outcome.

A separate **eight-turn** A/K diagnostic uses
[humanize 4.15.0](https://pypi.org/project/humanize/4.15.0/) tests against
[4.12.0](https://pypi.org/project/humanize/4.12.0/) and 4.15.0. Some failing
case parameters contain spaces. The filter should abstain on the entire
history. Use the original [upstream requests](upstream.py), which use
the platform followed by a space and the full case ID. Keep the actual
file on shift three. Do not count these turns in the new comparison.

We screened unmodified upstream files before scheduling any model turns.
A Blinker run lacked an async plugin in both versions. TOMLKit first lacked
its example fixtures. We restored the upstream fixtures. The complete Click
trial exceeded the table budget. The complete iterator trial used grouped
subtests whose counts and identities cannot be reconciled here. The selected
modules and cases in [the producer](collect_twins.py) yield bounded jobs with
a single observable call or skip per testcase, including intentional duplicate
collection. This selection favors workflows compatible with this tool.

## Scoring and interpretation

Measure elapsed time including preprocessing, CLI tokens including cache,
uncached input plus output, commands and nonzero exits. Apply the
[original](protocol.md) JSON, file, time limit and failure rules. Score
answers independently of whether the agent used a tool. The judge reads
pytest event labels and looks backwards for each identity's last failure.
The release policy itself is applied by the agent. The filter and S both
precompute the per-test evidence.

Show every incorrect answer. A quality pass requires all K answers and
files correct. For either time or total tokens separately, ask whether the
reduction against A reaches 20% overall and in each wording set, with
at least 20% in two projects, no project more than 10% worse and at least
24 wins in 36 pairs. Also show both history variants, each stage and all
four blocks. A miss stays a miss. This is a separate generalization check,
never a replacement for the [replication gate](replication.md). Show S even
if it wins. Do not make a superiority claim over a matched script on the
basis of timing variation. No setup or authoring cost is measured.

## Rebuild the data without using a model

[The job bank](evidence/twin-jobs.json) contains the sanitized hook
observations and digests of the original private captures. Report times,
hostnames, logs, assertion text and source paths are removed from every
agent workspace. Read the normalized XML builder and schedule in
[twins.py](twins.py). All three settings receive the same normalized files.

To run the optional upstream suites yourself, use an isolated, disposable
Python environment without personal files or credentials. This executes
third-party code. Put the eight source distributions from the linked
versions in `archives/`, using the original filenames. The script verifies
their SHA-256 digests. The measured setup uses Python 3.14.3 and pytest 9.1.1
on Windows. Use a new destination.

```sh
python bench/collect_twins.py archives .private/collected
```

Compare `cases` and `exit` in the resulting `bank.json`. Raw XML digests
will vary with host names and times. The public results describe a single
machine and model, with repeated cases, shared caches and a finite task bank.
