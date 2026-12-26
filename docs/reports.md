# What counts as verification?

Use a fresh, flat directory for **one change and test scope**. Start a new
directory for unrelated work even when you reuse a branch.
Preserve reports from the first investigation until the handoff is complete.
Deleting an old report deletes evidence. StillRed has no second store.

```text
reports/
  1-linux.xml       # test_coupon failed
  1-windows.xml     # same test passed in a different environment
  2-linux.xml       # a rerun selected other tests
  3-linux.xml       # test_coupon skipped
  4-linux.xml       # test_coupon passed
```

The Linux failure remains open through run 3. The proof is `4-linux.xml`.
Later omissions cannot erase that observation. A later failure starts a new episode.

## When pytest already knows what failed

Use [pytest `--lf`](https://docs.pytest.org/en/stable/how-to/cache.html) when
you just need to run the failures again and still have the right cache.
To share evidence across machines or shifts, save both completed reports.
In a trusted pytest project, set `STILLRED_SOURCE` to the absolute path of
your reviewed StillRed 0.3.0 checkout. For this example, use pytest 9.1+
in the project's Python environment. We tested 9.1.0 and 9.1.1.
Use a fresh report folder. Run the first command before the fix, expect
a test failure, then run the second after the fix.
These examples use a Bash shell and the installed `stillred` command.

```sh
python "${STILLRED_SOURCE:?}/examples/record.py" reports/1.xml
python "${STILLRED_SOURCE:?}/examples/record.py" reports/2.xml -- --lf
stillred check reports/ --all
```

Pytest uses its cache to select tests. StillRed reads only the XML to
show which earlier failures actually passed. If a test is missing, inspect
the selection or a possible rename. For another attempt use `3.xml`.
If the cache and your CI view already answer the question, keep using them.

**Why pytest 9.1+?** When a test passed and its teardown failed, pytest
8.2.0 and 9.0.3 wrote one test case but counted two in the suite.
StillRed rejects that mismatch with exit 2. Both 9.1.0 and 9.1.1 counted
one and StillRed reported the unverified failure. See the
[pytest 9.1.0 fix](https://docs.pytest.org/en/stable/changelog.html#pytest-9-1-0-2026-06-13)
for [issue #3850](https://github.com/pytest-dev/pytest/issues/3850).
Existing XML from older versions works if it meets the
[input contract](#junit-input-contract).

### Only admit completed jobs

**An interrupted job can leave plausible XML.** We reproduced this with
pytest 9.1.1. A test body passed, cleanup was interrupted and the report
contained an ordinary passing testcase. The runner exited with 2. Nothing
in that XML distinguished the interrupted case from a complete pass.

The optional [recording example](../examples/record.py) invokes
[pytest](https://docs.pytest.org/en/stable/how-to/usage.html#calling-pytest-from-python-code)
once in the current project. It stages the XML, validates the history,
checks [the exit code](https://docs.pytest.org/en/stable/reference/exit-codes.html)
against failure evidence and rejects reported interruptions, even when
a test calls `pytest.exit(..., returncode=0)` during cleanup. It preserves
exit 0 for a passing job and exit 1 for a recorded failure. It returns 2
if it rejects the job or the input. Keep test failures visible in CI.

Run both attempts from the same project root with the same
[pytest configuration](https://docs.pytest.org/en/stable/reference/customize.html).
For a nested project, check the `rootdir` and `configfile` in pytest's
startup banner. A parent configuration can change case names and where
pytest keeps its cache. Use a project-specific `pytest.ini` or pass
`-- -c path/to/pytest.ini` to the example when appropriate.

Keep pytest's debug files and logs outside the report directory. Choose
cache and base temporary directories that neither contain the history nor
sit inside it. The recorder checks these built-in output paths after pytest
combines project settings, `PYTEST_ADDOPTS` and command-line options. It
also checks that the JUnit writer still targets its private staging file.
For example, with `reports/1.xml` already saved, adding
`--debug=reports/1.xml` or `--log-file=reports/1.xml` to the next attempt
returns 2 before pytest opens those files. Write logs to a sibling directory
instead. Pass selectors such as `-k` and `--lf` after the separator `--`
on the recorder command line. Leave a standalone `--` out of `PYTEST_ADDOPTS`
and project `addopts`. It can hide the staging path, so the recorder
rejects it before running tests.

Use one writer on a trusted local filesystem with hard-link support.
Do not read during collection. Choose a new number for every attempt.
The helper rejects a number below the latest run and any existing slot,
including aliases such as `01-default.xml` for `1.xml`. Another lane of
the latest run may use that same number. **The recorder runs trusted code.**
Project startup hooks, tests, plugins and other processes can modify files,
results and exit codes. Shell redirection can also truncate a previous
report before the recorder starts. Verify job completion separately when
the runner or CI system supplies that signal.
An interrupted process can leave a hidden `.part` file. Treat it and the
recorded XML as private, including logs and stack traces.

If your provider already emits JUnit, skip the example. Stage XML outside
the history. Check the original runner status and artifact completeness
before accepting each finished file. Keep cancelled or incomplete jobs
out of the history and handle them separately in CI.

## Names and scope

- Use `NUMBER.xml` for a single lane or `NUMBER-lane.xml` for a matrix.
  The default lane is `default`. A lane is a stable comparison group, such as
  `linux-py313`. Include the shard if two shards can contain the same identity.
- The number has 1–15 digits. Numbers are compared as integers. Gaps are
  fine. Timestamps and directory order are ignored. `1.xml` and `01-default.xml`
  name the same slot and cannot coexist.
- Lanes start with a lowercase ASCII letter or digit. Subsequent characters
  may also be dots, underscores or hyphens. The maximum is 48 characters.
- One complete XML file per run and lane. Do not scan while reports are being
  written. Use a local directory you control. Move finished files into place
  and avoid symlinks, hard links, junctions or nested directories.
- Every XML filename is checked. Keep unrelated material elsewhere.
  Non-XML regular files are ignored.
- Empty directory arguments are rejected. Pass `.` explicitly if the current
  folder is the report directory. Check variables before constructing a path.

**For shell scripts**, choose the directory in trusted configuration.
Quote it and put `--` before it, for example
`stillred check --json -- "${REPORT_DIR:?}"` in Bash. Keep options before
the separator. Without it, a directory named `--help` requests help
and returns 0 without checking any reports. Reject empty values and
keep untrusted input out of command arguments and CI diagnostics.

The identity is the exact triple `(lane, classname, name)`, case sensitive.
Comparison uses the values after [XML attribute normalization](https://www.w3.org/TR/xml/#AVNormalize).
Literal tabs and line breaks in attributes become spaces. Producers must
assign distinct, printable labels to distinct tests.
Parameters in names are significant. The same identity must always mean the same
test. File paths, suite names, times, commits and runner configuration do not
establish identity. Separate unrelated projects, branches or reused names.
A renamed test leaves the old identity open. Investigate it manually.
If pytest labels two different inputs `case0` in successive selections, the
XML cannot tell them apart. Give dynamic parameters stable, descriptive
[test IDs](https://docs.pytest.org/en/stable/example/parametrize.html#different-options-for-test-ids).

## Read the result

```sh
stillred status reports/
stillred status reports/ --all
stillred status reports/ --json
stillred check reports/ --json
stillred status reports/ --markdown
```

`status` returns 0 for a readable history and shows up to 20 unresolved tests.
`--markdown` produces a checklist of up to 20 unresolved cases. It reports
the total and flags any omitted cases. Test names appear as quoted JSON
strings, with backticks escaped to preserve Markdown code spans. Check names
for sensitive values before sharing. A Markdown viewer may collapse spaces
and make distinct test parameters look identical. Use `--json` to compare
the exact names or to hand off all failure findings, verification evidence
and source filenames. Tests that never failed contribute to per-file
counts but do not get individual rows.

`--all` includes every unresolved test and the most recent episode of each
verified test. `--json` returns the full document. `check` uses the same output
and returns 1 when any failure is unresolved. Both return 2 for invalid input,
write diagnostics to stderr and withhold partial results. If saving a
checklist, write to a new file and check the exit code before replacing
the previous handoff. Shell redirection can truncate the old file even
when validation fails.

| State | Evidence for the last failure episode |
| --- | --- |
| `failed` | The latest run still shows a failure or error. |
| `skipped` | The latest report contains a skip for that identity. |
| `absent` | The lane reported but the identity was absent. |
| `lane_missing` | The latest run did not include that lane. |
| `ambiguous` | The report has duplicates, retries or multiple result markers. |
| `verified` | A later report contains a single matching pass after the last failure. |

The text and Markdown label “ambiguous result” covers every
`ambiguous` case, including a single testcase with more than one outcome
marker. For example, a test and its cleanup could both fail. Inspect the
original report before inferring that a retry actually occurred.

JSON schema 1 has `runs`, `reports`, `latest`, `head` (latest run files by lane),
`sources`, `unresolved` and `verified`, plus both finding counts. Each source
counts distinct identities. `with_failure` includes ambiguous identities with
failure evidence. Each finding gives `lane`, `classname`, `name`,
`first_failure` and `last_failure` in the current episode, `last_seen`,
`observation`, `state` and `verified_by`. The latter points to the first
qualifying pass or is null. The latest observation may be a skip after an
earlier proof. Verified means the proof exists.

## JUnit input contract

StillRed targets pytest-style JUnit in UTF-8, XML 1.0. A US-ASCII declaration
requires ASCII bytes throughout the file. It accepts `testsuite` or
`testsuites` roots and nested suites. Each file needs at least one `testcase`
inside a `testsuite` with printable, nonblank `classname` and `name` attributes
of at most 512 characters each. A single case with no outcome marker is a pass.
`failure` and `error` open a failure. `skipped` cannot clear it.

Duplicate identities in one file, multiple markers or Surefire-style
`flakyFailure`, `flakyError`, `rerunFailure` and `rerunError` markers are ambiguous.
A mixed result containing failure evidence opens or retains a failure. Duplicate
passes alone cannot verify an earlier failure. Properties and output do not
supply evidence. Suite totals, when present, must match the records. Two
identical markers on one case count once and the case stays ambiguous.
If one case mixes distinct standard outcomes (failure, error or skip),
an enclosing suite with outcome totals is rejected.

**Unexpected suite count?** Check that every reported test has a `testcase`.
For example, with pytest 9.1.1 we observed `unittest.subTest` assertions
included in the total but grouped under one parent in the XML. StillRed
rejects a mismatched total because the file cannot establish which cases
ran. Use [separate test parameters](https://docs.pytest.org/en/stable/how-to/parametrize.html)
when each example needs its own identity. For several checks of one behavior,
ordinary assertions in the same test keep a single identity. Regenerate the
report instead of changing its counts.

Only suite and testcase attributes have allowlists. Attributes on outcome
markers, properties and output do not determine test results. An explicit
`passed` or `success` combined with a standard `failure`, `error` or `skipped`
element is invalid. Retry markers have a different meaning. The following
case declares a final pass but also records a failed attempt.

```xml
<testsuite>
  <testcase classname="shop" name="coupon" status="passed">
    <flakyFailure/>
  </testcase>
</testsuite>
```

StillRed records this as `ambiguous` with failure evidence. The test stays
open until a later report shows one unambiguous pass in the same lane.

Unsupported suite or case attributes, unknown status encodings, namespaces, empty reports,
inconsistent counts, DTDs and malformed XML fail closed. The [parser](../stillred/junit.py)
lists the accepted metadata. Bounds are 512 files, 16 MiB per file,
96 MiB total, 250,000 testcase elements, 24 levels, 64 attributes per element
and 128 outcomes per case. Keep each change's reports together within these limits.

### Can I use another runner?

Check the exact reporter first. Put a known failure in `1.xml`. Rerun
only an unrelated test in `2.xml`, then rerun and pass the failed test
in `3.xml`. After each completed job, run `stillred check reports/ --json`.
Expect `failed`, `absent` and `verified` in that order, with exits 1, 1
and 0. If the reporter emits a skip instead of omitting a test, expect
`skipped` in the middle. Inspect the class and name for collisions.

On Windows we tried two tests in a small checkout example. Both pytest
9.1.1 (`xunit1` and `xunit2`) and `unittest-xml-reporting` 3.2.0
(`--output-file`) produced the expected sequence. The built-in JUnit
reporter for `node --test` 22.20.0 with
top-level tests put `testcase` directly inside `testsuites`. StillRed
rejected each such file with exit 2. Use the runner’s own report if it
does not meet the input contract. Do not strip unfamiliar metadata or
insert a synthetic suite to force a pass.

## In CI

Run the check after collecting the relevant jobs, including failed ones. Keep
the runner's exit code and artifact-upload errors as separate checks. If you
use a different output name, copy the original XML into the chosen directory
with a new run number. Never overwrite a previous report.

A zero exit means the supplied history has no outstanding observed failures.
A crash, a skipped job that produced no file or a test that never appeared
can remain invisible. StillRed does not infer full coverage, validate the
runner, verify code changes or determine flakiness.

### GitHub Actions reruns

For [reruns of the same workflow run](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs),
`GITHUB_RUN_ID` stays constant and `GITHUB_RUN_ATTEMPT` increases.
Use the first to scope the directory and the second to order reports.
See the [variables reference](https://docs.github.com/en/actions/reference/workflows-and-actions/variables).

For example, in a Bash step on a Linux job running Python 3.14, write one file
per attempt. Give each other matrix job a distinct, stable lane name.
Set `STILLRED_SOURCE` to the reviewed checkout with the recording example.

```sh
folder="reports/${GITHUB_RUN_ID:?}"
python "${STILLRED_SOURCE:?}/examples/record.py" "$folder/${GITHUB_RUN_ATTEMPT:?}-linux-py314.xml"
```

**Check who can download the XML before uploading anything.** Reports can
contain test parameters, logs, paths and stack traces. Signed-in readers
of the repository can [download workflow artifacts](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts).
If any reader should not see the data, use a private store with appropriate
access controls or keep the files local.

If [workflow artifacts](https://docs.github.com/en/actions/tutorials/store-and-share-data)
are appropriate, upload **only the completed file** for this attempt.
Use a unique artifact name per lane and attempt. Never upload `.part` files.
The recorder returns 1 for an ordinary test failure. On both the upload
step and the aggregation job that [needs the test job](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idneeds),
use an [explicit condition](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions#status-check-functions)
such as `if: ${{ !cancelled() }}` so a failure does not skip collection.
Keep the failing test status. Treat a missing expected file as incomplete
evidence and fail the collection check.

A fresh runner needs the files from earlier attempts too. Collect them
side by side in that run's folder, without overwriting any. Check the
inventory against the jobs and attempts you expected. Then run
`stillred check "reports/${GITHUB_RUN_ID:?}"`. This step needs no shell
variables from the step that ran pytest.

For a [GitHub job summary](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#adding-a-job-summary),
use this instead of the plain check in the aggregation step if the test
names are safe for everyone who can see the run. The exit codes are identical.

```sh
stillred check "reports/${GITHUB_RUN_ID:?}" --markdown >> "${GITHUB_STEP_SUMMARY:?}"
```

A new workflow run has a different ID and starts its own numbering. To track
a change across pushes, assign increasing numbers yourself across the series
and review whether the tests still mean the same thing. Never merge unrelated
runs just because the branch name matches.

### Check for missing attempts before reading XML

Suppose the first attempt failed and its artifact expired. Checking only
the green second report would hide the gap. The optional
[collector](../examples/collect.py) checks the file inventory first.
It expects exactly **one completed job in every attempt** of the same
GitHub Actions run, always in the `linux-py314` lane. If you selectively
rerun a different job, use an explicit inventory from your CI system
instead. Do not fill gaps with invented XML.

For a trusted workflow on GitHub.com, use the following steps after a
checkout and Python setup. The test job should run the recording command
above. Only use this example when the repository readers may see every
report. Keep the original test job and artifact failures visible.

**In the test job**, store only the completed report in its own
[artifact](https://github.com/actions/upload-artifact). Use a fresh
runner and a stable source checkout. The path below assumes the job
runs from the workspace root.

```yaml
- name: Save one finished report
  if: ${{ !cancelled() }}
  uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2
  with:
    name: junit-${{ github.run_id }}-${{ github.run_attempt }}-linux-py314
    path: reports/${{ github.run_id }}/${{ github.run_attempt }}-linux-py314.xml
    if-no-files-found: error
```

**In a separate job**, set `needs` to the test job and set
`if: ${{ !cancelled() }}` on the job. Use a fresh Linux runner, Python 3.11+
and a trusted copy of this release at `STILLRED_SOURCE`, outside the
download directory. Start with an unused destination under `runner.temp`.
Keep [downloaded artifacts](https://github.com/actions/download-artifact)
in separate folders so attempts cannot overwrite one another.

```yaml
- name: Download this run's Linux reports
  uses: actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2
  with:
    pattern: junit-${{ github.run_id }}-*-linux-py314
    path: ${{ runner.temp }}/incoming
    merge-multiple: false
    digest-mismatch: error
- name: Require every attempt and check for outstanding failures
  shell: bash
  run: |
    python -I "${STILLRED_SOURCE:?}/examples/collect.py" "${RUNNER_TEMP:?}/incoming" >> "${GITHUB_STEP_SUMMARY:?}"
```

The script reads `GITHUB_RUN_ID` and `GITHUB_RUN_ATTEMPT`. For run 9601 on
attempt 3 it expects exactly the following tree.

```text
incoming/
  junit-9601-1-linux-py314/1-linux-py314.xml
  junit-9601-2-linux-py314/2-linux-py314.xml
  junit-9601-3-linux-py314/3-linux-py314.xml
```

It copies the completed files to a private temporary directory, runs
`check --markdown` and leaves the downloads unchanged. Missing or extra
artifacts, a wrong filename or invalid XML give exit 2. With a complete
set, an unverified failure gives exit 1 and a later pass can clear it.
The [integration test](../integration/test_collect.py) exercises that
layout locally. It cannot confirm that a hosted workflow saved honest,
complete results. Verify job status, artifact provenance and access
separately. Use a trusted location for temporary files.
