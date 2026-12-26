"""Recreate the six reports using trusted local Python source archives.

This optional experiment executes third-party tests. Use a disposable
environment. Nothing is fetched or installed by this script.
"""

import argparse
import hashlib
import io
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ARCHIVES = {
    "MarkupSafe-2.1.5": "d283d37a890ba4c1ae73ffadf8046435c76e7bc2247bbb63c00bd1a709c6544b",
    "markupsafe-3.0.2": "ee55d3edf80167e48ea11a923c7386f4669df67d7994554387f84e7d8b0a2bf0",
    "packaging-24.1": "026ed72c8ed3fcce5bf8950572258698927fd1dbda10a5e981cdf0ac37f4f002",
    "packaging-25.0": "d443872c98d677bf60f6a1f2f8c1cb748e8fe762d2bf9d3148b5599295b0fc4f",
    "pretend-1.0.9": "c90eb810cde8ebb06dafcb8796f9a95228ce796531bc806e794c2f4649aa1b10",
}
TESTS = {
    "packaging": ("packaging-24.1", "packaging-25.0", "prereleases", ["test_specifiers.py"]),
    "markupsafe": (
        "MarkupSafe-2.1.5",
        "markupsafe-3.0.2",
        "format",
        ["test_markupsafe.py", "test_escape.py"],
    ),
}

# pytest loads its own packaging during initialization. Verify which
# implementation is actually under test before collecting any cases.
RUN = """
import sys
from pathlib import Path
import pytest
if pytest.__version__ != "9.1.1":
    raise RuntimeError("Use pytest 9.1.1")
name = sys.argv[1]
for key in list(sys.modules):
    if key.split('.')[0] == name:
        del sys.modules[key]
sys.path.insert(0, str(Path.cwd()))
package = __import__(name)
if Path(package.__file__).resolve() != Path.cwd()/name/'__init__.py':
    raise RuntimeError("Wrong source tree")
raise SystemExit(pytest.main(sys.argv[2:]))
"""


def read_sources(directory):
    files = {}
    for stem, digest in ARCHIVES.items():
        payload = (directory / (stem + ".tar.gz")).read_bytes()
        if hashlib.sha256(payload).hexdigest() != digest:
            raise ValueError(f"Check archive for {stem}")
        files[stem] = {}
        with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
            for member in archive:
                if member.isfile() and member.name.endswith(".py"):
                    path = member.name.partition("/")[2]
                    files[stem][path] = archive.extractfile(member).read()
    return files


def main(source, output):
    files = read_sources(source)
    output.mkdir(parents=True)
    for name, (old, new, keyword, tests) in TESTS.items():
        directory = output / name
        directory.mkdir()
        for number, version in enumerate((old, new, new), 1):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                # Each run must have the same pytest root and JUnit identities.
                # Ancestor configuration and random temporary path prefixes vary by run.
                (root / "pytest.ini").write_text("[pytest]\njunit_family=xunit2\n", "utf8")
                (root / "tests").mkdir()
                (root / name).mkdir()
                (root / "pretend.py").write_bytes(files["pretend-1.0.9"]["pretend.py"])
                for path, data in files[version].items():
                    if path.startswith(f"src/{name}/") and path.count("/") == 2:
                        (root / name / Path(path).name).write_bytes(data)
                helpers = ["test_version.py"] if name == "packaging" else []
                for test in ["__init__.py", *helpers, *tests]:
                    (root / "tests" / test).write_bytes(files[new]["tests/" + test])
                keep = {"SYSTEMROOT", "WINDIR", "COMSPEC", "SYSTEMDRIVE", "PATHEXT", "PATH"}
                env = {k: v for k, v in os.environ.items() if k in keep}
                env.update(
                    PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                    TMP=tmp,
                    TEMP=tmp,
                    TMPDIR=tmp,
                    HOME=tmp,
                    USERPROFILE=tmp,
                )
                xml = directory / f"{number}.xml"
                command = [
                    sys.executable,
                    "-IB",
                    "-X",
                    "utf8",
                    "-c",
                    RUN,
                    name,
                    "-q",
                    "--noconftest",
                    "-p",
                    "no:cacheprovider",
                    "--tb=short",
                    "--disable-warnings",
                    f"--junitxml={xml}",
                ]
                if number == 2:
                    command.extend(["-k", keyword])
                command.extend(f"tests/{test}" for test in tests)
                result = subprocess.run(command, env=env, cwd=root, timeout=120)
                expected = int(name == "packaging" and number == 1)
                if result.returncode != expected or not xml.is_file():
                    raise RuntimeError(f"Unexpected result for {name} sample {number}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="folder with the five original .tar.gz files")
    parser.add_argument("output", type=Path, help="a new local output folder")
    args = parser.parse_args()
    main(args.source, args.output.resolve())
