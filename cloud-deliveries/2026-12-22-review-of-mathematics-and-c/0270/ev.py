"""Shared helper (imported by the other scripts): build starts with other inputs and run them on the reference evaluator.
Values here: natural = int, tuple = list, case = ("name", tag, payload). No code of the author is used."""
import json, subprocess
COUNT = {"option": 2, "order": 3, "truth": 2, "signed": 2, "certificate": 2}
NONE = ("option", 0, []); FALSE = ("truth", 0, []); TRUE = ("truth", 1, [])
def nat(v): return type(v) is int and v >= 0
def sg(a): return ("signed", 1, -a) if a < 0 else ("signed", 0, a)
def key(v): return json.dumps(v if nat(v) else ["c", v[0], v[1], key(v[2])] if isinstance(v, tuple) else ["t", [key(x) for x in v]])
def make(base, value, W=10**9, C=10**9, counts=COUNT, declarations=None):
    """The author's start with another input value. The program text is untouched."""
    d = dict(base); pool = {}; seen = {}
    def put(v):
        k = key(v)
        if k in seen: return seen[k]
        row = v if nat(v) else ["case", v[0], counts[v[0]], v[1], put(v[2])] if isinstance(v, tuple) else ["tuple", [put(x) for x in v]]
        n = "p%d" % len(pool); pool[n] = row; seen[k] = n; return n
    # literals of the program keep their names
    for n in ("zero", "one", "two", "three", "four", "five", "empty", "none", "false", "true"):
        row = base["pool"][n]; pool[n] = row
        v = row if nat(row) else [] if row[0] == "tuple" else (row[1], row[3], [])
        seen[key(v)] = n
    d["pool"] = pool; d["admissions"] = {base["offered"][0]: put(value)}
    d["grant"] = {k: v for k, v in (("W", W), ("C", C)) if v is not None}
    if declarations is not None: d["declarations"] = declarations
    return d
def run(exe, d, observer="ordinary", timeout=300):
    raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    r = subprocess.run([str(exe), d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr.decode("utf-8", "replace")
def encode(A, b, n, cert):
    """cert = ("solution", d, z) or ("row", y)."""
    c = ("certificate", 0, [cert[1], [sg(t) for t in cert[2]]]) if cert[0] == "solution" else ("certificate", 1, [sg(t) for t in cert[1]])
    return [len(A), n, [[sg(t) for t in r] for r in A], [sg(t) for t in b], c]
