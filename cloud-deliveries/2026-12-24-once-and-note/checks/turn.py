"""Refuse each request for storage in turn, alone and with every later one; let each write fail, be cut or be killed in turn. Two trees are compared.
argv: LIST PART PARTS FIRST OTHER (programs made with ask.h). A request of a function that spells lines (SPELL) is compared by its place: after the same
number of other requests and the same bytes sent. There both trees must give the same SET of ends. Every other request, and every write, is compared one to one."""
import collections, hashlib, json, os, pathlib, subprocess, sys, tempfile
sys.dont_write_bytecode = True
S = pathlib.Path(os.environ["S"]); sys.path.insert(0, str(S/"full/compiler/m2/machine")); import a1_emit
SPELL = {"append", "remaining", "remaining_and_one", "natural", "walk_value"}
def run(p, offer, **ask):
    r, w = os.pipe(); lr, lw = os.pipe(); tr = tempfile.TemporaryFile(); o = tempfile.TemporaryFile(); e = tempfile.TemporaryFile(); f = tempfile.TemporaryFile(); f.write(offer); f.seek(0)
    env = {"LOOM_M1_READY": str(w), "LOOM_M2_LIVE": str(lw), "LOOM_M2_CHALLENGE": "0" * 32, "ASK_TELL": str(tr.fileno()), **{"ASK_" + k: str(v) for k, v in ask.items()}}
    x = subprocess.run([str(p)], stdin=f, stdout=o, stderr=e, env=env, pass_fds=(w, lw, tr.fileno())).returncode
    for d in (w, lw): os.close(d)
    live = os.read(lr, 8192); os.close(r); os.close(lr); o.seek(0); e.seek(0); tr.seek(0); return x, o.read(), e.read(), live, tr.read().decode()
def places(log):
    """For each request: its key."""
    keys = []; other = 0; seen = collections.Counter(); writes = 0
    lines = log.splitlines()[:-1]; k = 0
    while k < len(lines):
        f, sent = lines[k].rsplit(" ", 1); k += 1
        if f == "WRITE": writes += 1; continue
        if f in SPELL or (f == "m1_nat_decimal") or (f in ("m1_nat_copy", "copy_limbs") and False): keys.append(("S", other, writes))
        else: other += 1; keys.append(("O", other, f, writes))
    return keys, writes
def close(seen):      # nothing kept; the live record's owners balance
    x, _, _, live, told = seen; left = int(told.split(" left ")[1].split()[0]) if " left " in told else None
    return x < 0 or left == 0
if __name__ == "__main__":
    kind, part, parts, one, two = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]; total = collections.Counter(); bad = []
    for i, l in enumerate(open(S/"starts"/(kind + ".tsv"))):
        name, path = l.rstrip("\n").split("\t")
        if i % parts != part: continue
        progs = [S/"exe"/("%s-gcc-%s" % (t, kind))/str(i)/"program" for t in (one, two)]
        for obs in ("ordinary", "linked-exact"):
            offer = a1_emit.prepare(pathlib.Path(path).read_bytes(), obs)[1]; got = []
            whole = [run(p, offer, LIST=1) for p in progs]
            if whole[0][:3] != whole[1][:3]: bad.append((name, obs, "whole run"))
            for p, w in zip(progs, whole):
                keys, writes = places(w[4]); g = {}; full = w[1]
                for all_ in (0, 1):
                    for n, key in enumerate(keys, 1):
                        s = run(p, offer, N=n, ALL=all_); total["refused"] += 1; end = (s[0], s[1], s[2]); g.setdefault((all_,) + key, set()).add(end)
                        total["exit %d" % s[0]] += 1
                        kind_ = "a beginning" if full.startswith(s[1]) else "a stop of its own" if b'"cause":"memory guard"' in s[1] else "OTHER"; total[kind_] += 1
                        if kind_ == "OTHER" or s[0] == 0 and s[1] != full or not close(s): bad.append((name, obs, p.parts[-3], n, all_, key, s[0], kind_, s[2][:80], s[4][-90:]))
                for how in ("none", "half", "one", "less", "kill"):
                    for n in range(1, writes + 1):
                        s = run(p, offer, W=n, HOW=how); total["writes broken"] += 1; g[(how, n)] = {s[:4]}
                        if not full.startswith(s[1]) or (s[0] not in (3, -9)) or not close(s): bad.append((name, obs, p.parts[-3], how, n, s[0], s[2][:80]))
                got.append(g)
            a, b = got
            for k in a.keys() | b.keys():
                if a.get(k) == b.get(k): total["places alike"] += 1; continue
                if k not in a or k not in b: bad.append((name, obs, "only in", one if k in a else two, k, [(e[0], len(e[1]), e[2]) for e in (a.get(k) or b.get(k))][:2])); continue
                bad.append((name, obs, k, "ends differ", [(e[0], len(e[1]), e[2]) for e in a[k] - b[k]][:3], [(e[0], len(e[1]), e[2]) for e in b[k] - a[k]][:3]))
    print(json.dumps(dict(total)), "bad", len(bad))
    for b in bad[:25]: print("  ", b)
