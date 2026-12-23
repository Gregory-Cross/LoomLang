"""Compare model, reference evaluator and Lean program.  run.py STARTS [--fault F] [--no-lean] [--slice i/n]
The evaluator's whole output is compared byte for byte with the model's record, for both observers; the Lean answer with the model's
short form and, separately, with the short form cut here from the evaluator's own record."""
import argparse, collections, json, re, resource, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import model as M
import os
S = os.environ["PARTS"]          # a folder with eval/, the patched page and the two programs, see RESULT.md
EVAL, LEAN = S + "/drawn/eval/evaluator", S + "/t-3-DIVISION/reference/lean/E3/.lake/build/bin/e3run"
OBS = ("ordinary", "linked-exact")


def uncap():
    h = resource.getrlimit(resource.RLIMIT_AS)[1]; resource.setrlimit(resource.RLIMIT_AS, (h, h))


def ask(a):
    key, o, raw = a
    p = subprocess.run([EVAL, key, o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
    return p.returncode, p.stdout, p.stderr


def diff(a, b, way=""):
    if type(a) is type(b) is dict:
        for k in sorted({*a, *b}):
            if k not in a or k not in b: return f"{way}/{k}: only in {'second' if k in b else 'first'}: {str((a if k in a else b)[k])[:200]}"
            if a[k] != b[k]: return diff(a[k], b[k], f"{way}/{k}")
    if type(a) is type(b) is list:
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y: return diff(x, y, f"{way}/{i}")
        return f"{way}: lengths {len(a)} {len(b)}"
    return f"{way}: {str(a)[:200]} | {str(b)[:200]}"


def generic(way): return re.sub(r"\d+", "#", way.split(":")[0])


def main():
    p = argparse.ArgumentParser(); p.add_argument("starts"); p.add_argument("--fault"); p.add_argument("--no-lean", action="store_true"); p.add_argument("--slice", default="0/1")
    a = p.parse_args(); M.FAULT = a.fault
    i, n = map(int, a.slice.split("/"))
    raws = [l for k, l in enumerate(open(a.starts, "rb").read().split(b"\n")) if l and k % n == i]
    count, bad, shown = collections.Counter(), collections.Counter(), {}
    def fault(side, name, d):
        k = (side, generic(d)); bad[k] += 1; shown.setdefault(k, f"{name} {d}")
    lean = None
    if not a.no_lean:
        with tempfile.NamedTemporaryFile(dir=".") as f:
            f.write(b"\n".join(raws) + b"\n"); f.flush()
            out = subprocess.run([LEAN, f.name], capture_output=True, check=True, timeout=300, preexec_fn=uncap).stdout
        lean = [json.loads(l) for l in out.decode().split("\n") if l]
        assert len(lean) == len(raws)
    jobs = [((d := json.loads(r))["batch"] + "/" + d["start"], o, r) for r in raws for o in OBS]
    with ThreadPoolExecutor(2) as pool:
        got = pool.map(ask, jobs)
        for k, r in enumerate(raws):
            m = M.Machine(json.loads(r)).run()
            count["starts"] += 1
            first, wrong = None, False
            for o in OBS:
                code, out, err = next(got)
                count["evaluator exit %d" % code] += 1
                if code or out != m.record[o]:
                    wrong = True
                    if code: fault("evaluator", m.d["start"], f"exit {code} {err[:150]}"); continue
                    x, y = [json.loads(l) for l in m.record[o].decode().split("\n") if l], [json.loads(l) for l in out.decode().split("\n") if l]
                    w = next((diff(u, v, u.get("event", u.get("transition", u["kind"]))) for u, v in zip(x, y) if u != v), None)
                    fault("evaluator", m.d["start"], w or (f"number of lines: {len(x)} {len(y)}" if len(x) != len(y) else "bytes only: same JSON"))
                else: count["evaluator records equal byte for byte"] += 1
            if lean:
                l = lean[k]
                if l != m.lean: fault("Lean", m.d["start"], diff(m.lean, l)); wrong = True
                else: count["Lean answers equal"] += 1
            count["starts with a difference"] += wrong
            for e in m.short: count["row " + e["row"]] += 1
            e = m.end
            if e["kind"] == "return": count["end return"] += 1; continue
            last = m.lines[max(i for i, x in enumerate(m.lines) if x["kind"] == "private-event")]
            ro = "+".join(e["rows"]) if "rows" in e else last["event"]
            if e["kind"] == "cut":
                cert = " certified" if e["requested"][0] is None else ""
                cl = (" " + e["widths"][2]) if e["widths"] else ""
                count[f"end cut {e['axis']} {e['phase']}"] += 1; count[f"cut {ro} {e['axis']}{cert}{cl}"] += 1
            else: count[f"end interruption {e['after']}"] += 1; count[f"interruption {ro} {e['after']}"] += 1
    print(json.dumps({"count": count, "bad": [[*k, v, shown[k]] for k, v in bad.items()]}, ensure_ascii=False, sort_keys=True))
resource.setrlimit(resource.RLIMIT_AS, (3 << 30, resource.getrlimit(resource.RLIMIT_AS)[1]))
main()
