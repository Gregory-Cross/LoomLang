import sys; sys.path.insert(0, sys.argv[1])
from look import *
A = Path(sys.argv[2]); ck = load(A / "checker.py"); base = json.loads((A / "bases/add.json").read_bytes())
def t(what, defs, entry="d", sel=None):
    d = json.loads(json.dumps(base)); d["program"] = dict(entry=entry, definitions=defs); d["selection"] = sel or [entry, "entry", 1]; raw = a1_emit.written(d)
    try: c = lab.text(raw)
    except Exception as e: print(what, "| the emitter refuses:", e); return
    print(what, "|", look(ck, raw, c, always=True))
D = lambda root, **s: dict(parameters=["p"], root=root, sites=s)
t("definition a.b with site c, definition a with site b.c", {"d": D("r", r=["prim", "add", ["m", "n"]], m=["call", "a", ["i"]], n=["call", "a.b", ["j"]], i=["local", "d.p"], j=["local", "d.p"]),
  "a": dict(parameters=["p"], root="b.c", sites={"b.c": ["literal", "two"]}), "a.b": dict(parameters=["p"], root="c", sites={"c": ["literal", "seventy"]})})
t("the same, one literal and one read", {"d": D("r", r=["prim", "add", ["m", "n"]], m=["call", "a", ["i"]], n=["call", "a.b", ["j"]], i=["local", "d.p"], j=["local", "d.p"]),
  "a": dict(parameters=["p"], root="b.c", sites={"b.c": ["literal", "two"]}), "a.b": dict(parameters=["p"], root="c", sites={"c": ["local", "a.b.p"]})})
t("a let named x.b0 beside an analysis x", {"d": dict(parameters=["p"], root="x", sites={"x": ["case_of", "s", "a", [[0, "x.b0"]], "e"], "s": ["local", "d.p"], "x.b0": ["literal", "two"], "e": ["literal", "one"]})})
t("a site named like the parameter with a dot", {"d": dict(parameters=["p"], root="r", sites={"r": ["let", "p.q", "l"], "p.q": ["local", "d.p"], "l": ["local", "d.r"]})})
t("an empty name of a site", {"d": dict(parameters=["p"], root="", sites={"": ["local", "d.p"]})})
t("a parameter named like the let", {"d": dict(parameters=["p"], root="p", sites={"p": ["let", "a", "b"], "a": ["literal", "two"], "b": ["literal", "one"]})})
t("a control sign, DEL and a quote in a name", {"d": dict(parameters=["p"], root="\x7f'%", sites={"\x7f'%": ["local", "d.p"]})})
t("entry as a site of another definition", {"d": D("m", m=["call", "a", ["i"]], i=["local", "d.p"]), "a": dict(parameters=["p"], root="entry", sites={"entry": ["literal", "two"]})}, sel=["a", "entry", 1])
t("two equal parameters", {"d": D("m", m=["call", "a", ["i", "j"]], i=["local", "d.p"], j=["literal", "one"]), "a": dict(parameters=["p", "p"], root="q", sites={"q": ["literal", "two"]})})
