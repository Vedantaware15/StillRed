# Contributing

A useful change makes it harder to clear the wrong failure or easier to
inspect a real rerun. Start with a minimal synthetic report. Give each test
an invented name. Include the filenames in run order, command, expected and
observed outcomes, exit code and reporter version. Do not attach a private
CI log, an agent transcript or a report from a customer.
For security concerns, see [how to report a problem](SECURITY.md#report-a-problem).

## Local checks

From a checkout on Python 3.11 or newer, run the standard-library checks.

```sh
python -m stillred demo
python examples/green.py
python -m unittest discover -s tests
python -m unittest discover -s bench
python bench/replay.py
```

For the actual pytest example and a round trip through the MCP SDK, use
an isolated Python environment.

```sh
python -m pip install ".[mcp]" "pytest==9.1.1"
python -c "from mcp import ClientSession, StdioServerParameters, stdio_client"
python -m unittest discover -s integration
python examples/checkout.py
```

With both dependencies, `python -m pytest` runs all three current suites.
Without the optional SDK the MCP integration test can be skipped. CI checks
that the SDK imports first. The recorder example uses modern pytest hooks.
It runs trusted project code and needs a hard-link capable filesystem.
A restricted local filesystem may skip the core hard-link fixture. The
GitHub workflow requires that fixture to run. Use a writable temporary
directory with hard links enabled for the full integration suite.

To build the portable file, run `python tools/zipapp_build.py` and then
`python -I stillred.pyz demo` from a checkout. Choose a fresh directory
if you already built the file. The builder refuses to overwrite it. The
optional MCP SDK stays external.

## Reproduce measurements

The [0.3 plan](bench/protocol.md) explains the trusted host decisions, the
native and script comparisons, and grading. [Replay the results](bench/results.md)
without credentials, model calls or downloads. Use separate processes in
[the history directory](history/README.md) for the older releases. Keep the
original input and source hashes even when a change improves the scores.
The retired filter is available only for offline study.

When reading the historical [snapshot diagnostic](history/bench/snapshot.py),
ignore its `passed` flag for the [interrupted comparison](history/bench/results.md#run-one-included-a-host-suspension).
It computes arithmetic thresholds even when a host suspension invalidates
the comparison and token usage is missing. The original files are preserved.
The current study excludes such a run from a timing win.

The verifier checks the published recording digest, including times and
token counts. It reconstructs the exact prompts even when runtime code
has changed. Routine branch and pull request checks allow runtime changes
with a warning. A successful replay on changed code describes the original
observations only. Before releasing the measured 0.3.0 snapshot, run
the first command below on the actual release checkout. It must pass
with the original runtime and all recorded inputs intact.

```sh
python bench/replay.py --exact-source
python bench/replay.py --manifests
```

The pre-run hashes cover 45 files, including the runtime, plan, protocol,
fixture builders and historical scoring rules. They do not cover the
current [blind grader](bench/grading.py) or [offline replay](bench/replay.py).
Check those against the reviewed release commit as well. For a new study,
freeze executable grading and decision code with the input builder and
keep post-run constants in a separate receipt.

The second command prints every recorded turn's workspace as two maps
of relative names to SHA-256 digests. It rebuilds them from the input
fixtures and recorded output hashes, then checks their combined digest
against the one computed from the original before and after inventories.
In this run the only additions were the 44 requested files. This checks
consistency with the disclosed evidence. Independent authentication of
the original machine or the model service is outside the replay.

### Sensitivity to review time and cache

The [later sessions](bench/results.md#where-the-results-change) include 18
matched triples in each wording group. For the second group, native Codex
took 526.5536537 seconds in total. With JSON it took 414.1587699 seconds.
The additional time per handoff that still permits a 20% reduction is
`(0.8 × 526.5536537 − 414.1587699) / 18`, about 0.394 seconds. Across both
groups, equality with native time occurs at `(1205.7567588 − 916.7686336) / 36`,
about 8.03 seconds. These calculations add time only to the JSON arm.
The measured token counts stay fixed.

For one illustrative cache scenario, add uncached input, 0.1 times cached
input and 4 times output. Use each output token once. With the same
36 later turns per arm the point totals are 439,892.6 for native,
345,719.5 for JSON and 338,778.9 for the script. Relative to native, JSON
uses 17.2% fewer points on Click, 28.2% fewer on more-itertools and 18.9%
fewer on TOMLKit. Only one project reaches 20%. The weighted scenario is
an illustration outside the declared gates. The weights are arbitrary
and do not represent a service price or an account limit.

## Invariants

- Only an unambiguous later pass in the same lane can verify a failure.
  Include cases with omissions, duplicate names, skips and missing lanes.
  Document any change to the [report format](docs/reports.md).
- Ordinary tasks keep their original bytes. No phrase can grant the host
  access to a history. Tests must cover both missing and incorrect flags.
- Keep the terminal, JSON and MCP interpretations consistent. When adding
  fields, cover the case where a lane disappears from a later run.
- Separate host behavior from model quality. Record adverse measurements,
  partial turns and every required output file. Keep local logs private.
