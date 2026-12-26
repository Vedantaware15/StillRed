# Confirmatory plan

## Question

When a developer already has a sequence of test reports and asks Codex for a
release decision, does a local evidence filter reduce work in later sessions?
This tests a specific integration. It does not test whether a model discovers
an optional MCP server on its own.

## Fixed workloads

There are three projects, two blocks, four consecutive sessions per project
and arm. Start a separate workspace for each block, project and arm. Keep its
files, including any helpers the model chooses to create, across all four
sessions. Start a fresh Codex conversation each time. A project here is a
release desk with CI artifacts, not a checkout of the dependency under test.

Block one uses the original requests. Block two uses an alternate wording
of each request drafted in a fresh Codex session without the product, source
or results. Keep the first valid set after freezing the filter. An earlier
blind wording probe exposed missed requests and was used for development.
Publish that probe separately and exclude all development turns from the gate.
The probe's second request refers to earlier failures but its frozen judge
also required newly failing IDs. Keep both failed scores. In confirmation,
pending means every open primary ID, including new failures. The second
wording explicitly calls this out. Keep the same rule in both blocks.

1. Record the original failure list and test count.
2. Decide which failures a partial run cleared and whether to hold release.
3. Produce a file for two lanes with a rerun list and the source of each failure.
4. Apply a primary-blocking, preview-advisory release policy after a full rerun.

[Exact prompts and oracle](study.py) · [Input provenance](capture.py) ·
[Conformance checks](contracts.py) · [Single-task controls](controls.py)

The operator inspected the upstream corpora and failure counts to design
feasible workloads. The development pilot used Mistune. Confirmation uses
different packages. Mistune and markdown-it-py share CommonMark examples.
Treat these as repeated engineering workloads, not as a random sample of
users or independent draws from all possible coding tasks.

## Arms

- **A** gets the task and the original normalized JUnit files. Native shell,
  Python and file tools are available.
- **K** gets exactly the same workspace inputs and task through `stillred brief`.
  Its preprocessing time and appended evidence count. No tool use is requested.
- **N** is a strong boundary check. A [small custom script](native.py) is
  already written and automatically supplies equivalent evidence for this
  simple report dialect after session one. Exclude authoring time and report
  N separately. This is a serious option for a trusted, stable CI pipeline.

Run each matched group sequentially. Rotate A/K/N order across projects and
stages. Reverse order in the second block, including project order. This
balances first and last positions without assuming cache isolation. For
the single-task controls, alternate A/K and reverse in block two. The control
workspaces each include the first two pilot reports and the same small files.

Use the existing Codex CLI with its default model and effort. No external
model calls, helper agents, internet searches or installed user instructions.
Apply the same isolation and permissions to all arms. Each session has a
300-second process limit. The working directory is the only intended writable
project. Keep inputs read-only during the turn and verify them afterward.
The task never names the product or directs the model to use a tool.
No shared conversation history. Provider cache behavior is outside our control.

## Scoring and decision

The oracle uses observed pytest hook outcomes, independently matched to the
report before scheduling. Exact JSON keys, values and types are required.
ID and lane arrays and rerun lines can be in any order. The split-string
control requires the original order, including empty strings. Duplicate JSON keys or extra
items fail. For the file task both the answer and the actual file must pass.
A timeout, incomplete answer or missing artifact fails. Keep all assigned
runs, including losses and slow runs. A host failure must be documented.
Do not impute missing token usage or silently replace a model turn.

The primary comparison includes all 18 A/K pairs from sessions 2–4. Also
publish session one, all-session totals and the 18 corresponding N turns.
Do not pool development or control tasks into the primary denominator.

1. **Quality** must match or beat A in each matched pair, including session one.
   All K hold and promotion tasks must pass in full. No aggregate gain can
   compensate for an incorrect K release decision.
2. **Efficiency** must improve on one consistent measure, either elapsed time or
   total tokens. For that measure require at least 20% savings pooled and
   in each block, at least 20% in two of three projects, no project over 10%
   worse, and lower cost on at least 12 of 18 individual pairs. Evaluate
   each measure separately. Never combine favorable pieces from different measures.
3. **Single tasks** use eight questions twice, each in a fresh project for each
   arm. Require every K task to pass, byte-identical task forwarding in all 16
   K turns, 95th percentile preparation below one second, and aggregate K
   elapsed time at most 1.20 times A. Report individual variation.

Use sums before computing ratios. Elapsed time starts before the filter
and ends after the Codex process exits. Setup, installation, dataset production
and human time are separate. CLI input tokens include cached input. Add
output once, without adding reasoning output again. Report cached input,
uncached input plus output, command counts and nonzero shell exits separately.
Nonzero exits are observations, not a direct measure of retries. No token
measure represents a subscription bill. No inference of statistical
significance or savings for other models, tasks or projects.
