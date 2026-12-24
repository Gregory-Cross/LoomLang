"""python3 -I -B judge.py LIMITS.py : the judgement of limits.py (fault, at_real, main) on a stand-in for the two evaluators, no OCaml.
The stand-in gives each start (case, n) a record, or the refusal of the source, from a number for each case. A fault changes the stand-in of BUILD, of the copy, or both."""
import contextlib, io, runpy, sys, tempfile, pathlib
def play(small=None, real=None):
    L = runpy.run_path(sys.argv[1]); C = L["CASES"]; g = L["main"].__globals__
    REAL = {n: int(L["CUTS"][k][2]) for n, k in L["REAL"].items()}
    bound = {"places on b8-pair": 100000, "entries on b8-pair": 100000, "contexts of argument forms": 100000, "events of the least completion": 4004, "visits of an admission": 200000, **REAL}
    words = {"bytes of input": "a start of more than %d bytes", "open containers": "nesting bound reached", "places on b8-pair": "occurrence walk bound at /p/a%d\n",
             "contexts of argument forms": "bound of %d context evaluations", "visits of an admission": "CAPPED occurrence walk", "nodes above one of an admission": "CAPPED occurrence walk"}
    def base(which, name, n, o):
        k = C[name][0] if which == "small" else bound[name]
        if name.startswith("events"):
            return (0, b"entry %d\n" % n + (b'"event_bound":%d,"status":"CAPPED"\nend' % k if n > k else b"x\nend"), "")
        if n > k: w = words.get(name, "bound of %d entries"); return 2, b"", w % k if "%" in w else w
        return (2, b"", "%d pre-entry faults" % n) if name.startswith("faults") else (0, b"record %d %s" % (n, o.encode()), "")
    change = dict(small=small, real=real)
    def ask(which, d, o):
        r = base(which, *d, o); f = change[which]; return f(d[0], d[1], o, r, lambda n: base(which, d[0], n, o)) if f else r
    for name, (k, _, w) in list(C.items()): C[name] = (k, (lambda nm: lambda n: (nm, n))(name), w)
    g["ask"] = ask; g["copy"] = lambda b, f: "small"
    main = L["main"]; t = tempfile.mkdtemp(); b = pathlib.Path(t, "b"); b.mkdir(); (b / "evaluator").write_text("")
    class R(type(b)): pass
    keep = g["next"] if "next" in g else None; g["next"] = lambda *_: "real"
    s = io.StringIO()
    with contextlib.redirect_stdout(s): code = main(b, pathlib.Path(t, "n"))
    out = s.getvalue().splitlines(); f = [x for x in out if x.startswith("FAILED ")]
    return code, len(f), f[0][:110] if f else out[-2]
later = lambda name: lambda nm, n, o, r, at: at(n - 1) if nm == name and n > 1 else r          # one more is taken
def second(name, k): return lambda nm, n, o, r, at: (2, b"", "bound of %d entries" % k) if nm == name and n > k else r
FAULTS = [
    ("untouched", None, None),
    ("1 the copy takes one place more on b8-pair", later("places on b8-pair"), None),
    ("2 the copy names the place before the one refused", lambda nm, n, o, r, at: (2, b"", "occurrence walk bound at /p/a23\n") if nm.startswith("places") and r[0] else r, None),
    ("3 the evaluator of BUILD takes one byte more", None, later("bytes of input")),
    ("4 the evaluator of BUILD refuses at 100,000 with a number of its own, 99,999", None, second("reserved values", 99999)),
    ("5 linked-exact writes something else in the copy, at the number", lambda nm, n, o, r, at: (0, r[1] + b"!", "") if o != "ordinary" and r[0] == 0 and r[1] else r, None),
    ("6 the evaluator of BUILD ends with exit 0 and no record at the real number", None, lambda nm, n, o, r, at: (0, b"", "") if nm == "open containers" and n == 64 else r),
    ("7 neither evaluator writes a record, linked-exact, but on refusals and on events", *[lambda nm, n, o, r, at: (0, b"", "") if o != "ordinary" and r[0] == 0 and not nm.startswith("events") else r] * 2),
    ("8 a second limit of 50,000 on the entries of b8-pair (known, told by the file)", None, second("entries on b8-pair", 50000)),
]
for what, s, r in FAULTS:
    code, k, first = play(s, r); print("%-6s [%d] %s | %s" % ("SEEN" if code else "GREEN", k, what, first))
