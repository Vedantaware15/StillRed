# StillRed

[![Linux and Windows tests](https://github.com/duytran2525/StillRed/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/duytran2525/StillRed/actions/workflows/test.yml) · [Tiếng Việt](docs/vi.md)

**The rerun passed. Did it run the failing test?**

StillRed compares [pytest-style JUnit XML](docs/reports.md#junit-input-contract)
across CI jobs. It names each failed test, the file it failed in and the
later report that verified it, if any. The CLI runs locally on Python 3.11+
with the standard library.

**[Try it in your browser](https://bodoi.me/StillRed/)** · [Watch 26 seconds](https://bodoi.me/StillRed/#watch) · [Download the CLI](https://github.com/duytran2525/StillRed/releases/download/v0.3.0/stillred.pyz) · [Release and checksums](https://github.com/duytran2525/StillRed/releases/tag/v0.3.0)

[![A green rerun passed 341 cases but covered only four of the ten failures. Six still need verification.](docs/rerun.svg)](https://bodoi.me/StillRed/#replay)

**341 passed.** Only four of the ten earlier failures ran again. In the
[interactive replay](https://bodoi.me/StillRed/#replay), select which of the six missing tests
pass in a simulated third run. See how the checklist and exit code change.
The first two reports come from a [recorded TOML upgrade](examples/green.py).

[Try it locally](#try-it) · [Use your reports](#track-a-rerun) · [GitHub Actions](docs/reports.md#github-actions-reruns) · [Agent handoff](#use-with-an-agent) · [Codex results](#what-changed-for-codex)

## Try it

**One command with uv.** This fetches the v0.3.0 wheel from GitHub and
runs a small checkout example. No clone or account required.

```sh
uvx --from https://github.com/duytran2525/StillRed/releases/download/v0.3.0/stillred-0.3.0-py3-none-any.whl stillred demo
```

**Python only.** Download [stillred.pyz](https://github.com/duytran2525/StillRed/releases/download/v0.3.0/stillred.pyz) and run
`python -I stillred.pyz demo`. Both commands show a coupon test failing,
a guest-only rerun passing and the coupon failure staying open until run three.

**From a checkout**, use `python -m stillred demo` or install the command
in an isolated environment with `python -m pip install .`.
To [build the portable file](tools/zipapp_build.py), run
`python tools/zipapp_build.py`.

### See the six missing tests

Download the [offline replay ZIP](https://github.com/duytran2525/StillRed/archive/dbd729af0ef9e16219545f87a07015ab3a08faeb.zip), extract it and open `index.html`.
For the exact same six findings in your terminal, extract `reports.zip`
from that folder next to the portable CLI. Run
`python -I stillred.pyz check reports/ --markdown`. Exit 1 is expected.

You can also recreate the two reports directly from a source checkout.

```sh
python examples/green.py --save demo-reports
python -m stillred status demo-reports
```

The first command reconstructs two reports from a [recorded pytest run](history/bench/data/config.json)
on a TOML parser upgrade. It requires a **new** directory. The second
command lists the six missing IDs and their source report.

```text
1-primary.xml  tomli==2.2.1  681 cases  10 failed
2-primary.xml  tomli==2.4.0  341 cases  0 failed

Later passed: 4   Still unverified: 6
```

## Track a rerun

With pytest 9.1+ installed, run `python examples/checkout.py` from the checkout.
It runs a tiny project three times in a temporary folder. After the green
guest-only rerun, StillRed reports

```text
Run 2  |  2 runs  |  1 unverified  |  0 later passed
  ? [linux] "test_checkout" :: "test_coupon"
    failed in 1-linux.xml -> not in the latest report (2-linux.xml)
```

The third run passes `test_coupon` and supplies the missing proof.

**Already have reports?** Put completed files for one change and test scope
in a fresh directory. Use `1.xml`, `2.xml` for one environment or
`1-linux.xml`, `1-windows.xml`, `2-linux.xml` for a matrix. Keep earlier files.
The number sets the order. The suffix identifies a lane. With the command
installed, run

```sh
stillred status reports/ --all
```

A Linux failure needs a later, unambiguous pass in the same lane with the
same class and test name. A Windows pass, a skip, a duplicate or a missing
case cannot clear it. A new failure reopens the case.

| Goal | Command |
| --- | --- |
| List up to 20 unresolved tests | `stillred status reports/` |
| Include all open and verified failures | `stillred status reports/ --all` |
| Make a checklist of the first 20 unresolved tests | `stillred status reports/ --markdown` |
| Read all findings in another tool | `stillred status reports/ --json` |
| Check in CI and list up to 20 unresolved tests | `stillred check reports/ --markdown` |

`check` returns **0** when every observed failure has a later pass, **1**
when any remain open and **2** for invalid input. Keep your runner's exit
status. A missing job can leave no record. An interrupted job can leave
passing XML. See [recording completed pytest jobs](docs/reports.md#only-admit-completed-jobs),
[GitHub Actions reruns](docs/reports.md#github-actions-reruns) and
[checking for missing attempts](docs/reports.md#check-for-missing-attempts-before-reading-xml).

## Use with an agent

For a list of outstanding tests, use `status` directly. For a handoff across
coding sessions, [preview the findings](docs/agents.md#hand-off-an-approved-ci-snapshot)
and give the next agent your question and the approved JSON. Try it with the
[demo reports](#see-the-six-missing-tests).

```sh
python -m stillred status demo-reports --json
```

Only share a snapshot if the recipient may see every lane, name and parameter.
The [Python helper](docs/agents.md#keep-ordinary-tasks-unchanged) leaves tasks
unchanged by default. The optional [read-only MCP server](docs/agents.md#read-only-mcp-over-stdio)
reads reports at startup. Enable it only for the investigation.

**Tried the 0.2 candidate?** Remove `brief` from your pipelines. StillRed
0.3 no longer uses prompt wording to decide whether to read reports.

## What changed for Codex?

We gave Codex the same JUnit reports in 12 four-session workflows across
Click, more-itertools and TOMLKit. We reused report histories and
16 distinct task texts from an earlier study across 48 assignments per arm.
Each session started a fresh conversation. Each arm could keep files and scripts.
**All three answered 48/48 correctly**, including the required handoff files.

Here are the totals for the **36 tasks after session one** in each arm.
Time includes host preparation. Total tokens include cached input.

| What Codex received | Seconds | Total tokens | Uncached input + output |
| --- | ---: | ---: | ---: |
| Task and native tools | 1,205.76 | 1,182,578 | 308,282 |
| Same task + approved StillRed JSON | 916.77 | 796,555 | 251,260 |
| Same task + a [prewritten script](history/bench/strong.py) | 889.41 | 784,128 | 252,979 |

StillRed took **24.0% less time** and used **32.6% fewer total tokens**
than native Codex. Excluding cached input, the reduction was 18.5%.
The script was slightly faster and used fewer total tokens than StillRed.
If your team already has a reliable script, keep it.

The host supplied approved CI evidence. Human review time,
automatic tool discovery and billing were outside the study.

- **Review time matters.** Adding 0.40 seconds per StillRed handoff would
  put the second wording group below the required 20% time reduction.
  The pooled time advantage disappears at 8.03 seconds per handoff.
- **Cache matters.** Giving fresh input, cached input and output hypothetical
  weights of 1, 0.1 and 4 reduces StillRed's advantage over native Codex to
  21.4% in weighted units. It uses 2.0% more than the script by that measure.
  Only one project saves 20% under these weights, short of the two required
  for the study's project-level check on the declared metrics.
  [Reproduce both calculations](CONTRIBUTING.md#sensitivity-to-review-time-and-cache).

The default path preserved the original bytes in all 38 trials of ordinary
work. They covered 17 distinct prompts, including a tooltip request that
exposed a mistake in the earlier filter.

[See every comparison and slower pair](bench/results.md) ·
[Study design](bench/protocol.md) · [Replay without Codex](bench/results.md#verify-locally)

**Earlier results from the unreleased 0.2 candidate.** A host suspension
interrupted the first JSON study. The [full repeat](history/bench/results.md#full-repeat)
missed the timing threshold and used 0.6% more uncached input plus output.
The retired filter lost to a [script](history/bench/results.md#where-the-matched-script-differs)
and introduced unrequested CI detail in all six [tooltip answers](history/bench/tooltip.md).
The [explicit bypass](history/bench/results.md#using-an-explicit-bypass)
kept the prompt intact but took 17.0% longer in six new pairs.

## When to skip it

Use [pytest --lf](https://docs.pytest.org/en/stable/how-to/cache.html)
to rerun known failures when its cache is available. Keep your CI view or
script if it already tracks the evidence you need. StillRed fits a short
history of partial reruns held in files. It cannot tell you why a test
failed or whether a build is safe to ship.

## Help test a reporter

Does your test runner preserve the same test ID across reruns?
[Try three tiny jobs](docs/reports.md#can-i-use-another-runner) and
[share a compatibility result](https://github.com/duytran2525/StillRed/issues/new?template=reporter.yml).
Use invented names and leave private logs out. If StillRed caught a gap
in your CI, star the repo to find it again.

[Report format](docs/reports.md) · [Agent integration](docs/agents.md) ·
[Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) ·
[Code of conduct](CODE_OF_CONDUCT.md) · [MIT](LICENSE)
