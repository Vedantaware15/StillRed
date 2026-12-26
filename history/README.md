# Historical studies

This is the offline evidence for StillRed 0.1 and the **unreleased 0.2
candidate**. The candidate code here exists for reproduction only. It is
excluded from the current wheel and portable CLI. Its language filter could
expose test names or steer a writing task off course. Never install the
archive or connect its live runners to your account.

[Current product](../README.md) · [Current measurements](../bench/results.md) ·
[0.2 observations](bench/results.md) · [0.1 observations](bench/README.md) ·
[Tooltip failure](bench/tooltip.md)

Run the following from this directory with Python 3.11 or newer.
Each command starts a fresh process and checks the recorded version.
No model access is needed.

```sh
python bench/verify.py --exact-source
python bench/upstream.py --exact-source
python bench/check_routing.py
python bench/check_tooltip.py
python -m unittest discover -s bench
python -m unittest discover -s tests
```

The study plans are kept byte-for-byte. Their instructions and results
describe earlier builds. For the optional third-party data collection in
[the paired history plan](bench/twins.md), create the parent directory
before starting. The command expects a destination that does not yet exist.

```sh
python -c "from pathlib import Path; Path('.private').mkdir(exist_ok=True)"
```

Use a separate disposable environment for any third-party code. The offline
verification commands above use the published observations and require no
upstream packages. Only the [current instructions](../CONTRIBUTING.md)
apply to the shipping runtime.
