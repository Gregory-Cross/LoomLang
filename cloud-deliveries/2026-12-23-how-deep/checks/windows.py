"""Real Windows programs, built by the mingw gcc with the repository's flags and run by wine: the main thread has the stack that the linker reserves.
python3 -B windows.py        Each program goes to the last call that fits and to the guard. No run goes beyond it."""
import json, os, re, struct, subprocess, sys, tempfile
from pathlib import Path
import lab, programs
# Wine 9 breaks off with some environments, so it gets a bare one.
ENV = dict(PATH="/usr/bin:/bin", HOME=str(lab.WORK), WINEDEBUG="-all", WINEPREFIX=str(lab.WORK / "wine"))


def reserve(exe):
    b = Path(exe).read_bytes(); pe = struct.unpack_from("<I", b, 60)[0]
    return struct.unpack_from("<Q", b, pe + 24 + 72)[0]


def mended(b):
    """The drafted patches for seven operations have a member `far`, and <windows.h> makes that word empty. Another name for it, in this test only."""
    return re.sub(rb"\bfar\b", b"far_", b)


def build(data, at, mode="production", edits=()):
    """The two steps of the repository, with the Windows frames."""
    fill = 1 if mode == "development" else 0
    units, _ = lab.a1_bundle.bundle(data, mode, None, fill)
    frames = lab.sizes({n: mended(b) for n, b in units.items()}, lab.WIN); fill_frame = frames.pop("fill", 0)
    if fill:
        units, _ = lab.a1_bundle.bundle(data, mode, None, max(frames.values()))
        fill_frame = lab.sizes({n: mended(b) for n, b in units.items()}, lab.WIN)["fill"]
    units, meta = lab.a1_bundle.finish(data, mode, None, frames, fill_frame)
    units = lab.edited(units, edits)
    units = {n: mended(b) for n, b in units.items()}
    now = lab.sizes(units, lab.WIN); now.pop("fill", 0)
    assert edits or now == frames, "the frames of the final image are others"
    for n, b in units.items():
        (at / n).write_bytes(mended(b))
    lab.cc([*lab.WIN, "-I", at, *sorted(at.glob("*.c")), "-o", at / "program.exe"])
    return at / "program.exe", meta


def run(exe, offer):
    p = subprocess.run(["wine", str(lab.WORK / "winrun.exe"), str(exe)], input=offer, capture_output=True, env=ENV, timeout=100)
    live = re.search(rb"LIVE (\{.*\})", p.stderr)
    return dict(exit=p.returncode, out=p.stdout, err=p.stderr, live=json.loads(live[1]) if live else None)


if __name__ == "__main__":
    lab.cc(["x86_64-w64-mingw32-gcc", "-O1", lab.HERE / "winrun.c", "-o", lab.WORK / "winrun.exe"])
    for name in sys.argv[1:] or ["nothing", "chain", "both", "subject", "pairs", "prime33", "prime50"]:
        with tempfile.TemporaryDirectory(dir=lab.WORK) as t:
            if name.startswith("prime"):
                import primes
                data = lab.raw(primes.document(int(name[5:])))
                exe, meta = build(data, Path(t))
                got, here = run(exe, lab.a1_emit.prepare(data, "ordinary")[1]), lab.run(lab.image(data, full=True)[0], lab.a1_emit.prepare(data, "ordinary")[1])
                print(f"{name}: D {meta['stack']['D']}, reserve {reserve(exe)}, exit {got['exit']}, {lab.ending(got['out'])}, account closes: {lab.closed(got['live'])}, the same bytes as on Linux: {got['out'] == here['out']}")
                continue
            make = getattr(programs, name)
            exe, meta = build(lab.raw(make(3)), Path(t))
            D, R = meta["stack"]["D"], reserve(exe)
            print(f"{name}: D {D}, B {meta['B']}, reserve in the header {R}, B + margin fits: {meta['B'] + meta['S_fill'] + (1 << 20) <= R}, frames {meta['frames']}")
            for n in (0,) if name == "nothing" else (20, 300):  # `nothing` goes to the guard. Records of the others get long, so they stay below it
                d = make(n)
                exe, meta = build(lab.raw(d), Path(t))
                got = run(exe, lab.a1_emit.prepare(lab.raw(d), "ordinary")[1])
                here = lab.compiled(d, depth=D)
                print(f"   {n}: exit {got['exit']}, {lab.ending(got['out'])}, {got['out'].count(b'\n')} lines, account closes: {lab.closed(got['live'])}, the same bytes as on Linux with this D: {got['out'] == here['out']} {got['err'][:80] if got['exit'] else ''}", flush=True)
