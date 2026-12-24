"""Thirty starts of editions 1 to 4 that between them show the most kinds of line: greedy, small records first."""
import json, os, pathlib, re, sys
sys.dont_write_bytecode = True
S = pathlib.Path(os.environ["S"]); sys.path.insert(0, str(S/"t")); sys.path.insert(0, str(S/"full/compiler/m2/machine")); import a1_emit, subprocess, tempfile
def out(p, offer):
    r, w = os.pipe(); q = subprocess.run([str(p)], input=offer, capture_output=True, env={"LOOM_M1_READY": str(w)}, pass_fds=(w,)); os.close(r); os.close(w); return q
want = [("four", None, 13), ("e3", None, 9), ("old", "E2", 5), ("old", "E1", 3)]; rows = []
for kind, ed, count in want:
    cand = []
    for i, l in enumerate(open(S/"starts"/(kind + ".tsv"))):
        name, path = l.rstrip("\n").split("\t"); p = S/"exe"/("base-gcc-" + kind)/str(i)/"program"
        if not p.exists(): continue
        raw = pathlib.Path(path).read_bytes()
        if ed and a1_emit.edition_name(json.loads(raw)["context"]["descriptors"]["profile"]) != ed: continue
        q = out(p, a1_emit.prepare(raw, "ordinary")[1])
        if not 0 < len(q.stdout) < 60000: continue
        f = set()
        for line in q.stdout.split(b"\n"):
            if not line: continue
            d = json.loads(line); k = d.get("kind")
            f.add((k, d.get("event"), d.get("phase"), str(d.get("primitive", {}).get("route")), str((d.get("terminal", {}).get("stop") or {}).get("after"))) if k == "private-event" else (k, d.get("transition"), str(sorted((d.get("projection") or {}))), str(d.get("selection", {}) and type(d.get("selection")).__name__)))
            for x in ("pending_construction", "pending_primitives", "pending_arguments"):
                if x in d and d[x]: f.add((x, d.get("event")))
        cand.append((name, path, f, len(q.stdout)))
    have = set()
    for _ in range(count):
        best = max(cand, key=lambda c: (len(c[2] - have), -c[3])); have |= best[2]; cand.remove(best); rows.append(best); print(kind, best[0][:60], best[3], len(have))
(S/"starts/thirty.tsv").write_text("".join("%s\t%s\n" % r[:2] for r in rows))
