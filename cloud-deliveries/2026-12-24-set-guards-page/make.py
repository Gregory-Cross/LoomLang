#!/usr/bin/env python3
"""Writes e4_gaps.json from gaps.py: python3 make.py OUTPUT. The streams are those of ev.py, which hand.py has held against the answers by hand and against the reference evaluator."""
import base64, hashlib, json, lzma, sys
import ev, gaps, mis
S = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()
OBS = ("ordinary", "linked-exact"); planted = {m[0]: m[1] for m in mis.M}; COMPILED = {
    "price-above-128-digits": [["incomplete", "loom limit: quote capacity at d.r visit 1\nm1 child: quote capacity"]],
    "unmatched-in-a-subject": [["no image", "a definition by rules that may not match not supported yet"]]}
rows, records = [], []
for name, for_, why, d, hand in gaps.ROWS:
    text = json.dumps(d, ensure_ascii=False, separators=(",", ":")); row = dict(name=name, why=why, planted=[planted[k] for k in for_.split()], document=text)
    for o in OBS:
        c, t = ev.record(text.encode("utf-8") + b"\n", o); t = t if c == 0 else ""; row[o] = [c, S(t)]
        if t: records.append([name, o, t])
    row["hand"] = dict(end=hand[1], left=hand[2]) if hand[0] == 0 else "refused"
    if name in COMPILED: row["compiled"] = COMPILED[name]
    rows.append(row)
def run(sites, root, pool, grant, stop, more=()):
    d = gaps.start("storage", sites, root, None, pool, *grant, more, stop); d["batch"] = "ENDS"; d["context"].update(admission="A0", admission_map="M0", build="B0"); d["admissions"] = dict(h0="x"); d["offered"] = ["h0"]; d["selection"] = ["d", "entry", 1]
    d["program"]["definitions"]["d"]["parameters"] = ["x"]; return d
def stream(d, o, cause=None):
    """with a cause: the program's own stop, which is the ordered one without the order in the lines and without a route"""
    c, t = ev.record(json.dumps(d, ensure_ascii=False).encode(), o); assert c == 0, t
    if cause: t = t.replace('"schedule":' + ev.dump(d["context"]["schedule"]), '"schedule":"no-external-interruption"').replace('"result_source":"unreached","route":"natural-add"', '"result_source":"unreached","route":"unreached"')
    return t
limits = {}
f = dict(parameters=["q"], rules=[dict(patterns=[["var", "v"]], body="r")], sites=dict(r=["case_of", "c", "option", [], "k"], c=["call", "f", ["w"]], w=["local", "f.r0.v"], k=["local", "f.r0.v"]))
d = run(dict(n=["call", "f", ["u"]], u=["local", "d.x"]), "n", dict(x=5), (2 ** 80, 2 ** 80), (["f", "c", 63], "hold"), dict(f=f))
d["start"] = "rules-in-a-subject"; d["context"]["program"] = "P-rules-in-a-subject"; d["context"]["schedule"]["cause"] = "stack guard"
limits["calls"] = {o: (lambda t: [t.count("\n"), S(t)])(stream(d, o, 1)) for o in OBS}
for op in ("add", "mul"):
    make = lambda stop: run(dict(n=["prim", op, ["a", "b"]], a=["local", "d.x"], b=["literal", "y"]), "n", dict(x=2 ** 64 + 5, y=2 ** 33 + 1), (10 ** 6, 10 ** 6), stop)
    limits[op + "-ordered"] = {o: S(stream(make((["d", "n", 1], "hold")), o)) for o in OBS}
    if op == "add":
        limits[op] = {o: S(stream(make(None), o)) for o in OBS}; d = make((["d", "n", 1], "hold")); d["context"]["schedule"]["cause"] = "memory guard"; limits["add-own"] = {o: S(stream(d, o, 1)) for o in OBS}
out = dict(rows=rows, limits=limits, records=base64.b64encode(lzma.compress(json.dumps(records, ensure_ascii=False).encode(), preset=9)).decode())
with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f_:
    f_.write('{"rows":[\n' + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + '\n],"limits":' + json.dumps(limits, separators=(",", ":")) + ',\n"records":' + json.dumps(out["records"]) + "}\n")
