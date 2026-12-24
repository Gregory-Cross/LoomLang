"""long.py KIND TURNS [compare]: memory of a compiled program for KIND = two, five (definitions that call each other in last place) or machine (three states that
read a tuple of TURNS letters). The stream goes to a counter, or with `compare` beside the evaluator's, block by block. Prints bytes, SHA-256 and the most memory."""
import hashlib, json, os, resource, subprocess, sys, threading, time
import lab


def ring(k, turns):
    names = ["s%d" % i for i in range(k)]
    out = {"m": dict(parameters=["p"], root="r", sites={"r": ["call", "s0", ["a", "b"]], "a": ["local", "m.p"], "b": ["literal", "duo"]})}
    for i, f in enumerate(names):
        ps = ["n", "v"] + ["w%d" % j for j in range(i % 3)]
        g = names[(i + 1) % k]
        args = ["k", "t", *["x%d" % j for j in range((i + 1) % k % 3)]]
        out[f] = dict(parameters=ps, root="r", sites={"r": ["case_of", "q", "order", [[2, "c"]], "e"], "q": ["prim", "compare", ["qa", "qb"]], "qa": ["local", f + ".n"], "qb": ["literal", "zero"], "e": ["local", f + ".v"],
            "c": ["call", g, args], "k": ["prim", "sub", ["ka", "kb"]], "ka": ["local", f + ".n"], "kb": ["literal", "one"],
            "t": ["tuple", ["t1", "t2"]], "t1": ["get", "ta", "tb"], "ta": ["local", f + ".v"], "tb": ["literal", "one"], "t2": ["get", "tc", "td"], "tc": ["local", f + ".v"], "td": ["literal", "zero"],
            **{x: ["local", f + ".v"] for x in args[2:]}})
    return lab.start(out, "m", turns, pool=dict(two=2, duo=["tuple", ["zero", "two"]]), name="ring%d" % k)


def machine(turns):
    """Is the number of ones divisible by three? One definition for each remainder. The word is a tuple of at most 50,000 letters (a build takes 100,000
    entries of the input), read round and round until TURNS letters are read."""
    size = min(turns, 50000)
    out = {"m": dict(parameters=["w"], root="r", sites={"r": ["call", "r0", ["a", "i"]], "a": ["local", "m.w"], "i": ["literal", "zero"]})}
    for s in range(3):
        f = "r%d" % s
        go = lambda to, x: {x: ["call", "r%d" % to, [x + "w", x + "i"]], x + "w": ["local", f + ".w"], x + "i": ["prim", "add", [x + "a", x + "b"]], x + "a": ["local", f + ".i"], x + "b": ["literal", "one"]}
        out[f] = dict(parameters=["w", "i"], root="r", sites={"r": ["case_of", "t", "order", [[0, "read"]], "end"], "t": ["prim", "compare", ["ti", "tl"]], "ti": ["local", f + ".i"], "tl": ["literal", "all"],
            "end": ["literal", "yes" if s == 0 else "no"], "read": ["case_of", "q", "order", [[0, "zero"]], "one"], "q": ["prim", "compare", ["ql", "qo"]], "qo": ["literal", "one"], "ql": ["get", "qw", "qi"],
            "qw": ["local", f + ".w"], "qi": ["get", "qd", "qr"], "qr": ["literal", "one"], "qd": ["prim", "divmod", ["qj", "qm"]], "qj": ["local", f + ".i"], "qm": ["length", "qn"], "qn": ["local", f + ".w"], **go(s, "zero"), **go((s + 1) % 3, "one")})
    doc = lab.start(out, "m", 7, pool=dict(yes=["case", "truth", 2, 1, "e"], no=["case", "truth", 2, 0, "e"]), name="machine")
    doc["pool"].pop("in"); doc["pool"]["word"] = ["tuple", ["one" if (i * i + i // 7) % 5 < 2 else "zero" for i in range(size)]]; doc["admissions"]["h"] = "word"; doc["pool"]["all"] = turns
    return doc


if __name__ == "__main__":
    kind, turns, beside = sys.argv[1], int(sys.argv[2]), "compare" in sys.argv[3:]
    raw = lab.data_of(machine(turns) if kind == "machine" else ring(dict(two=2, five=5)[kind], turns))
    at = lab.image(lab.texts(raw), lab.WORK / ("long-%s-%d" % (kind, turns)))
    offer = lab.a1_emit.prepare(raw, "ordinary")[1]
    r1, w1 = os.pipe(); r2, w2 = os.pipe(); t = time.time()
    a = subprocess.Popen([str(at)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE="0" * 32), pass_fds=(w1, w2))
    os.close(w1); os.close(w2)
    ps = [(a, offer)]
    if beside:
        b = subprocess.Popen([os.environ["EVAL"], "LP/" + json.loads(raw)["start"], "ordinary", "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_STACK, (resource.RLIM_INFINITY,) * 2))
        ps.append((b, raw))
    for p, x in ps:
        threading.Thread(target=lambda p=p, x=x: (p.stdin.write(x), p.stdin.close())).start()
    peaks, h, n, same, tail = {}, hashlib.sha256(), 0, True, b""
    def peak(p):
        try:
            peaks[p.pid] = next((int(l.split()[1]) for l in open("/proc/%d/status" % p.pid) if l.startswith("VmHWM")), peaks.get(p.pid))
        except OSError:
            pass
    while True:
        x = a.stdout.read(1 << 20); h.update(x); n += len(x); peak(a); tail = (tail + x)[-300:]
        if beside:
            y = b.stdout.read(1 << 20); peak(b); same &= x == y
        if not x:
            break
    a.wait(); live = json.loads(os.read(r2, 1 << 16) or b"null")
    row = dict(kind=kind, turns=turns, exit=a.returncode, bytes=n, sha256=h.hexdigest(), balanced=lab.balanced(live), compiled_peak_kb=peaks[a.pid], seconds=round(time.time() - t, 1), end=tail[-160:].decode())
    if beside:
        b.wait(); row.update(evaluator_exit=b.returncode, same_as_evaluator=same, evaluator_peak_kb=peaks[b.pid])
    at.unlink(); print(json.dumps(row), flush=True)
