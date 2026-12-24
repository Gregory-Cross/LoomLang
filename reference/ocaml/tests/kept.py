"""Tests of the reference evaluator for what the sealed set of edition 3 and the 13 suites let pass. Windows and Linux.

    python -I -B kept.py EVALUATOR            exit 0 and PASS, or 1 and FAILED with a line for each fault
    python -I -B kept.py EVALUATOR digests    prints the table of kept.json as this evaluator gives it

EVALUATOR is the regular image. Each program names its own answer here, worked out from the rules of the edition; kept.json has the exit, the length and
the SHA-256 of the whole record for both observers. A run's memory is measured too: a loop that takes forty times as long must not need more."""
import concurrent.futures as cf, ctypes, hashlib, json, os, subprocess, sys, threading
from pathlib import Path

OBSERVERS = ("ordinary", "linked-exact")
SHORT, LONG, MORE = 400, 16000, 2500            # turns, and the KB that the longer loop may need more; an evaluator that keeps every tenth payment needs some 3,000 more


def doc(definitions, pool, parameter="k0", declarations=(), grant=(10**9, 10**9), selection=("main", "entry", 1), builtin=(), profile="a3b-pair"):
    return dict(batch="kept", start="K", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile=profile), export="b", program="P",
                schedule="no-external-interruption", scope="serial-root"), pool=dict({"k0": 0, "k1": 1}, **pool), admissions={"h": parameter}, offered=["h"], grant=dict(W=grant[0], C=grant[1]),
                declarations=[list(d) for d in declarations], program=dict(entry="main", definitions=definitions), selection=list(selection), builtin_pool=list(builtin))


def fn(root, sites, *parameters):
    return dict(parameters=list(parameters or ("p",)), root=root, sites=sites)


def lit(name="k1"):
    return ["literal", name]


def shown(values):
    return "\u27e8%s\u27e9" % ",".join(map(str, values))


def every_slot(n, formed):
    """A tuple of n numbers, 100 on, is read at each place, and the answers make a tuple again. The tuple comes from the program or from the input."""
    pool = {"v%d" % j: 100 + j for j in range(n)}; pool.update(("i%d" % j, j) for j in range(2, n)); pool["row"] = ["tuple", ["v%d" % j for j in range(n)]]
    sites = dict(all=["tuple", ["g%d" % j for j in range(n)]])
    for j in range(n):
        sites.update({"g%d" % j: ["get", "t%d" % j, "i%d" % j], "t%d" % j: ["local", "main.r" if formed else "main.p"], "i%d" % j: lit("i%d" % j if j > 1 else "k%d" % j)})
    if formed:
        sites.update({"r": ["let", "made", "all"], "made": ["tuple", ["m%d" % j for j in range(n)]], **{"m%d" % j: lit("v%d" % j) for j in range(n)}})
    return doc(dict(main=fn("r" if formed else "all", sites)), pool, "k0" if formed else "row"), shown(range(100, 100 + n))


def sums(values):
    """x + 1 for each x, as a tuple."""
    sites = dict(all=["tuple", ["s%d" % j for j in range(len(values))]])
    for j in range(len(values)):
        sites.update({"s%d" % j: ["prim", "add", ["a%d" % j, "b%d" % j]], "a%d" % j: lit("v%d" % j), "b%d" % j: lit()})
    return doc(dict(main=fn("all", sites)), {"v%d" % j: x for j, x in enumerate(values)}, grant=(2**62 - 1, 10**27 + 5)), shown(x + 1 for x in values)


def names(sites):
    """Each site has a number of its own. The answer says which site was found under which name."""
    return doc(dict(main=fn("all", dict({s: lit("v%d" % j) for j, s in enumerate(sites)}, all=["tuple", list(sites)]))), {"v%d" % j: 100 + j for j in range(len(sites))}), shown(range(100, 100 + len(sites)))


