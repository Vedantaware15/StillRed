# Verification after the maintainer review

We retained the [initial schedule](protocol.md), its [replication and
additional controls](followup.md), and both development runs. A maintainer
review found that two skip markers on a single case could satisfy a total
declaring two skipped tests. That could hide a contradictory pass. The
review also identified explicit privacy requests that the filter missed.
These cases have [parser tests](../tests/test_junit.py) and
[CLI tests](../tests/test_cli.py). The timing workloads do not contain
the malformed reports or those new privacy requests.

## Decision before running the corrected code

Use the revised parser, the more conservative opt-in filter and the revised
demo. Restore fresh workspaces. Repeat the entire 104-turn schedule
(`release`) and the 32 nearby control turns (`guard`) with the installed
Codex CLI. Verify the order, reports, prompts and expected answers against
each previous schedule before starting. Use the same judge, permissions,
time limits and CLI defaults throughout. Preserve every attempt, including
service delays and wrong answers. Never substitute older results.

For the release claim, require the [original gate](protocol.md) on `release`
and the [nearby gate](followup.md) on `guard`, together. Report elapsed time
and total tokens separately even if only one qualifies. Also report the
uncached input plus output, first sessions, all sessions and workload
subgroups. Earlier measurements are historical context. Never pool them
to reach an acceptance threshold.

Compare the exact model inputs against both earlier schedules. Record
SHA-256 digests of every runtime module, the workloads, data and plans.
Run `python bench/verify.py --exact-source` on the delivered tree to check
these digests for `release` and `guard`. A changed measurement input or
a changed release source requires investigation before attributing any
timing result to the current version.

An identical prompt does not guarantee identical service behavior.
The filters were already informed by earlier rounds. This is a replication
on a known task family, with no claim of generalization.
