"""Build an E3 start from PROGRAM.json and stream its run through a counter (nothing is stored).
usage: python3 -B start.py EVALUATOR PROGRAM.json INPUT W C [ordinary|linked-exact|both] [--sel D,O,V] [--plant]
INPUT: a natural, or JSON such as ["tuple",[]] with labels zero, one, empty, nil. W or C may be '-' (absent)."""
import json, subprocess, sys, time, collections
def build(prog, value, W, C, sel=("main", "entry", 1), plant=False):
    p = json.load(open(prog)); pool = dict(p["pool"]); label = None
    for k, v in pool.items():
        if v == value and type(v) == type(value): label = k
    if label is None: label = "input"; pool[label] = value
    if plant:  # charge rank j one too high: the first add of j,1 in scan becomes j+0
        sites = p["program"]["definitions"]["scan"]["sites"]
        for s, n in sites.items():
            if n[:2] == ["prim", "add"] and sites[n[2][0]] == ["local", "scan.j"]: sites[n[2][1]] = ["literal", "zero"]
    grant = {k: v for k, v in (("W", W), ("C", C)) if v is not None}
    return {"admissions": {"h0": label}, "batch": "E3", "builtin_pool": [],
      "context": {"admission": "A0", "admission_map": "M0298", "build": "B0",
        "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b",
        "program": "P0298", "schedule": "no-external-interruption", "scope": "serial-root"},
      "declarations": p["declarations"], "grant": grant, "offered": ["h0"], "pool": pool,
      "program": p["program"], "selection": list(sel), "start": "Perm"}
def stream(exe, doc, obs):
    raw = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    t = time.time(); q = subprocess.Popen([exe, "E3/Perm", obs, "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    q.stdin.write(raw); q.stdin.close()
    size = 0; big = 0; kinds = collections.Counter(); last = b""
    for line in q.stdout:
        size += len(line); big = max(big, len(line)); last = line
        i = line.find(b'"kind":"p'); kinds[line[i+8:i+30].split(b'"')[0].decode() if i >= 0 else "?"] += 1
    err = q.stderr.read().decode("utf8", "replace"); code = q.wait()
    return dict(exit=code, start_bytes=len(raw), records=dict(kinds), bytes=size, longest=big, seconds=round(time.time()-t, 1), last=json.loads(last) if last else None, stderr=err[:300])
def value(text):
    """printed value -> nested Python; list.1(<x,l>) becomes a list, other cases (name, payload)"""
    pos = 0
    def go():
        nonlocal pos
        if text[pos].isdigit():
            i = pos
            while pos < len(text) and text[pos].isdigit(): pos += 1
            return int(text[i:pos])
        if text[pos] == "⟨":
            pos += 1; out = []
            while text[pos] != "⟩":
                out.append(go()); pos += text[pos] == ","
            pos += 1; return tuple(out)
        i = text.index("(", pos); name = text[pos:i]; pos = i + 1; x = go(); pos += 1
        if name == "list.0": return []
        if name == "list.1" and isinstance(x, tuple) and len(x) == 2 and isinstance(x[1], list): return [x[0]] + x[1]
        return (name, x)
    return go()
def brief(r):
    l = r.pop("last") or {}; p = l.get("projection") or l.get("report") or {}
    if "result" in p and isinstance(p["result"], str): p["result"] = value(p["result"]); 
    r["final"] = {k: v for k, v in p.items() if k not in ("later_readable_state", "public_actions")}; r["final_kind"] = l.get("kind")
    return json.dumps({k: v for k, v in r.items() if v != ""}, ensure_ascii=False)[:1500]
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--plant"]; sel = ("main", "entry", 1)
    if "--sel" in a: i = a.index("--sel"); d, o, v = a[i+1].split(","); sel = (d, o, int(v)); del a[i:i+2]
    num = lambda x: None if x == "-" else int(x)
    doc = build(a[1], json.loads(a[2]), num(a[3]), num(a[4]), sel, "--plant" in sys.argv)
    for obs in (["ordinary", "linked-exact"] if len(a) < 6 or a[5] == "both" else [a[5]]):
        print("input", a[2], "grant", a[3], a[4], obs, brief(stream(a[0], doc, obs)), flush=True)
