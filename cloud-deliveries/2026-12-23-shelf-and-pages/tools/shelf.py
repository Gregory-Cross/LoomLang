"""Writes examples/14-changing-table into TREE and renews the digests. Expected answers are worked out here; prices are those of the second evaluator."""
import hashlib, json, pathlib, re, sys, importlib.util as u
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import table
T = pathlib.Path(sys.argv[1]); rust = sys.argv[2]; ex = T/"examples"; d = ex/"14-changing-table"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def layout(t):       # one line for each site
    J = lambda x: json.dumps(x, ensure_ascii=False); L = ["{", ' "declarations": ' + J(t["declarations"]) + ",", ' "builtin_pool": [],', ' "pool": {']
    L += [",\n".join(f"  {J(k)}: {J(v)}" for k, v in t["pool"].items()), " },", ' "program": {"entry": "main", "definitions": {']
    ds = []
    for n, x in t["program"]["definitions"].items():
        top = f'   "parameters": {J(x["parameters"])},\n' + (f'   "root": {J(x["root"])},\n' if "root" in x else '   "rules": [\n' + ",\n".join("    " + J(r) for r in x["rules"]) + "\n   ],\n")
        ds.append(f"  {J(n)}: {{\n{top}   \"sites\": {{\n" + ",\n".join(f"    {J(k)}: {J(v)}" for k, v in x["sites"].items()) + "\n   }\n  }")
    return "\n".join(L) + "\n" + ",\n".join(ds) + "\n }}\n}\n"
prog = table.program(4); (d/"program.json").write_text(layout(prog)); assert json.loads((d/"program.json").read_text()) == prog
spec = u.spec_from_file_location("shelfrun", ex/"run.py"); run = u.module_from_spec(spec); spec.loader.exec_module(run)
ans = []
for k in (1, 2):
    f = d/f"input-{k}.json"; x = json.loads(f.read_text()); n, ws, qs = x["data"]; t = [0] * n
    for p, v in ws: t[p] = v
    doc, b, _ = run.make_start(prog, "table", x); r = table.rust(rust, doc); assert r["result"] == sum(t[q] for q in qs), r
    ans.append({"input": f.name, "ending": {"result": r["result"]}, "paid": [r["paid"]["work"], r["paid"]["construction"]], "sha256": sha(f)}); print(ans[-1])
(d/"answers.json").write_text(json.dumps(ans, indent=1) + "\n"); cat = json.loads((ex/"catalogue.json").read_text())
cat = [c for c in cat if c["name"] != d.name] + [{"name": d.name, "kind": "table", "program_sha256": sha(d/"program.json"), "answers_sha256": sha(d/"answers.json")}]
(ex/"catalogue.json").write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n")
s = (ex/"run.py").read_text(); (ex/"run.py").write_text(re.sub(r"CAT_SHA = '\w+'", f"CAT_SHA = '{sha(ex/'catalogue.json')}'", s))
