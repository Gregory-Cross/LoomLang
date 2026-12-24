"""long.py TURNS [two|three]: a loop of TURNS calls in last place between two or three definitions. The compiled program's stream and the evaluator's are
read side by side and compared byte for byte, whole, while both run. Prints the bytes, the times and the most memory that each process had (wait4)."""
import json, os, resource, subprocess, sys, threading, time
import rig

BLOCK = 1 << 20


def start(which, turns):
    less = lambda s, n: {s: ["prim", "sub", [s + "a", s + "b"]], s + "a": ["local", n], s + "b": ["literal", "one"]}
    test = lambda n: {"t": ["prim", "compare", ["ta", "tb"]], "ta": ["local", n], "tb": ["literal", "zero"]}
    if which == "two":                                       # the count changes its place, and so does a pair whose fields change places in g
        defs = {"m": dict(parameters=["p"], root="r", sites={"r": ["call", "f", ["a", "b"]], "a": ["local", "m.p"], "b": ["literal", "pair"]}),
                "f": dict(parameters=["n", "val"], root="r", sites={"r": ["case_of", "t", "order", [[2, "c"]], "e"], **test("f.n"), "c": ["call", "g", ["x", "k"]], "x": ["local", "f.val"], **less("k", "f.n"), "e": ["local", "f.val"]}),
                "g": dict(parameters=["val", "n"], root="r", sites={"r": ["case_of", "t", "order", [[2, "c"]], "e"], **test("g.n"), "c": ["call", "f", ["k", "x"]], "x": ["tuple", ["y", "z"]], "y": ["get", "y1", "y2"], "y1": ["local", "g.val"], "y2": ["literal", "one"], "z": ["get", "z1", "z2"], "z1": ["local", "g.val"], "z2": ["literal", "zero"], **less("k", "g.n"), "e": ["local", "g.val"]})}
    else:                                                    # rules, a let around an analysis, and one value with two owners
        defs = {"m": dict(parameters=["p"], root="r", sites={"r": ["call", "h", ["b", "a", "b2"]], "a": ["local", "m.p"], "b": ["literal", "pair"], "b2": ["literal", "pair"]}),
                "f": dict(parameters=["box", "n"], rules=[dict(patterns=[["con", "box", 1, [["var", "v"]]], ["var", "n"]], body="r"), dict(patterns=[["var", "c"], ["var", "n"]], body="q")],
                          sites={"r": ["case_of", "t", "order", [[2, "c"]], "e"], **test("f.r0.n"), "c": ["call", "g", ["k", "x"]], **less("k", "f.r0.n"), "x": ["local", "f.r0.v"], "e": ["local", "f.r0.v"], "q": ["local", "f.r1.c"]}),
                "g": dict(parameters=["n", "val"], root="l", sites={"l": ["let", "k", "r"], **less("k", "g.n"), "r": ["case_of", "t", "order", [[2, "c"]], "e"], **test("g.n"), "c": ["call", "h", ["x", "w", "x2"]], "x": ["local", "g.val"], "w": ["local", "g.l"], "x2": ["local", "g.val"], "e": ["local", "g.val"]}),
                "h": dict(parameters=["val", "n", "y"], root="r", sites={"r": ["case_of", "t", "order", [[2, "c"]], "e"], **test("h.n"), "c": ["call", "f", ["b", "k"]], "b": ["case", "box", 2, "x"], "x": ["local", "h.y"], **less("k", "h.n"), "e": ["local", "h.val"]})}
        defs["h"]["sites"]["b"] = ["case", "box", 1, "x"]
    zero_two = {"zero": 0, "one": 1, "two": 7, "pair": ["tuple", ["zero", "two"]], "e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "in": turns}
    return dict(admissions={"h": "in"}, batch="R", builtin_pool=["e", "none"], context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile=os.environ.get("PROFILE", "a3b-pair")),
                export="b", program="P", schedule="no-external-interruption", scope="serial-root"), declarations=[["box", 2]], grant=dict(W=10**12, C=10**12), offered=["h"], pool=zero_two,
                program=dict(definitions=defs, entry="m"), selection=["f", "c" if which == "two" else "ta", max(1, turns // 5)], start="long-" + which)


def main():
    turns, whichs = int(sys.argv[1]), sys.argv[2:] or ["two", "three"]
    observer = os.environ.get("OBSERVER", "ordinary")
    for which in whichs:
        data = rig.raw(start(which, turns))
        at = rig.WORK / ("long-%s-%d-%d" % (which, turns, os.getpid()))
        program = rig.image(rig.units(data), at)
        r1, w1 = os.pipe(); r2, w2 = os.pipe()
        env = dict(PATH="/usr/bin", LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE="0" * 32)
        t = time.time()
        a = subprocess.Popen([str(program)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env, pass_fds=(w1, w2))
        big = lambda: resource.setrlimit(resource.RLIMIT_STACK, (resource.RLIM_INFINITY,) * 2)
        b = subprocess.Popen([str(rig.EVAL), "R/long-" + which, observer, "program-stdin", str(len(data))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, preexec_fn=big)
        offer = rig.wire(data, observer)
        for p, x in ((a, offer), (b, data)):
            threading.Thread(target=lambda p=p, x=x: (p.stdin.write(x), p.stdin.close())).start()
        total, same, peaks = 0, True, {}
        while True:
            x = a.stdout.read(BLOCK); y = b.stdout.read(BLOCK)      # each read waits for a whole block or for the end
            same &= x == y
            total += len(x)
            for q in (a, b):                                      # the most that each had so far (Linux's own count; wait4 would count this script's fork too)
                try:
                    peaks[q.pid] = next((int(l.split()[1]) for l in open("/proc/%d/status" % q.pid) if l.startswith("VmHWM")), peaks.get(q.pid))
                except OSError:
                    pass
            if not x and not y or not same:
                break
        if not same:
            a.kill(); b.kill()
        _, sa, ua = os.wait4(a.pid, 0); _, sb, ub = os.wait4(b.pid, 0)
        os.close(w1); os.close(w2); live = json.loads(os.read(r2, 65536) or b"{}")
        print(json.dumps(dict(loop=which, turns=turns, observer=observer, same_bytes=same, bytes=total, exits=[os.waitstatus_to_exitcode(sa), os.waitstatus_to_exitcode(sb)], clean=bool(live) and rig.clean(live),
                              blocks=live.get("blocks_allocated"), compiled_peak_kb=peaks.get(a.pid), evaluator_peak_kb=peaks.get(b.pid), seconds=round(time.time() - t, 1), compiled_cpu=round(ua.ru_utime + ua.ru_stime, 1), evaluator_cpu=round(ub.ru_utime + ub.ru_stime, 1))), flush=True)


main()
