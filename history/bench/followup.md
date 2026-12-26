# Release recheck and nearby tasks

We found an unwanted disclosure path while the first 104-turn study was
running. A question about designing a CI history page could add local test
identifiers. Freezing an integration for measurement does not justify shipping
the defect. Keep every initial observation, tighten the filter and run a
second, complete comparison on the release candidate.

## Replication

Use the [initial plan](protocol.md) without changing projects, files, prompts,
arm order, model settings, scoring or gates. Start over with new workspaces
and fresh conversations. Keep the first 104-turn study and this replication
separate. The release comparison must independently meet all initial gates.
Report each result, including missed gates, regardless of direction. The same
corpora and wording are reused. This checks repeatability on this installation
and does not add new domains.

Compare the actual bytes sent on every matching turn. A change to a measured
input must be disclosed. Preserve the runtime and assignment digests from
both measurement starts. The filtering change should affect other kinds of
questions, so test those separately.

## Nearby tasks

[Eight additional questions](followup.py) each have two A/K pairs, with
arm order reversed for the second block. Give each turn a new workspace with
two historical reports and identical supporting files. The original A and K
interfaces handle every request, including those that explicitly ask to omit
history. Include CLI startup and preprocessing in elapsed time.

Count every assigned attempt. These are regression cases chosen around a
known failure mode. They are not an unbiased estimate of routing accuracy.
Only the revised integration and native Codex run this additional comparison.
An offline replay of the original filter is a routing check, not evidence of
poorer model performance or work quality.

- Score exact JSON types and values. For the first two cases also open the
  generated CSS or HTML file and check its single line, including whitespace
  inside the line. Accept either standard line ending and an optional final
  newline. A missing file or incomplete model turn fails.
- Require 16 correct K turns, 16 byte-identical prompts with no history added,
  nearest-rank p95 filter time below one second, and aggregate K wall time
  at most 1.20 times A. Report individual variation. Evaluate these controls
  separately from the original 16 pairs.
- Do not pool these tasks with the sessions 2–4 efficiency measure.

A clean result means the named examples passed. A text classifier is not a
privacy boundary. Keep the pipeline opt-in and inspect its output first.
