"""python3 -B repairs.py DOCUMENTS [REF] : every document error of the set, repaired by one change of the rule its name says.
A repaired document must be no document error any more (desk.py, and the built evaluator REF if given)."""
import sys, json, subprocess, os
import desk
D = sys.argv[1]
REF = sys.argv[2] if len(sys.argv) > 2 else None


def dfs(d): return d["program"]["definitions"]
def put(o, k, v): o[k] = v
def ren(o, a, b): o[b] = o.pop(a)


R = {
 "a-call-has-no-argument-too-many": lambda d: (put(dfs(d)["d"]["sites"], "n", ["call", "f", ["p"]]), dfs(d)["d"]["sites"].pop("q")),
 "a-definition-has-no-root-beside-rules": lambda d: dfs(d)["d"].pop("rules"),
 "a-local-fits-one-binder-only": lambda d: put(dfs(d)["f"], "rules", [{"patterns": [["var", "z"]], "body": "r0"}]),
 "a-pattern-has-at-most-one-child": lambda d: dfs(d)["f"]["rules"][0]["patterns"][0][3].pop(),
 "a-pattern-variable-has-no-dot": lambda d: put(dfs(d)["f"]["rules"][0]["patterns"][0], 1, "ab"),
 "a-rule-body-does-not-see-the-parameters": lambda d: put(dfs(d)["f"]["sites"], "b", ["local", "f.r0.y"]),
 "a-selection-has-no-fourth-part": lambda d: d["selection"].pop(),
 "a-stop-phase-is-one-of-three": lambda d: put(d["context"]["schedule"], "after", "hold"),
 "a-stop-target-is-found-in-its-own-definition": lambda d: put(d["context"]["schedule"]["selection"], 0, "d"),
 "a-stop-visit-is-positive": lambda d: put(d["context"]["schedule"]["selection"], 2, 1),
 "an-unoffered-handle-maps-into-the-pool-too": lambda d: put(d["admissions"], "g", "v"),
 "binary-has-w-digits": lambda d: put(d["pool"]["n"], 1, 2),
 "binary-two-digits-high-digit-is-one": lambda d: put(d["pool"]["n"], 2, "11"),
 "builtin-pool-is-required": lambda d: put(d, "builtin_pool", []),
 "canonical-is-K0": lambda d: put(d["context"]["descriptors"], "canonical", "K0"),
 "child-names-a-site": lambda d: put(dfs(d)["d"]["sites"], "y", ["local", "d.p"]),
 "choice-name-has-no-closing-bracket": lambda d: put(d["declarations"][0], 0, "a"),
 "equal-tuples-in-the-pool-are-refused": lambda d: d["pool"].pop("b"),
 "every-builtin-pool-label-resolves": lambda d: d["builtin_pool"].pop(),
 "hash-is-H0": lambda d: put(d["context"]["descriptors"], "hash", "H0"),
 "no-call-without-arguments-where-no-run-comes": lambda d: put(dfs(d)["f"]["sites"], "z", ["literal", "n"]),
 "no-other-member-in-the-definition": lambda d: dfs(d)["d"].pop("extra"),
 "no-other-member-in-the-program": lambda d: d["program"].pop("extra"),
 "no-site-is-called-entry": lambda d: (ren(dfs(d)["d"]["sites"], "entry", "x"), put(dfs(d)["d"], "root", "x")),
 "no-site-stands-apart": lambda d: dfs(d)["d"]["sites"].pop("y"),
 "no-unknown-member-at-the-top": lambda d: d.pop("z"),
 "only-one-handle-is-offered": lambda d: d["offered"].pop(),
 "parameter-is-not-entry": lambda d: put(dfs(d)["f"], "parameters", ["q"]),
 "parameters-are-distinct-with-rules": lambda d: put(dfs(d)["f"], "parameters", ["q", "r"]),
 "pool-numeral-and-binary-are-one-content": lambda d: put(d["pool"], "n", 7),
 "reserved-labels-allow-no-shared-site": lambda d: (put(dfs(d)["d"]["sites"], "n", ["get", "p", "q"]), put(dfs(d)["d"]["sites"], "q", ["local", "d.x"])),
 "root-walk-has-a-bound": lambda d: put(d["pool"], "x16", ["tuple", ["x15"]]),
 "site-key-is-not-empty": lambda d: (ren(dfs(d)["d"]["sites"], "", "x"), put(dfs(d)["d"], "root", "x")),
 "stop-target-is-not-a-let": lambda d: put(d["context"]["schedule"]["selection"], 1, "y"),
 "the-context-names-a-build": lambda d: put(d["context"], "build", "B0"),
 "the-else-does-not-see-the-arm-binding": lambda d: put(dfs(d)["d"]["sites"], "e", ["local", "d.x"]),
 "the-schedule-word-is-exact": lambda d: put(d["context"], "schedule", "no-external-interruption"),
 "there-is-no-admission-mode": lambda d: d.pop("admission_mode"),
 "there-is-no-divmod": lambda d: put(dfs(d)["d"]["sites"]["x"], 1, "add"),
 "there-is-no-fixture-key": lambda d: d.pop("fixture_key"),
}
RAW = {
 "the-reader-refuses-a-repeated-member": lambda b: b.replace(b'"batch":"B",', b"", 1),
 "reader-65-open-containers": lambda b: b.replace(b'["con","a",0,[["con","a",0,', b'["con","a",0,[["con","a",0,', 1).replace(b'["con","a",0,[]]', b'["var","v"]', 1),
 "reader-no-surrogate": lambda b: b.replace(b"\xed\xa0\x80", b"B0"),
 "reader-no-escapes": lambda b: __import__("re").sub(rb"\\u[0-9a-fA-F]{4}|\\.", b"p", b),
}
bad = n = 0
for f in sorted(os.listdir(D)):
    name = f[:-5]
    raw = desk.load(os.path.join(D, f))
    if desk.answer(raw, "ordinary")[0] != "document-error":
        continue
    n += 1
    if name in RAW:
        b = RAW[name](raw)
    elif name in R:
        d = json.loads(raw.decode())
        R[name](d)
        b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    else:
        print("NO REPAIR", name)
        bad += 1
        continue
    e, c, t, w = desk.answer(b, "ordinary")
    line = "%s %s" % (e, "" if w is None else w)
    ok = b != raw and e != "document-error"
    if REF:
        key = json.loads(b)
        q = subprocess.run([REF, key["batch"] + "/" + key["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
        same = q.returncode == c and (t is None or q.stdout == t.encode())
        line += " | built evaluator exit %d %s %s" % (q.returncode, "SAME RECORD" if t is not None and q.stdout == t.encode() else "", q.stderr.decode()[:120].strip())
        ok &= same
    bad += not ok
    print("ok " if ok else "BAD", name, "->", line)
print(n, "document errors,", bad, "not settled")
