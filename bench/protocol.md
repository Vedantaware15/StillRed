# StillRed 0.3 · Does an approved handoff help on later shifts?

The previous task filter could make an agent worse at a writing task.
The current host interface makes no guesses about intent. This plan
tests the benefit of supplying a snapshot on a CI job already approved
for that directory and recipient. It separately measures ordinary jobs
under the default policy. It cannot tell how often a human or another
system will choose the right policy.

## Scope and independent comparison

Freeze the [input builder](plan.py), runtime, scoring definitions, CLI
digest, job list, input hashes, expected file contents, outgoing bytes
and blind label orders before starting the first scored turn. Use only
a local Codex CLI with the account's existing default, no external LLM,
web or MCP. Run one turn at a time with a fresh conversation and a
300 second agent limit. Preserve all assigned rows, including failures,
timeouts, incorrect files and outliers. No retries of a scored turn or
selective replacements. Any new series gets its own plan and results.
Missing usage precludes a complete token claim. A detected machine
suspend precludes a timing win for the affected comparison.

All arms have identical native tools and the same original files.
The tasks give no instructions to invoke StillRed or a script.
The agent can create and reuse helpers. Use separate persistent workspaces
per arm, project and block for the CI study, a fresh one per single task.
Protect all provided files, check before and after each turn, preserve files
created by the agent, and check the next workspace state against the last.

| Arm | Host behavior |
| --- | --- |
| A | Original task, native tools alone. |
| J | Trusted CI job. Run the shipping `preview` with both approvals set. Include the entire labeled `status --json` snapshot from the first turn. |
| S | Same CI job. Run a [prewritten script](../history/bench/strong.py) that supplies a compact evidence table after the first turn if its conditions hold. |
| D | Ordinary job. Call the shipping `preview` with its default arguments. Demand exactly the original bytes. |

Use in-process host functions for J, S and D. Run the real preparation
again within each measured turn. Count elapsed time from before preparation
through agent process exit, including shell use and model startup.
The Python host and study inputs are already loaded. Exclude study setup,
file provisioning, post-run grading, human review and script development
or maintenance from all arms. S does less validation than StillRed and
formats data differently. S is a genuine alternative for a trusted workflow.
It is neither a straw baseline nor a byte-matched copy of J. Report S even
if it wins. Test workflow efficiency, not a change in the underlying model.

## CI study · 144 turns

Use the three projects and two opposite-decision histories per project from
the [paired histories](../history/bench/twins.md). Replay exactly the
96 A/J task and input combinations of the
[previous JSON follow-up](../history/bench/repeat.md), adding S to each
pair. These are known, normalized reports and previously seen requests,
not an unseen sample of repositories. Check all new A/J sent bytes against
the previous records before measuring. Use the rotating and reversed
[three-arm schedule](../history/bench/twins.py), replacing K with J.
Within each wording cohort the two blocks use opposite histories.
Every arm occupies each order position equally across later turns.
Each of 12 matched workspaces per arm advances through four sessions.

1. Inspect the first report.
2. Reconcile the earlier failures with a later selection.
3. Produce a handoff file and a matching answer.
4. Decide whether the release can proceed under the given lane policy.

Use the independent [backwards history oracle](../history/bench/twins.py)
and the [original grader](../history/bench/study.py). Every required file
must actually exist and have the right lines, allowing arbitrary row order
and standard newlines. Report all wrong, incomplete and lost answers.
J must score 48/48, including the first session and all required files.

Use **all 36 matched pairs in sessions 2–4** for efficiency. Apply the
[previous threshold](../history/bench/metrics.py) separately to elapsed
time and total tokens. One metric must satisfy all of the following.

- Reduce the pooled sum versus A by at least 20%.
- Reduce it by at least 20% in each 18-pair wording cohort.
- Reduce it by at least 20% in at least two of the three projects.
- No project may cost over 110% of A.
- Win at least 24 of 36 pairs.

Report total tokens as input including cache plus output once. Also
report input without cache plus output, cached input, commands, failed
commands and preparation. Report the first session separately, results
by cohort, project, session and order, adverse pairs and sensitivity to
removing one matched workspace at a time. A single favorable subset cannot
rescue a failed gate. Do not infer a currency saving or a population effect.

## Ordinary work · 64 turns

Keep both earlier control groups separate. Use all eight
[simple tasks](../history/bench/controls.py) twice per arm and all eight
[nearby tasks](../history/bench/followup.py) twice per arm, alternating and
reversing order as in the original schedule. Reports are present even
when unrelated. Include the CSS and HTML files in the grading.

Require each group to pass all four original checks. All 16 D turns must
be correct. Every D input must be byte-identical to the original. Nearest-rank
p95 preparation must be under one second. The D time sum must not exceed
120% of A. Publish individual slow pairs and the largest slowdown.
Separately instrument the host's default path for report access.
This guarantee does not restrict a model's own shell permissions.

## Known writing failure · 12 turns and two blind assessments

Reuse the [tooltip request](../history/bench/tooltip.md) because it exposed
a defect in the earlier filter. Use the same eighteen XML files, six pairs
in order AD, DA, DA, AD, AD, DA and the same rubric. Conduct two fresh
grading conversations without tools on randomized opaque labels. Grade
meaning, readiness and extra CI detail separately. A usable response must
convey the requested behavior, be ready as one tooltip, and introduce no
unrequested CI detail. Report both judgments and all original answers.
Do not treat repeated answers as independent questions. Require no additions,
no lost usable responses under either grading and no extra CI detail for D.
Check the same preparation and aggregate time bounds for this case and
report them separately from the two control groups. A disagreement stays
visible. Do not select a favorable judge.

Keep the original harmful result and all previous series visible.
The follow-up tests explicit routing, never autonomous discovery.
