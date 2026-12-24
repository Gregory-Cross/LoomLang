"""Second sources for records of edition 3. writer and ev4 are read under the profile a4-pair and their lines get the document's own profile back; rust gives end, paid and result."""
import collections, json, os, subprocess, sys
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0); sys.setrecursionlimit(100000)
S, D = os.environ["S"], os.environ["D"]; sys.path.insert(0, D + "/tools")
import second, hand
AT = S + "/in/cloud-deliveries/2026-12-23-division-price"
SRC = second.sources(AT, "draft")
# Edition 4 writes ranges of digits where edition 3 writes each digit read (E3-h, lines 261 and 295). Each range takes the operand's value along, and `back` writes the digits out.
import ev4, writer
_old = ev4.written_ranges
def _with(ranges, operands):
    ranges = list(ranges); out = _old(ranges, operands)
    for r in out: r["value"] = operands[r["position"] - 1].n
    return out
ev4.written_ranges = _with
_src = open(writer.__file__, encoding="utf-8").read(); _a = '"first": first, "last": last, "sweep": sweep}'
assert _src.count(_a) == 1
exec(compile(_src.replace(_a, _a[:-1] + ', "value": (X, Y)[pos - 1].n}'), writer.__file__, "exec"), writer.__dict__)
def reads(ranges, sweep):
    out = []
    for r in ranges:
        step = 1 if r["last"] >= r["first"] else -1
        for i in range(r["first"], r["last"] + step, step): out.append((-i if sweep else i, r["position"], dict({"digit": r["value"] >> i & 1, "index": i, "position": r["position"], "reference": r["reference"]}, **({"sweep": "compare"} if sweep else {}))))
    return [x[2] for x in sorted(out, key=lambda x: x[:2])]
def back(x, three_a):
    if isinstance(x, list): return [back(v, three_a) for v in x]
    if not isinstance(x, dict): return x
    x = {k: back(v, three_a) for k, v in x.items() if not (three_a and k == "meaning_manifest")}
    if "digit_ranges" in x:
        r = x.pop("digit_ranges")
        if "method" in x: x["digit_reads"] = reads(r, True)
        elif x.get("phase") == "SizePass": x["digit_reads"] = reads(r, False)
        elif "binary_digits" in x: x["accesses"] = [{"access": "natural-payload", "phase": "Stage", "position": q["position"], "reference": q["reference"]} for q in r]      # line 287
    return x
RUST = S + "/e3/rust/target/release/loom-e3"
def turned(who, line, o):
    p = next((p for p in ("a3a-pair", "a3b-pair") if f'"{p}"' in line), None)
    if not p: return None, "no profile"
    try: c, t = SRC[who](line.replace(f'"{p}"', '"a4-pair"'), o)
    except Exception as e: return None, repr(e)[:200]
    t = "".join(json.dumps(back(json.loads(l), p == "a3a-pair"), ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for l in (t or "").split("\n")[:-1])
    return c, t.replace('"a4-pair"', f'"{p}"')
def rust(line, o, code, rec):
    p = subprocess.run([RUST, *(["--linked-exact"] if o == "linked-exact" else [])], input=line.encode(), capture_output=True)
    if p.returncode != code: return f"exit {p.returncode} {p.stderr[:100]}"
    if code: return ""
    r = json.loads(p.stdout); L = [json.loads(x) for x in rec.split("\n")[:-1]]; ev = [l for l in L if l["kind"] == "private-event"]
    pr = L[-1].get("projection")
    if pr is None: return "" if r.get("report") == L[-1]["report"] else f"report {r}"
    w, c = ev[-1]["committed_pair"]
    if r["paid"] != {"work": w, "construction": c}: return f"paid {r['paid']} {w, c}"
    if "result" in pr: ok = r["end"] == "returned" and r["result"] == pr["result"]
    elif "failure" in pr: ok = "result" not in r and r["end"] not in ("returned",)
    else: ok = r.get("result") is None and all(r.get(k) == pr["stop"][k] for k in r if k in pr["stop"])
    if o == "linked-exact":
        ok = ok and all(r.get(k) == pr.get(k) for k in ("available", "selected_debit") if k in r and not isinstance(r[k], dict))
    return "" if ok else f"{r} / {pr}"
def judge(rows):
    """rows = (name, line without LF, observer, exit, record)"""
    out = collections.defaultdict(dict)
    for n, line, o, code, rec in rows:
        for who in SRC:
            c, t = turned(who, line, o)
            out[n, o][who] = "silent " + str(t)[:80] if c is None else "same" if c == code and (code or t == rec) else f"OTHER {c}"
        out[n, o]["rust"] = rust(line, o, code, rec) or "same"
        d = None
        try: d = json.loads(line)
        except Exception: pass
        if d and not code:
            try: h = hand.held(d, rec, "draft")[0]
            except Exception as e: h = repr(e)[:80]
            out[n, o]["hand"] = h or "same"
    return out
if __name__ == "__main__":
    rows = []
    for l in open(S + "/work/laid-e3/list").read().splitlines():
        n, o, k, doc, rec, code = l.split("\t")
        try: rows.append((n, open(doc, "rb").read().decode().rstrip("\n"), o, int(code), open(rec, "rb").read().decode()))
        except UnicodeDecodeError: pass
    j = judge(rows)
    for who in ("writer", "ev4", "rust", "hand"): print(who, collections.Counter(v.get(who, "-").split(" ")[0] for v in j.values()))
    for who in ("writer", "ev4", "rust", "hand"):
        for k, v in [(k, v[who]) for k, v in j.items() if v.get(who, "same") != "same"][:14]: print(who, k, v[:250])
