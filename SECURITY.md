# Security and privacy

StillRed reads local XML. The CLI and Python preview do not execute
report content, collect telemetry, contact a model or write to the
report folder. A shell, package installer, CI host or coding agent has
its own permissions. The optional MCP server shares a snapshot with
the client that starts it.

## Use it safely

- Install from a reviewed checkout or release artifact. Launch the
  installed command from a trusted location to avoid local Python import
  shadowing. Use current, patched Python and Expat builds.
- Keep a [stable, local directory](docs/reports.md#names-and-scope) per
  change and test scope. Use distinct, stable test identities. The reader
  checks bounds, file types, metadata and the listing. These checks cannot
  guarantee an atomic snapshot if someone else controls the filesystem.
- Preserve the test runner's exit status and check for missing jobs.
  Forged, overwritten, incomplete or misidentified reports can give
  misleading results. An observed pass alone cannot establish build health.
- Keep reports out of public artifacts and version control. The reader
  discards captured output, error bodies and stack traces. Results can still
  contain filenames, lanes, class names, test names, parameters and counts.
  Only post Markdown summaries if every reader may see those details.

## Before sharing with an agent

Treat test names and all other report data as untrusted. A parameter can
contain a secret, a customer ID or an instruction. StillRed does not redact
these values. A warning label cannot neutralize malicious text. Never
automate a privileged action solely from a model's interpretation.

The [Python helper](docs/agents.md#keep-ordinary-tasks-unchanged) returns the
original task without reading reports unless trusted host code sets both
`needs_history=True` and `may_share=True`. Determine need and permission
for each job independently of its text. Both flags enable the full snapshot,
even if the prompt itself says to withhold names. Review the exact bytes
before forwarding them. Do not log the task or preview to shared streams.

The [MCP server](docs/agents.md#read-only-mcp-over-stdio) reads all reports
at startup. A client can page through every finding. Enable it only for
a project session authorized to see the full snapshot. Disconnect it
afterward. Restrict downstream file and tool access separately.

StillRed 0.3 removed the `brief` command after the
[earlier wording filter](history/bench/routing-results.md) attached names to
an unrelated task. Remove old pipes before upgrading. The historical code
is for benchmark replay only.

## CI logs and examples

CI systems can interpret [service messages](https://www.jetbrains.com/help/teamcity/service-messages.html)
and [logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands)
in build output. `status` and `check` escape `##` and `::` pairs inside
identifiers. JSON decoding recovers the originals. Keep decoded values,
MCP messages and task text out of privileged log streams.

Keep command arguments under trusted control. Argument parser errors
can repeat invalid arguments verbatim, including control characters.
For a variable directory in Bash, use
`stillred check --json -- "${REPORT_DIR:?}"`. The separator prevents
a value such as `--help` from requesting help instead of a check.
It does not authorize access to a directory.

The [pytest recorder](examples/record.py) runs project code and plugins
with your permissions. Use it only on trusted code. Keep auxiliary output,
including debug and log files, outside the history. Recorded XML and staging
files can contain paths, logs and stack traces. Treat them as private.

The [artifact collector](examples/collect.py) reads downloaded XML from
one trusted workflow run and stages temporary copies. It checks filenames
and expected attempts. Confirm job status and artifact authenticity
separately. Protect the downloads and temporary directory.

## Report a problem

Use GitHub private vulnerability reporting when available. Otherwise open
an issue asking for a private channel without including a sensitive payload.
Share the StillRed version, Python version, operating system and a minimal
example with invented names through the private channel. Leave out real CI
reports, agent transcripts, local paths and credentials.
