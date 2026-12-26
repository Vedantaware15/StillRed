# StillRed 0.2 measurement plan

## Freeze and scope

1. Retain all 1,008 earlier assignments, their inputs and scores. Keep the
   missing stream as a failure with no imputed usage. Treat timings as
   specific to the measured builds.
2. Run a fresh sandbox smoke check. Then use a 12-turn calibration sequence
   with the original Mistune development tasks, covering all three interfaces.
   Two pre-release filters already ran this calibration. Repeat it with the
   final source. Keep all three rounds separate from the replication and
   the new projects. The two early filters exposed additional routing
   errors on other tasks before the main measurement began.
3. Repeat **all 208** assignments of the 0.1 release. Reconstruct and compare
   their exact tasks, sent bytes, input files, order and scoring keys against
   the old queues before execution. Use new workspaces, keep files between
   shifts and start each turn in a fresh local Codex CLI conversation.
   Include the same 104 [main](protocol.md), 32 [nearby](followup.md),
   32 [rollback](lastfailed.py), 32 [original project](project-tests.md)
   and eight [policy](routing.md) turns. Count all assigned work.
4. Keep the release gate from the [original plan](protocol.md) and
   [startup check](startup.md). Use both control groups separately.
   Do not substitute another measure, another group or a favorable subset.
   Keep the original script N in this replication. Evaluate the separate
   matched script S on the new [paired histories](twins.md).
5. No setup, prompt or software change between arms except the assigned input
   transformation. Include wrapper time. Count the CLI's input and output
   once each, including cached input. Report cache-excluded input plus output,
   wall time, command count and nonzero exits separately. Do not turn token
   counts into subscription costs. All new work uses the local default model
   with the same isolated workspace and a 300 second process limit.
6. Hold a written handoff to the same byte and answer requirements on every
   arm. Preserve failed attempts. If the CLI cannot complete, keep its raw
   events, inspect the host and account, and resume at the next unattempted
   assignment. Missing usage precludes a complete token comparison.
   Product changes affecting runtime require fresh measurements, with old
   rounds kept separate.

## What this tests

These are known workloads. The release gate checks repeatability on a fixed
test bench. Fresh projects, decision diversity and a script with the same
state labels are separate checks on how far that result travels. A speedup
over native tools alone cannot establish an advantage over that script.
The history is in the files. A native session can also write and reuse
scripts. We do not isolate model learning, persistent chat or cache eviction.

The private driver guards original inputs during the turn and compares them
afterward. It retains event logs, file bytes, timestamps and hashes. Public
records omit local command output, host paths and identifiers. They are
sufficient to recheck scoring and arithmetic. A reader cannot authenticate
the existence or timing of an external service call from a digest alone.
