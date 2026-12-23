"""A definition whose call waits inside k others: go(id(id(..x-1..))). The frame doesn't grow with k, but the table of open argument sets is k times D.
python3 nested.py K [run]     with TREE = either tree. Says whether the image can be made and how large its zeroed memory is."""
import subprocess, sys, time
import rig, made


def program(k, n):
    # by hand, since the writer of made.py recurses
    d, _ = made.start(dict(main=(["x"], ("go", "x")), id=(["x"], "x"), go=(["x"], ("if0", "x", 0, ("go", ("sub", "x", 1))))), n)
    s = d["program"]["definitions"]["go"]["sites"]
    call = next(o for o, x in s.items() if x and x[0] == "call")
    inner = s[call][2][0]
    s["w0"] = ["call", "go", [inner]]                 # this one waits: it stands in an argument
    for i in range(1, k):
        s["w%d" % i] = ["call", "id", ["w%d" % (i - 1)]]
    s[call] = ["call", "id", ["w%d" % (k - 1)]]
    return d


if __name__ == "__main__":
    k = int(sys.argv[1]); t = time.time()
    data = rig.raw(program(k, 5))
    for tool, name in ((rig.GCC, "linux"), (rig.WIN, "windows")):
        try:
            u, meta = rig.whole(data, "production", tool)
            print("%s nesting %d, %s: start of %d bytes, frames %s, D %d, sets %d, the tables %d bytes" % (rig.TREE.name, k, name, len(data), meta["frames"], meta["stack"]["D"], meta["set_bound"],
                  24 * (meta["set_bound"] + meta["position_bound"]) + 112 * meta["T"]), end=" ", flush=True)
            exe = rig.link(u, tool)
            print("-> made in %.0f s" % (time.time() - t), end=" ")
            if name == "linux" and "run" in sys.argv:
                t = time.time(); code, out, err, live = rig.run(exe, data); print("exit", code, "lines", out.count(b"\n"), "account", rig.account(live), "%.1f s" % (time.time() - t), end="")
            exe.unlink(); print(flush=True)
        except SystemExit as why:
            print("-> NOT MADE:", " ".join(str(why).split())[-260:], flush=True)