X, Y = "n014912", "n034610"                     # two names with one Hashtbl.hash
call = lambda name, n=1: fn("r", dict({"r": ["call", name, ["a%d" % j for j in range(n)]]}, **{"a%d" % j: lit() for j in range(n)}))
CHOICE = dict(pool={"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "c2": ["case", "ch", 3, 2, "k0"]}, parameter="c2", declarations=[("ch", 3)], builtin=["e", "none"])


def branches(numbers, other):
    sites = {"r": ["case_of", "s", "ch", [[n, "b%d" % j] for j, n in enumerate(numbers)], "w" if other else None], "s": ["local", "main.p"], **{"b%d" % j: lit("k%d" % (j % 2)) for j in range(len(numbers))}}
    return doc(dict(main=fn("r", dict(sites, w=lit()) if other else sites)), **CHOICE)


def many_sites(n):
    """n nested let, 2n + 1 sites in one definition. The place that is looked up last stands last."""
    sites = {"s%d" % j: ["let", "i%d" % j, "s%d" % (j + 1)] for j in range(n)}; sites.update({"i%d" % j: lit("k0") for j in range(n)}); sites["s%d" % n] = lit()
    return doc(dict(main=fn("s0", sites)), {}), "1"


def shared_out_of_scope():
    """An older start: one written place stands under a let that binds its name, and beside it."""
    d = doc(dict(main=fn("n0", dict(n0=["prim", "divmod", ["n1", "n3"]], n1=["let", "n2", "n3"], n2=lit("one"), n3=["local", "main.n1"]))), {}, "one", grant=(4096, 3), selection=("main", "n0", 1), builtin=["u0", "u1"], profile="b8-pair")
    return dict(d, fixture_key="kept/K@B8", admission_mode="program-choice-roots", pool=dict(one=["natural", 1, "1"], u0=["tuple", []], u1=["case", "option", 2, 0, "u0"]))


def reserved(faults):
    """A reserved tree of pairs whose last entry breaks two rules: `faults` of them in all, in 18 levels."""
    pool = {"bad": ["case", "nowhere", 1, 1, "k0"]}; roots = []
    for j in range(17):
        pool["t%d" % j] = ["tuple", ["t%d" % (j - 1)] * 2] if j else ["tuple", ["bad"]]
        roots += ["t%d" % j] * (faults // 2 >> j & 1)
    return doc(dict(main=fn("r", dict(r=lit()))), pool, builtin=roots)


# name: (document, the answer) or (document, None, words that the refusal must have). The second kind ends with exit 2 and no record.
PROGRAMS = {
    **{"slots-%s-%d" % ("formed" if f else "admitted", n): every_slot(n, f) for n in (1, 2, 6, 7, 8, 9, 40) for f in (True, False)},
    "numbers": sums([x + d for x in (2**29, 2**30, 2**59, 2**60, 2**61, 2**62, 2**63, 2**64, 2**90, 10**9, 10**18, 10**27, 7 * 10**27 + 10**9, 10**45) for d in (-2, -1, 0, 1)]),
    "names-of-one-hash": names([X, Y]), "names-of-one-hash-turned": names([Y, X]),
    "names-alike-at-the-start": names([w + e for w in ("abcdefg", "abcdefgh", "w" * 299) for e in ("1", "2", "12")]),
    "names-in-capitals": names(["Site", "site", "SITE", "\u00e9", "\u00c9"]),
    "names-with-other-letters": names(["a b", " a", "a", "a ", "~", "/", "~1", "\u007f", "\u00e9", "e\u0301", "\u6570", "\U0001d54a", "0", "00"]),
    "many-sites": many_sites(1500),
    # Every line lists the choices as members of one object
    "choices-that-differ-by-capitals": (doc(dict(main=fn("r", dict(r=["case", "A", 1, "s"], s=["case", "a", 0, "t"], t=lit()))), {}, declarations=[("A", 2), ("a", 2)]), "A.1(a.0(1))"),
    # The eleven corners of dot/0378, chosen by its reviewer
    "hash-unknown-definition": (doc({"main": call(Y), X: fn("r", dict(r=["local", X + ".p"]))}, {}), None, "/program/definitions/" + Y),
    "hash-two-definitions": (doc({"main": call(Y), X: fn("r", dict(r=lit("k0"))), Y: fn("r", dict(r=["local", Y + ".p"]))}, {}), "1"),
    "hash-parameters": (doc(dict(main=call("f", 2), f=fn("r", dict(r=["prim", "sub", ["x", "y"]], x=["local", "f." + X], y=["local", "f." + Y]), X, Y)), {}), "0"),
    "names-alike-to-byte-9": (doc(dict(main=fn("r", dict(r=["prim", "sub", ["abcdefgh1", "abcdefgh2"]], abcdefgh1=lit(), abcdefgh2=lit("k0")))), {}), "1"),
    "one-spelling-two-binders": (doc(dict(main=call("f"), f=dict(parameters=["q"], rules=[dict(patterns=[["var", "b0"]], body="r0")], sites=dict(r0=["case_of", "s", "option", [[0, "x"], [1, "y"]], None], s=lit("none"),
                                 x=["local", "f.r0.b0"], y=lit("k0")))), **CHOICE), None, "/program/definitions/f/sites/x/1"),
    "scope-ends-before-the-next-let": (doc(dict(main=fn("r", dict(r=["tuple", ["l", "m"]], l=["let", "i", "b"], i=lit(), b=["local", "main.l"], m=["let", "j", "c"], j=lit(), c=["local", "main.l"]))), {}), None, "/program/definitions/main/sites/c/1"),
    "repeated-parameters-pqp": (doc(dict(main=call("f", 3), f=fn("r", dict(r=lit()), "p", "q", "p")), {}), None, "/program/definitions/f/parameters/2"),
    "branches-022-with-else": (branches([0, 2, 2], True), "duplicate-branch-number"),
    "branches-01010": (branches([0, 1, 0, 1, 0], False), None, "4 pre-entry faults"),   # three numbers again, and case 2 has no branch
    "place-out-of-scope": (shared_out_of_scope(), None, "/program/definitions/main/sites/n3/1\n"),    # and nothing about the profile, which is known
    "two-faults-definition-and-site": (doc(dict(main=fn("r", dict(r=["tuple", ["m", "n"]], m=["call", "gone", []], n=["length", "gone"]))), {}), None, "/program/definitions/gone"),
    # A name that isn't there must not be read as another site
    "a-site-that-is-missing": (doc(dict(main=fn("r", dict(r=["length", "gone"], s=lit()))), {}), None, "unknown site main.gone at /program/definitions/main/sites/gone\n"),
    # The same with a name that comes after both, so that the nearest name before it is one too
    "a-site-that-is-missing-and-comes-last": (doc(dict(main=fn("r", dict(r=["length", "zone"], s=lit()))), {}), None, "unknown site main.zone at /program/definitions/main/sites/zone\n"),
    # The place that a message names is a pointer into the file: ~ is written ~0, and / is ~1
    "place-with-both-escapes": (doc({"main": call("a~/b~1"), "a~/b~1": fn("~/", {"~/": ["length", "/~"]})}, {}), None, "/program/definitions/a~0~1b~01/sites/~1~0"),
    "reserved-faults-100000": (reserved(100000), None, "100000 pre-entry faults"),
    "reserved-faults-100002": (reserved(100002), None, "100000"),
    # What a message says
    "reserved-faults-100002-in-words": (reserved(100002), None, "the reserved roots have more than 100000 faults"),
    "a-slip-in-the-profile": (doc(dict(main=fn("r", dict(r=["prim", "add", ["a", "b"]], a=lit(), b=lit()))), {}, profile="a3b-pari"), None, 'the profile "a3b-pari" is unknown'),
    "no-slip-in-the-profile": (doc(dict(main=fn("r", dict(r=["prim", "times", ["a", "b"]], a=lit(), b=lit()))), {}), None, "program: unknown E3 primitive at /program/definitions/main/sites/r/1\n"),
    "a-long-name": (doc({"main": call("n" * 300000), "n" * 300000: fn("r", dict(r=lit()))}, {}), "1"),
}
# A run's name of the older starts can have any letter, and stands in each of their lines.
OLDER = ["ordinary", hashlib.sha256((Path(__file__).resolve().parents[1] / "add-descriptor.json").read_bytes()).hexdigest(), "1" * 64, "1" * 64, "obtained", "0", "32", "3", "normal", "add.site", "add.site", "Add", "5", "3", "none"]
LETTERS = ['"', "\\", "\\\\", 'a"b\\c', '""x', "".join(map(chr, range(1, 32))), "\x1fa", "a\x7fb", "x\x01y\x02"]


def ask(evaluator, d, observer):
    raw = json.dumps(d, ensure_ascii=False).encode("utf-8")
    p = subprocess.run([evaluator, d.get("fixture_key", d["batch"] + "/" + d["start"]), observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace").replace("\r\n", "\n")


def answer(record):
    """The value as the last line writes it, or what kind of report it is."""
    last = json.loads(record.splitlines()[-1])
    if last["kind"] == "pre-entry":
        return last["report"]["detail"]
    end = last["projection"]
    return str(end["result"]) if "result" in end else "no value: %s" % sorted(end)


def loop(turns):
    walk = fn("look", {"look": ["case_of", "test", "order", [[1, "done"]], "again"], "test": ["prim", "compare", ["i1", "z"]], "i1": ["local", "walk.i"], "z": lit("k0"), "done": ["local", "walk.s"],
                       "again": ["call", "walk", ["less", "more"]], "less": ["prim", "sub", ["i2", "o"]], "i2": ["local", "walk.i"], "o": lit(), "more": ["prim", "add", ["s1", "i3"]],
                       "s1": ["local", "walk.s"], "i3": ["local", "walk.i"]}, "i", "s")
    return doc(dict(main=fn("r", dict(r=["call", "walk", ["x", "z"]], x=["local", "main.p"], z=lit("k0"))), walk=walk), dict(n=turns), "n")


def most_memory(p):
    """KB, the most that the process has held so far."""
    if os.name != "nt":
        with open("/proc/%d/status" % p.pid) as f:
            return next((int(l.split()[1]) for l in f if l.startswith("VmHWM")), 0)

    class Counters(ctypes.Structure):
        _fields_ = [("cb", ctypes.c_ulong), ("faults", ctypes.c_ulong), *((n, ctypes.c_size_t) for n in ("peak", "now", "a", "b", "c", "d", "pagefile", "peak_pagefile"))]
    c = Counters(); c.cb = ctypes.sizeof(c); read = ctypes.WinDLL("kernel32").K32GetProcessMemoryInfo
    read.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong]
    if not read(int(p._handle), ctypes.byref(c), c.cb):
        raise OSError("the memory of the evaluator can't be read")
    return c.peak // 1024


def memory(evaluator, turns):
    """KB, exit, bytes of the record, its last line. Measured while the evaluator waits for us to take its record."""
    raw = json.dumps(loop(turns)).encode()
    p = subprocess.Popen([evaluator, "kept/K", "ordinary", "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    threading.Thread(target=lambda: (p.stdin.write(raw), p.stdin.close()), daemon=True).start()
    most, size, tail = 0, 0, b""
    while piece := p.stdout.read(1 << 16):
        size += len(piece); tail = (tail + piece)[-4000:]
        try:
            most = max(most, most_memory(p))
        except FileNotFoundError:               # it has ended since
            pass
    return most, p.wait(), size, tail.splitlines()[-1]


def main(evaluator, mode):
    evaluator, bad = str(Path(evaluator).resolve()), []
    with cf.ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        got = dict(zip([(n, o) for n in PROGRAMS for o in OBSERVERS], pool.map(lambda x: ask(evaluator, PROGRAMS[x[0]][0], x[1]), [(n, o) for n in PROGRAMS for o in OBSERVERS])))
    table = {n: {o: [got[n, o][0], len(got[n, o][1]), hashlib.sha256(got[n, o][1]).hexdigest()] for o in OBSERVERS} for n in PROGRAMS if PROGRAMS[n][1] is not None}
    if mode == "digests":
        print(json.dumps(table, indent=1)); return 0
    stored = json.loads(Path(__file__).with_name("kept.json").read_bytes())
    if set(stored) != set(table):
        bad.append("kept.json has other programs: %s" % sorted(set(stored) ^ set(table)))
    for (name, observer), (code, record, said) in got.items():
        where = "%s %s: " % (name, observer); want = PROGRAMS[name][1]
        if want is None:
            if code != 2 or record or PROGRAMS[name][2] not in said:
                bad.append(where + "exit %d, %d bytes of record, %r" % (code, len(record), said[-300:]))
        elif code or said:
            bad.append(where + "exit %d, %r" % (code, said[-300:]))
        elif answer(record) != want:
            bad.append(where + "%s, not %s" % (answer(record)[:200], want[:200]))
        elif table[name][observer] != stored.get(name, {}).get(observer):
            bad.append(where + "another record, %d bytes" % len(record))
    plain = subprocess.run([evaluator, "plain", *OLDER], capture_output=True, timeout=60).stdout
    escaped = lambda s: "".join("\\" + c if c in '"\\' else "\\u%04x" % ord(c) if c < " " else c for c in s).encode()
    for s in LETTERS:
        p = subprocess.run([evaluator, s, *OLDER], capture_output=True, timeout=60)
        if p.returncode or b'"run":"plain/' not in plain or p.stdout != plain.replace(b'"run":"plain/', b'"run":"' + escaped(s) + b"/"):
            bad.append("the run named %r writes its name in another way" % s)
    runs = [memory(evaluator, n) for n in (SHORT, LONG)]
    for n, (most, code, size, last) in zip((SHORT, LONG), runs):
        if code or json.loads(last)["projection"].get("result") != n * (n + 1) // 2 or not most:
            bad.append("loop of %d turns: exit %d, %d KB, %r" % (n, code, most, last[-200:]))
    if runs[1][2] < 36 * runs[0][2] or runs[1][0] - runs[0][0] > MORE:
        bad.append("a loop of %d turns needs %d KB and one of %d needs %d KB; %d more are allowed" % (SHORT, runs[0][0], LONG, runs[1][0], MORE))
    for line in bad:
        print("FAILED", line)
    print("%d programs, %d names of older runs, memory %d and %d KB" % (len(PROGRAMS), len(LETTERS), runs[0][0], runs[1][0]))
    print("FAILED" if bad else "PASS")
    return int(bool(bad))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or sys.argv[2:] not in ([], ["digests"]):
        raise SystemExit(__doc__)
    getattr(sys, "set_int_max_str_digits", int)(0)
    getattr(sys.stdout, "reconfigure", int)(errors="backslashreplace")
    raise SystemExit(main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else ""))
