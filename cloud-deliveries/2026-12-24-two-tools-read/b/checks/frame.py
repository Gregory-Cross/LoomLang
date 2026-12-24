import sys, subprocess, re; sys.path.insert(0, sys.argv[1])
from look import *
A = Path(sys.argv[2]); ck = load(A / "checker.py"); base = json.loads((A / "bases/add.json").read_bytes())
for k in (40, 78, 82, 83):
    d = json.loads(json.dumps(base)); s = {"i%d" % j: ["literal", "one"] for j in range(k)}
    d["program"]["definitions"] = {"d": dict(parameters=["p"], root="m", sites={"m": ["call", "f", list(s)], **s}),
      "f": dict(parameters=["q%d" % j for j in range(k)], root="r", sites={"r": ["case_of", "l", "a", [], "e"], "l": ["literal", "x"], "e": ["call", "g", ["y%d" % j for j in range(k)]], **{"y%d" % j: ["local", "f.q%d" % j] for j in range(k)}}),
      "g": dict(parameters=["q%d" % j for j in range(k)], root="r", sites={"r": ["local", "g.q0"]})}
    raw = a1_emit.written(d); t = lab.text(raw); F = [int(x) for x in re.findall(rb"cell frame\[(\d+)\]", t)]
    r = look(ck, raw, t, ("ordinary",)); u, sh = lab.units(raw); w = Path(os.environ["LOOM_WORK"]) / ("fr%d" % k); w.mkdir(exist_ok=True)
    for n, b in sh.items(): (w / n).write_bytes(b)
    (w / "program.c").write_bytes(u + t); subprocess.run(["gcc", "-std=c11", "-O1", "-fno-inline", "-fstack-usage", "-w", "-I", w, "-I", os.environ["LOOM_TOOLS"] + "/shim", "-c", "program.c"], cwd=w, check=True)
    print(k, "arguments; frames", F, "; stack", [x.split("\t")[1] for x in next(w.glob("*.su")).read_text().splitlines() if "definition" in x or "root" in x], r["ordinary"][0], r["ordinary"][1][:80])
