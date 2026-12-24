"""Build one image of the reference with every fault behind LOOM_FAULT=n. usage: mkfault.py BUILD OUT"""
import json, os, pathlib, shutil, subprocess, sys
src, out = map(pathlib.Path, sys.argv[1:]); S = src.parent
out.mkdir()
for n in src.iterdir():
    if n.suffix in (".ml", ".mli"): shutil.copy(n, out)
(out/"fault.ml").write_text('let which = match Sys.getenv_opt "LOOM_FAULT" with Some s -> int_of_string s | None -> 0\nlet get n = match Sys.getenv_opt n with Some s -> int_of_string s | None -> -1\nlet a = get "LOOM_A"\nlet b = get "LOOM_B"\n')
texts = {p: p.read_text() for p in out.glob("*.ml")}
def sub(old, new, tag):
    hits = [p for p in texts if old in texts[p]]
    n = sum(texts[p].count(old) for p in hits)
    if n != 1: print("ANCHOR", tag, "found", n, "times in", [p.name for p in hits]); return False
    texts[hits[0]] = texts[hits[0]].replace(old, new); return True
ok = []
for m in json.load(open(S/"mut.json")):
    if sub(m["old"], m["new"], m["fault"]): ok.append(m["fault"])
again = {"F06", "F07", "F08", "F10", "F11", "F15"}          # the same change as 106, 107, 9, 110, 111, 115
for f, base in (("mut97.json", 200), ("mutb.json", 300)):
    for m in json.load(open(S/f)):
        if m["family"] in again: continue
        k = int(m["family"][1:])
        old, new = m["old"], m["new"].replace("Fault.which<>%d" % k, "Fault.which<>%d" % (base+k)).replace("Fault.which=%d" % k, "Fault.which=%d" % (base+k))
        if sub(old, new, m["family"]): ok.append(base+k)
if (S/"own.json").exists():
    for m in json.load(open(S/"own.json")):
        if sub(m["old"], m["new"], m["fault"]): ok.append(m["fault"])
for p, t in texts.items(): p.write_text(t)
json.dump(sorted(set(ok)), open(out/"faults.json", "w"))
M = ("nat", "json", "json_in", "probe_switch", "core", "resolved_graph", "arithmetic", "program", "admission", "driver")
def cc(*a): subprocess.run(["ocamlfind", "ocamlopt", "-w", "-a", *a] if False else ["ocamlopt", "-w", "-a", *a], cwd=out, check=True)
cc("-c", "compat.ml"); cc("-c", "fault.ml")
for m in M:
    if (out/(m+".mli")).exists(): cc("-open", "Compat", "-c", m+".mli")
    cc("-open", "Compat", "-c", m+".ml")
cc("-o", "evaluator", "compat.cmx", "fault.cmx", *(m+".cmx" for m in M)); print("built with faults", sorted(set(ok)))
