"""GCC's own stack report for the generated functions, from a separate compile of program.c (A-1c).

The image is not built here, and no byte of it changes. Each generated function must
be reported once and as static, so it has no alloca and no variable array. The caller
compares each size with the frame that the reader takes from the image's assembly.
The caller holds the build slot."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

import c_forms

ROW = re.compile(r"[^\t]*:\d+:\d+:(\w+)\t(\d+)\t([\w,]+)")
GENERATED = re.compile(r"root|definition_\d+|group_\d+|fill")


def rows(text):
    """The report of one unit: each function's bytes and its kind."""
    found = {}
    for line in text.splitlines():
        row = ROW.fullmatch(line)
        if not row or row[1] in found:
            raise ValueError("stack report line " + line[:200])
        found[row[1]] = int(row[2]), row[3]
    return found


def check(found):
    """Sizes of root, the printed definitions and the fill. Any other kind than static refuses."""
    generated = {name: row for name, row in found.items() if GENERATED.fullmatch(name)}
    if "root" not in generated:
        raise ValueError("stack report without root")
    for name, (size, kind) in generated.items():
        if kind != "static" or size <= 0:
            raise ValueError(f"stack report of {name}: {size} {kind}")
    return {name: size for name, (size, _) in generated.items()}


def report(units, keep=None):
    """Compile program.c alone with the image's flags and -fstack-usage. Also return its assembly."""
    if not c_forms.pinned():
        raise ValueError("pinned compiler")
    gcc = c_forms.TOOLS[0][0]
    system = os.environ["SystemRoot"]
    with tempfile.TemporaryDirectory(prefix="a1-stack-", dir=keep) as folder:
        directory = Path(folder)
        for name, data in units.items():
            (directory / name).write_bytes(data)
        env = dict(SystemRoot=system, WINDIR=system, LC_ALL="C", TEMP=folder, TMP=folder,
                   PATH=str(gcc.parent) + os.pathsep + str(Path(system) / "System32"))
        subprocess.run([str(gcc), *c_forms.FLAGS, "-I", folder, "-fstack-usage", "-S", "program.c", "-o", "program.s"],
                       env=env, cwd=directory, check=True, capture_output=True, timeout=120, stdin=subprocess.DEVNULL)
        return check(rows((directory / "program.su").read_text("utf-8"))), (directory / "program.s").read_text("utf-8")
