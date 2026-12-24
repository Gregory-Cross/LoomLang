"""The peak of the shelf under other answers to the owner's questions. usage: python3 other_rules.py MODELS SHELF
A = the draft. calls = an open call counts 1 and its places nothing. last = a last call of another definition lets
the caller go, as a call of itself does. unread = a name nobody reads keeps nothing. These come from text changes
of alive.py, as in plant.py; the drafts have no such model."""
import io, contextlib, json, pathlib, runpy, sys
here = pathlib.Path(__file__).resolve().parent
argv = sys.argv[:]; models, shelf = argv[1], pathlib.Path(argv[2])
src = (pathlib.Path(models) / "alive.py").read_text(encoding="utf-8")
text = (here / "plant.py").read_text(encoding="utf-8"); cut = text.index("P = ["); end = text.index("\ndef model(")
space = {}; exec(text[text.index("WC = "):end], space)
changes = {p[0]: p[2] for p in space["P"]}
changes["calls"] = [("sum(1 + len(places) for places in self.calls[:-1])", "len(self.calls) - 1"), ("g=0 if jump else 1 + depth", "g=0 if jump else 1")]
def model(name):
    t = src
    for old, new in changes.get(name, []): assert t.count(old) == 1; t = t.replace(old, new)
    s = {"__name__": "m"}; exec(compile(t, "alive.py", "exec"), s); return s["Run"]
R = {k: model(k) for k in ("A", "calls", "other*", "unread")}
tool = runpy.run_path(str(shelf / "run.py")); kind = {r["name"]: r["kind"] for r in json.loads((shelf / "catalogue.json").read_text())}
print(f"{'program':<27}{'input':<8}" + "".join(f"{k:>8}" for k in ("A", "calls", "last", "unread")))
for f in sorted(kind):
    for i in (1, 2):
        t = json.loads((shelf / f / "program.json").read_text(encoding="utf-8")); d = json.loads((shelf / f / f"input-{i}.json").read_text(encoding="utf-8"))["data"]
        doc = tool["make_start"](t, kind[f], dict(data=d, grant=dict(W=9_999_999, C=9_999_999)), "a4-pair")[0]
        z = {k: r(doc, None, 10**12, 10**12).run() for k, r in R.items()}
        assert len({json.dumps([q.end, q.paid]) for q in z.values()}) == 1      # same answer and price under all four
        print(f"{f:<27}{i:<8}" + "".join(f"{q.largest:>8}" for q in z.values()))
