"""Windows images made with mingw, with the stack that their header reserves, under wine: one call below the limit, at it, one above.
python3 wine.py WINRUN.EXE [NAME..]     Wine isn't Windows: the size of what the system's own functions use is wine's."""
import json, os, subprocess, sys
import limit, made, rig

ENV = dict(PATH="/usr/bin:/bin", HOME=str(rig.WORK), WINEPREFIX=str(rig.WORK / "wine"), WINEDEBUG="-all")


def run(winrun, exe, data, observer):
    p = subprocess.run(["wine", winrun, "Z:" + str(exe).replace("/", "\\")], input=rig.AE.prepare(data, observer)[1], capture_output=True, env=ENV, timeout=200)
    err, _, live = p.stderr.partition(b"LIVE ")
    return p.returncode, p.stdout, err.decode(errors="replace").strip(), json.loads(live) if live.strip() else {}


def one(winrun, name):
    defs = made.FAMILIES[name]
    data = rig.raw(made.start(defs, 6, name)[0])
    for mode in rig.MODES:
        u, meta = rig.whole(data, mode, rig.WIN)
        exe = rig.link(u, rig.WIN)
        D = meta["stack"]["D"]
        small, tails = made.start(defs, 6, name)
        off = 6 - limit.levels(rig.reference(rig.raw(small))[1], tails)[0]
        says = []
        for frames in (D - 1, D, D + 1):
            start, tails = made.start(defs, frames + off, name)
            observer = rig.OBSERVERS[frames % 2]
            text = rig.reference(rig.raw(start), observer, timeout=200)[1]
            assert limit.levels(text, tails)[0] == frames
            want, _, how = limit.expected(text, tails, D)
            code, got, err, live = run(winrun, exe, rig.raw(start), observer)
            says.append("%+d %s %s" % (frames - D, how, "right" if (code, got, err) == (0, want, "") and rig.account(live) else "WRONG exit %d %s" % (code, err[-200:])))
        print("%-10s %-11s frames %s, reserve %d, D %d, B %d: %s" % (name, mode, sorted(meta["frames"].values()), rig.reserve(exe), D, meta["B"], "; ".join(says)), flush=True)
        exe.unlink()


if __name__ == "__main__":
    for n in sys.argv[2:]:
        one(sys.argv[1], n)
