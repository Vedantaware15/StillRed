# Release replication after the routing review

A maintainer review of the [fourth build](startup.md) found that the
optional filter treated “Use only the pasted text” differently from
“Only use the pasted text”. It could also add history to a badge edit and
miss questions about whether a test ran again. It also missed explicit
requests for counts without test details. We tightened the exclusions,
added support for that question and fixed a singular label in the terminal.
The filter remains a heuristic. Bypass it for data that must stay private.

## Plan fixed before starting

1. Archive the fourth main and nearby observations as `fourth` and
   `fourth-guard`. Preserve its `lastfailed` and `prior-upstream` diagnostics.
   Keep the missed startup target from the third build and the single
   interruption in the first rollback diagnostic.
2. On the new runtime, repeat the [104 main turns](protocol.md) and
   [32 nearby controls](followup.md) as `release` and `guard`. Restore
   empty workspaces. Retain every outcome, time and reported token count.
   Require the [same combined gate](startup.md), including both sets of
   simple controls. No result from another build can substitute for a loss.
3. Repeat the 32 [rollback](lastfailed.py) and 32 [original project](project-tests.md)
   assignments separately as `rollback` and `upstream`. Verify the same queues
   and compare model input digests to the previous build. Keep these checks
   separate from the headline percentages.
4. Add the eight policy decisions below. Check the actual file digests from
   all schedules against the published line lists, retaining their original
   order. For nonempty files, allow LF or CRLF with an optional trailing
   newline. A zero-line handoff must have zero bytes. Reject vertical tabs
   and other extra separators. The correctness rules and questions for
   earlier schedules are unchanged.
5. Use the same installed CLI, isolation, timer, model defaults and 300-second
   limit throughout. Run a sandbox smoke check first. Record source and
   prompt digests. Verify the published results with
   `python bench/verify.py --exact-source` and `python bench/upstream.py --exact-source`.

## Can the agent distinguish a blocker from an advisory failure?

In the main jobs an unresolved preview failure always coincides with
an unresolved primary failure. An agent could apply the wrong policy
and still return the right promotion flag every time.

For a separate [decision check](policy.py), take the two full
[TOML runs](data/config.json) exactly as recorded. Construct two lanes by
reusing those files under different names. Both lanes start on the old
version. In the second run, upgrade neither, only primary, only preview,
then both, in four independent workspaces per arm. All four use the
[original promotion question](study.py), a fresh conversation, and the
same strict JSON judge. Alternate which arm goes first. Use a native turn
and a filter turn for each history. No script comparison or speed claim.

The primary-only upgrade must permit promotion even though the advisory
lane has ten open failures with the same test IDs. A preview-only upgrade
must block. Also check the exact blocking and advisory sets and the
recovered count. These histories are constructed from known data and
test one decision rule. They are outside the multi-session comparison.
Use `--live policy` with the [replication runner](README.md#new-live-comparison-on-windows).
