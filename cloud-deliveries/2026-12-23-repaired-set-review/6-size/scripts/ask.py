"""ask.py : one answer of an evaluator, and what a stranger's runner would notice."""
import hashlib, json, re, resource, subprocess
OBS = ("ordinary", "linked-exact")
def documents(folder, expected):
    out = []
    for r in map(json.loads, open(expected, encoding="utf-8")):
        raw = (folder/(r["name"]+".json")).read_bytes(); raw = raw[:-1] if raw.endswith(b"\n") else raw
        try: d = json.loads(raw); key = "%s/%s" % (d["batch"], d["start"]); key.encode()
        except (ValueError, KeyError, TypeError): key = "x/x"
        out.append((r["name"], key, raw))
    return out
def ask(prog, key, raw, obs, seconds=20):
    try: p = subprocess.run([str(prog), key, obs, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=seconds, env={})
    except subprocess.TimeoutExpired: return ("time", "", "")
    except BrokenPipeError: return ("pipe", "", "")
    return (p.returncode, hashlib.sha256(p.stdout).hexdigest() if p.stdout else "", p.stderr.decode("utf-8", "replace").strip())
def number(words):
    m = re.search(r"\bhas (\d+) pre-entry faults\b|\bat byte (\d+)\b", words); return m and (m[1] or m[2])
def kind(want, got):
    """'' equal; r: exit or record differs; n: same refusal, but the number of grounds or the byte that --own-words compares differs; w: only the words differ"""
    if want[:2] != got[:2]: return "r"
    if want[2] == got[2] : return ""
    n = number(want[2])
    if want[0] == 2 and n and n not in re.findall(r"\d+", got[2]): return "n"
    return "w"
def all_answers(prog, docs):
    """{name: [answer, answer]} and the number of time-outs. After three time-outs of 20 s a program gets 2 s for each answer (the unchanged one needs under 0.1 s)."""
    late, limit, out = 0, 20, {}
    for n, k, raw in docs:
        for o in OBS:
            g = ask(prog, k, raw, o, limit)
            if g[0] == "time": late += 1; limit = 20 if late < 3 else 2
            out.setdefault(n, []).append(g)
    return out, late
if __name__ == "__main__":      # ask.py PROGRAM TESTS : a small process of its own, so that its many children start fast and inherit 1 GB as their bound
    import sys; from pathlib import Path
    resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30)); T = Path(sys.argv[2])
    json.dump(all_answers(sys.argv[1], documents(T/"documents", T/"expected.jsonl")), sys.stdout)
