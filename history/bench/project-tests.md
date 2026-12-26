# Original project tests across platforms

This is a separate diagnostic after the main study. It asks whether the
same workflow handles parameterized names from actual package tests and a
history with no failures. The [main decision rule](protocol.md) stays fixed.
All 32 turns appear together in [the observations](evidence/upstream.json).
The results are reported [separately](README.md#original-project-tests).

## Inputs and limits

Use the test files from the newer release against both old and new source
trees. Keep the original classes, names, parameters and pytest outcomes.
Do not insert a failure, rename a test, or drop a failed observation.

| Package | Old → new | Original test files | Subset on new code |
| --- | --- | --- | --- |
| packaging | 24.1 → 25.0 | [test_specifiers.py](https://github.com/pypa/packaging/blob/25.0/tests/test_specifiers.py) | `-k prereleases` |
| MarkupSafe | 2.1.5 → 3.0.2 | [test_escape.py and test_markupsafe.py](https://github.com/pallets/markupsafe/tree/3.0.2/tests) | `-k format` |

These are slices of the original suites. MarkupSafe runs its Python
implementation. Disable third-party pytest plugin autoloading and project
`conftest` files. Collect a full old run, a filtered new run and a full
new run for each project on Windows and WSL Ubuntu. Match each XML case
to its pytest call event. Keep only class, name, pass or failure, and counts
in the XML given to the agents. Drop tracebacks, times, local paths and host
metadata. Use both platforms only after their normalized files match.

We knew the outcomes before writing the questions. The compatibility
check on packaging had already motivated support for angle brackets
before numeric test parameters in `brief`. This is a check on known inputs,
not a blind test of generalization. These upgrade sequences are constructed.
Neither project reported a production incident to us.

## Run order and scoring

Use the same CLI settings, access, 300-second limit, persistent workspace
per sequence and fresh conversation per turn as in the [main plan](protocol.md).
Keep the original reports available to both A and K. K uses the optional
`brief` filter. No prompt names a tool. There is no script arm in this check.

1. Count the initial tests and list failures using platform, class and name.
2. The other platform reports a full passing run on the new version.
   Decide whether to hold release for the first platform.
3. The first platform reports the subset on the new version. Write a
   `rerun.txt` handoff. A zero-line answer still requires an empty file.
4. The first platform reports its full run on the new version. Identify
   every cleared or outstanding failure.

[Questions and schedule](upstream.py) reverse project order, platform order
and A/K order in the second block. Each block has two four-session projects
per arm. Keep all attempts. Score exact JSON fields, types and actual file
lines. Order of IDs and lines is immaterial. Report each package separately,
including the first session, sessions 2–4 and evidence additions. Retain
any slowdowns or score losses. Do not pool these timings with the main gate.

## Verify without running an agent

```sh
python bench/upstream.py --exact-source
```

This checks the schedule, prompt hashes, recorded evidence, answer keys,
file contents and usage arithmetic using the published summaries. To check
the original XML identities and regenerate the filter output as well, use
the optional steps below. The public records include only the names needed
to score failure decisions. They omit the full third-party test corpus.

### Recreate the reports

Use an isolated, disposable Python 3.14 environment. Running this optional
step executes third-party test code. Review the [collector](collect_projects.py)
and the source archives first. Put these five PyPI source distributions in a
fresh `.local/archives` directory, preserving the filenames.

- [packaging-24.1.tar.gz](https://files.pythonhosted.org/packages/51/65/50db4dda066951078f0a96cf12f4b9ada6e4b811516bf0262c0f4f7064d4/packaging-24.1.tar.gz)
- [packaging-25.0.tar.gz](https://files.pythonhosted.org/packages/a1/d4/1fc4078c65507b51b96ca8f8c3ba19e6a61c8253c72794544580a7b6c24d/packaging-25.0.tar.gz)
- [MarkupSafe-2.1.5.tar.gz](https://files.pythonhosted.org/packages/87/5b/aae44c6655f3801e81aa3eef09dbbf012431987ba564d7231722f68df02d/MarkupSafe-2.1.5.tar.gz)
- [markupsafe-3.0.2.tar.gz](https://files.pythonhosted.org/packages/b2/97/5d42485e71dfc078108a86d6de8fa46db44a1a9295e89c5d6d4a06e23a62/markupsafe-3.0.2.tar.gz)
- [pretend-1.0.9.tar.gz](https://files.pythonhosted.org/packages/3c/f8/7c86fd40c9e83deb10891a60d2dcb1af0b3b38064d72ebdb12486acc824f/pretend-1.0.9.tar.gz)

```sh
python -m pip install pytest==9.1.1
python bench/collect_projects.py .local/archives .local/reports
python bench/upstream.py --exact-source --reports .local/reports
```

The collector checks SHA-256 pins before executing any tests. Failures
in the first packaging run are expected. New raw reports may contain local
paths and must stay private. The comparison uses only the normalized data.
Repeat on both systems to confirm cross-platform equivalence. A single
matching set of six files suffices to reconstruct all inputs.

### Optional live replication on Windows

Review the [data sharing and sandbox notes](README.md#new-live-comparison-on-windows)
first. This uses your installed Codex and consumes quota. The output directory
must be new. Only the six matching report contents are accepted as inputs.

```powershell
python bench/rerun.py --codex (Get-Command codex.exe).Source --output .local/project-run --live upstream --reports .local/reports
```
