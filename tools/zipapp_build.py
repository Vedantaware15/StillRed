"""Build the portable CLI without a backend, network access or bundled dependencies."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
ENTRY = b"from stillred.__main__ import main\nraise SystemExit(main())\n"


def build(target: Path) -> None:
    sources = [ROOT / "LICENSE", *sorted((ROOT / "stillred").glob("*.py"))]
    with ZipFile(target, "x") as archive:
        archive.writestr(ZipInfo("__main__.py"), ENTRY, compress_type=ZIP_DEFLATED)
        for file in sources:
            if file.is_symlink() or not file.is_file():
                raise ValueError("Use a clean source checkout with regular files.")
            name = file.relative_to(ROOT).as_posix()
            archive.writestr(ZipInfo(name), file.read_bytes(), compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    destination = Path("stillred.pyz")
    build(destination)
    print("Try it with python -I stillred.pyz demo")
