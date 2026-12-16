"""Reproduce both benchmarks with the original, hash-checked PyIgnite sources."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def stage_sources(work, source):
    """Read the pinned objects offline or use a separately checked-out source directory."""
    manifest = json.loads((HERE / "engine/provenance.json").read_text(encoding="utf-8"))
    for record in manifest["source_files"]:
        path = Path(record["path"])
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("Unexpected engine path")
        if source is None:
            try:
                data = subprocess.check_output(
                    ["git", "cat-file", "blob", record["git_blob_sha1"]], cwd=HERE
                )
            except (FileNotFoundError, subprocess.CalledProcessError) as err:
                raise SystemExit(
                    "Use a full Git checkout, or pass --engine-dir pointing at "
                    f"tools/pyignite from {manifest['pin']}."
                ) from err
        else:
            data = (source / path).read_bytes()
        if hashlib.sha256(data).hexdigest() != record["sha256"]:
            raise ValueError(f"Unexpected bytes in {path}. Check revision and line endings.")
        target = work / "engine" / path
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine-dir", type=Path, help="Optional pinned tools/pyignite directory")
    parser.add_argument("--solve", action="store_true", help="Also solve all four MILPs with SciPy")
    parser.add_argument("--out", type=Path, help="Optionally retain results in a new directory")
    opts = parser.parse_args()
    if opts.out is not None and opts.out.exists():
        parser.error("--out must be a new directory")
    with TemporaryDirectory(prefix="excuse-me-") as td:
        work = Path(td)
        for name in ("engine", "inputs"):
            shutil.copytree(HERE / name, work / name)
        for name in ("study.py", "seats.py"):
            shutil.copyfile(HERE / name, work / name)
        stage_sources(work, opts.engine_dir)
        commands = [["engine/build.py"], ["engine/verify.py"], ["study.py"], ["seats.py"]]
        if opts.solve:
            commands[-1].append("--solve")
        for args in commands:
            subprocess.run([sys.executable, "-B", *args], cwd=work, check=True)
        actual, expected = work / "results", HERE / "results"
        if opts.out is not None:
            shutil.copytree(actual, opts.out)
        paths = {p.name for folder in (actual, expected) for p in folder.iterdir()}
        different = sorted(n for n in paths if not (actual/n).is_file()
                           or not (expected/n).is_file()
                           or (actual/n).read_bytes() != (expected/n).read_bytes())
        if different:
            raise SystemExit("Byte differences (check platform and rounding): " + ", ".join(different))
        print(f"All {len(paths)} reference files matched byte for byte.")


if __name__ == "__main__":
    main()
