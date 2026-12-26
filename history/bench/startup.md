# Startup regression and the final replication

The [third run](release.md) met the main quality, timing and token gates,
including the original simple tasks. The additional nearby controls failed
the launch rule. A CSS task was forwarded unchanged but preparing it took
more than one second. With 16 observations, the nearest-rank p95 is the
maximum. The entire build missed its target. A passing task and a quick
median cannot compensate for that.

For clarity, the data called `release` and `guard` in that plan are archived
as [candidate](evidence/candidate.jsonl) and
[candidate-guard](evidence/candidate-guard.jsonl). The new measurement will
use the release filenames. No outcome from the third run is replaced.

## Decision before rerunning

A process used to load the history reducer, XML support and console renderer
before it knew whether the question needed any reports. Delay those imports
and parse the small pipe interface without loading the other subcommands.
Keep the same command, wording filter, evidence table, reading rules and
permissions. A separate compatibility check also exposed test parameters
starting with numeric comparisons. Allow those bounds, preserving the
original characters as JSON escapes. The scheduled reports use none of
them. This removes avoidable startup work. A single long observation
does not tell us how much of the delay came from imports or machine load.

1. Run the unchanged [104-turn schedule](protocol.md) with a fresh set of
   workspaces. Run the unchanged [32 nearby controls](followup.md).
   Keep all 136 attempts, including service interruptions and losses.
2. Compare task bytes and report digests with earlier schedules before starting
   and verify the exact model inputs afterward. Include all preprocessing
   and measure wall time through the end of the Codex process.
3. Require the original quality and efficiency thresholds plus **both**
   independent control gates, without pooling earlier observations. Keep
   the one-second threshold and the same percentile definition.
4. Record this plan with the source hashes for `release` and `guard`. Check
   `python bench/verify.py --exact-source` on the delivered tree.

This is a repeat on known workloads. It isolates whether the new build meets
the same end-to-end criteria on this machine. It cannot isolate provider
conditions or establish the causal size of a startup improvement.
