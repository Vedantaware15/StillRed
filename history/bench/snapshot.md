# Giving an agent a complete failure snapshot

A maintainer already knows that a task needs CI history and has approved
sharing the entire report directory with the recipient. Does supplying
`status --json` up front help the agent reconcile partial reruns?

This separate 96-turn study follows the first 408 assignments. It cannot
replace a failed gate. See the [schedule](snapshot.py), [assignment
records](evidence/snapshot.json) and [results](results.md).

## Two ways to start each turn

Use the same model, CLI and sandbox as the paired-history study. Both
arms have the same original task, read-only reports and native tools.
**A** receives the task alone. **J** receives the unchanged task, a label
marking the following data as untrusted and never instructions, then the
full stdout of `python -B -m stillred status REPORTS --json`. Use the
assigned report directory for `REPORTS`. Preserve UTF-8 bytes except for
normalizing line endings to LF, including the final newline. Launch the
real process on every J turn, even the first. Do not ask the agent to
use a tool.

The snapshot can expose every failure identity, parameter and filename.
It covers the latest failure episode per identity and source counts.
It cannot recover every intermediate event. The operator chooses when to
attach it. This comparison does not exercise language routing, automatic
tool discovery or a competing script.

## Assignment order

Reuse the [paired histories](twins.md), release policy and four tasks in
sequence. Each project has two histories with opposite final decisions.
Each block, project and arm gets a separate workspace. Preserve helpers
and handoff files across its four fresh conversations. Files the agent
creates can affect later turns.

Run four blocks numbered 1–4. Visit projects in `PROJECTS` order on odd
blocks and in reverse on even blocks. Use the zero-based index in the
original project order. For each project, finish stages 1–4 in order.
Run both arms sequentially, with A first if `first` is zero and J first
otherwise. Each arm goes first nine times per cohort on stages 2–4.

```text
variant = (block - 1 + project_index) % 2
first = (variant + stage - 1 + (block - 1) // 2) % 2
```

- **Blocks 1–2** reuse the introduction and `held_out` requests in the
  [earlier wording bank](wording.json). Its fourth request repeats an
  earlier draft verbatim. The earlier K filter missed requests 2 and 3.
- **Blocks 3–4** keep the introduction. Preassign one isolated Codex
  writing session to each project in `PROJECTS` order. Each writer sees
  only the introduction, four goals and output requirements. Supply no
  files, tools, previous questions or results. Keep the first valid set
  of four requests even if wording repeats. Use the same set on both
  histories of its project.

Report exact repeats and repeats after case folding and removing whitespace
against all earlier drafts and among the new requests. Keep every assignment.
The new wording varies with the project, and the two cohorts run at different
times. Project, wording and time effects cannot be fully separated.

## Decision rule

Use the [original scoring and timing rules](protocol.md) and the
[paired-history answers](twins.py). Time each turn from the start of
preparation through agent exit.
Keep the 300-second agent limit, all failures, timeouts and slow turns.
Check the actual handoff file as well as the JSON reply. Missing usage
stays unknown.

J must pass **48 of 48** turns, including every required file. Report A
alongside J and flag any correct A answer lost by J. No cost gain offsets
a quality loss.

Use the **36 matched pairs from stages 2–4** for efficiency. Test elapsed
time and total tokens separately. At least one measure must meet every
condition below, using sums before ratios.

- Reduce cost against A by at least 20% overall, in each 18-pair wording
  cohort and in at least two of the three projects.
- No project may cost more than 110% of A.
- J must cost strictly less in at least 24 of the 36 pairs.

Report all four stages together, stage 1 separately, each later stage,
block, cohort and project. Include preparation, commands, nonzero exits,
cached input and uncached input plus output. Total tokens count input
including cache plus output once. Shared caches and repeated tasks limit
generalization. These observations cannot establish billed savings.
