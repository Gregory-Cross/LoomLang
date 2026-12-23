"""python3 -B faults.py SCRATCH : planted faults, each must be noticed."""
import json, re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; S = Path(sys.argv[1])
sys.path[:0] = [str(HERE.parent / "shared"), str(HERE), str(S / "new/compiler/m2/machine"), str(S / "new/compiler/m2")]
import a1_bundle, build, frames, panel, ref
INC = HERE.parent / "shared/include"; j = panel.chain(5); raw = panel.raw(j); d = S / "faults"; d.mkdir(exist_ok=True); units, _ = a1_bundle.bundle(raw, "production", None, 0)
[(d / n).write_bytes(b) for n, b in units.items()]; graph = a1_bundle.generated(raw)
def judge(su, own): return "agrees" if set(su) == set(own) == set(graph) and all(su[f] == own[f][1] for f in su) else "NOTICED"
def B(su):
    try: return a1_bundle.finish(raw, "production", None, su, 0)[1]["B"]
    except ValueError as e: return "refused: %s" % e
for conf in ("gcc-14 plain", "mingw gcc-13"):
    su, own, bad = frames.compile(d, conf, INC); assert not bad; print(conf, "no fault:", judge(su, own), "| B", B(su), "| B from code", B({f: own[f][1] for f in own}))
    low = dict(su, definition_3=su["definition_3"] - 16); print(conf, "definition_3 understated by 16:", judge(low, own), "| B", B(low), "(finish itself takes it)")
    gone = {f: v for f, v in su.items() if f != "definition_4"}; print(conf, "definition_4 left out:", judge(gone, own), "|", B(gone))
g, fl = frames.CONFIGS["gcc-14 plain"]  # an instruction that .su doesn't know: one push before a call in the middle of definition_2, taken back after it
subprocess.run([g, *fl, "-isystem", str(INC), "-I", ".", "-S", "program.c", "-o", "p.s"], cwd=d, check=True); t = (d / "p.s").read_text(); a = t.index("\ndefinition_2:"); k = t.index("call\ta1_step", a); e = t.index("\n", k)
(d / "p.s").write_text(t[:k] + "pushq\t%rax\n\t" + t[k:e] + "\n\taddq\t$8, %rsp" + t[e:]); subprocess.run([g, "-c", "p.s", "-o", "p.o"], cwd=d, check=True)
subprocess.run(["ld", "--unresolved-symbols=ignore-all", "-e", "a1_root", "-o", "p.x", "p.o"], cwd=d, check=True, capture_output=True)
su, _, _ = frames.compile(d, "gcc-14 plain", INC); own = frames.own("objdump", d / "p.x", su); print("a push in definition_2 that .su does not know:", judge(su, own), "|", su["definition_2"], own["definition_2"][1])
rows = [json.loads(l) for l in open(S / "runs.jsonl")]; r = [x for x in rows if x["generated"] and x["config"] == "gcc-14 plain" and x["generated"] == x["B"]]
print("depth reached against B - 16:", sum(x["generated"] > x["B"] - 16 for x in r), "of", len(r), "runs NOTICED")
shutil.rmtree(S / "fs", ignore_errors=True); shop = build.Shop(S / "fs", g, fl); u = shop.units(panel.flat(10, 9)); w = build.wire(panel.flat(10, 9), "ordinary"); want = ref.run(sys.argv[2], panel.flat(10, 9))[1]
print("stdout, no fault:", build.child(shop.link(u, "ok"), w)[1] == want); u["program.c"] = re.sub(rb"if\(b==9\)", b"if(b==8)", u["program.c"]).replace(b"else if(b==8) {", b"else if(b==9) {", 1)
print("stdout, two branches exchanged:", "agrees" if build.child(shop.link(u, "bad"), w)[1] == want else "NOTICED")
# a call with nine arguments pushes some of them in the middle of the function (Linux ABI): what gcc's report says then, against the code
(d / "program.c").write_text("int many(int,int,int,int,int,int,int,int,int);\nint root(int a) { return many(a,1,2,3,4,5,6,7,8)+1; }\nint a1_root(int a) { return root(a); }\n")
for conf in ("gcc-14 plain", "gcc-13 -O2 plain", "mingw gcc-13"):
    g, fl = frames.CONFIGS[conf]; win = g == frames.WIN; subprocess.run([g, *fl, "-Wno-error", "-w", "-fstack-usage", "-c", "program.c", "-o", "n.o"], cwd=d, check=True)
    if not win: subprocess.run(["ld", "--unresolved-symbols=ignore-all", "-e", "a1_root", "-o", "n.x", "n.o"], cwd=d, check=True, capture_output=True)
    print("nine arguments,", conf, "| .su", next(l for l in (d / "n.su").read_text().splitlines() if ":root\t" in l).split("\t")[1:], "| code", frames.own("x86_64-w64-mingw32-objdump" if win else "objdump", d / ("n.o" if win else "n.x"), ["root"])["root"][1])
t = units["program.c"].decode(); print("most arguments in a generated call of a1_* or definition_*:", max(m.count(",") + 1 for m in re.findall(r"(?:a1_\w+|definition_\d+)\(([^()]*)\)\) (?:goto|return)", t)))
