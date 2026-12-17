# SPDX-License-Identifier: Apache-2.0
"""Build the pinned local PyIgnite in a temporary directory and verify all results."""
import argparse
import hashlib
import importlib
import json
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
DATA = ROOT / "data/cantonese"


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def inputs(build):
    for line in (HERE / "inputs.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        path = ROOT / name
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"Changed input {name}")
        if name.startswith("tools/pyignite/"):
            dst = build / path.relative_to(ROOT / "tools/pyignite")
            dst.parent.mkdir(exist_ok=True)
            shutil.copyfile(path, dst)
    command = [sys.executable, "-S", str(DATA / "verify.py")]
    subprocess.run(command, check=True)
    lines = subprocess.check_output(command + ["--pairs"], encoding="utf-8")
    records = [json.loads(line) for line in lines.splitlines()]
    require(len(records) == len({r["场景"] for r in records}) == 14, "Unexpected sample")
    return {int(r["序号"]): r for r in records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate result files")
    write = parser.parse_args().write
    sys.dont_write_bytecode = True
    with tempfile.TemporaryDirectory(prefix="yue-") as d:
        build = Path(d).resolve()
        rows = inputs(build)
        subprocess.run([sys.executable, str(build / "build.py")], check=True)
        sys.path.insert(0, str(build))
        pyignite = importlib.import_module("pyignite")
        require(Path(pyignite.__file__).parent == build / "pyignite", "Wrong PyIgnite")
        import numpy as np
        import study
        print(platform.python_version(), platform.machine(), "NumPy", np.__version__,
              "PyIgnite", pyignite.__version__, "native fused")
        result = study.analyse(DATA, rows)
    folder = HERE / "results"
    if write:
        folder.mkdir(exist_ok=True)
    for name, contents in result.items():
        path = folder / name
        if write:
            path.write_bytes(contents)
        require(path.read_bytes() == contents, f"Result differs: {name}")
    require(set(result) == {p.name for p in folder.iterdir()}, "Unexpected results")
    print(f"{len(result)} result files {'written' if write else 'reproduced byte for byte'}")


if __name__ == "__main__":
    main()
