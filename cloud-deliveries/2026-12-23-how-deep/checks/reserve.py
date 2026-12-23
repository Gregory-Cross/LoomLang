"""One flag of the linker for more depth on Windows: a reserve of 4 MiB in place of 2, and the limit computed from it.    python3 -B reserve.py"""
import tempfile
from pathlib import Path
import lab, programs, windows
if __name__ == "__main__":
    lab.cc(["x86_64-w64-mingw32-gcc", "-O1", lab.HERE / "winrun.c", "-o", lab.WORK / "winrun.exe"])
    lab.a1_bundle.STACK_RESERVE = 4 << 20
    lab.WIN += ["-Wl,--stack,%d" % (4 << 20)]
    data = lab.raw(programs.nothing(0))
    with tempfile.TemporaryDirectory(dir=lab.WORK) as t:
        exe, meta = windows.build(data, Path(t))
        got = windows.run(exe, lab.a1_emit.prepare(data, "ordinary")[1])
        print(f"nothing: reserve in the header {windows.reserve(exe)}, D {meta['stack']['D']}, B {meta['B']}, exit {got['exit']}, {lab.ending(got['out'])}, {got['out'].count(b'\n')} lines, account closes: {lab.closed(got['live'])}")
