"""The seven names under every older profile, and mul and divmod under a4-pair.
Usage: old_profiles.py REPO EVALUATOR [seven]
For each profile a start of the repository that runs is taken; a pure read in it is replaced by ["prim",NAME,[x,y]] with two new
literals, and (where the profile writes operations as [NAME,x,y]) by that form too. The answer must be exit 2, no record, and a
message at the operation. Controls: the start itself runs, and with a name that the profile has the changed start is no document
fault of that name. b8-pair has its own divmod, so there that name must stay a good one."""
import glob, json, subprocess, sys
repo, ref = sys.argv[1:3]
BUILT = sys.argv[3:] == ["seven"]   # after the second patch
NAMES = ["mul", "divmod", "shl", "shr", "and", "or", "xor"]
def raw(d): return json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
def run(d):
    key = d.get("fixture_key") or d["batch"] + "/" + d["start"]
    if "reading" in d: key += "/" + d["reading"]
    b = raw(d); p = subprocess.run([ref, key, "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    return p.returncode, p.stdout, p.stderr.decode()
starts = {}
files = sorted(glob.glob(repo + "/reference/ocaml/*program-starts.json") + glob.glob(repo + "/reference/ocaml/b13-author-starts.json") + glob.glob(repo + "/compiler/m2/editions/E*/mixed/*.json"))
for f in files:
    for s in (lambda d: d if isinstance(d, list) else [d])(json.load(open(f, encoding="utf-8"))):
        if not isinstance(s, dict) or "context" not in s: continue
        starts.setdefault(s["context"]["descriptors"]["profile"], []).append(s)
# no start of b11-pair is in the repository: a small one written after PROGRAM-INPUT.md
starts["b11-pair"] = [{"batch": "B11", "start": "S", "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "b11-pair"},
    "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "admission_mode": "program-choice-roots", "pool": {"v3": 3, "v5": 5}, "admissions": {"h": "v3"}, "offered": ["h"],
    "grant": {"W": 500, "C": 50}, "declarations": [], "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "n0", "sites": {"n0": ["tuple", ["n1"]], "n1": ["literal", "v5"]}}}}, "selection": ["d", "n0", 1]}]
starts["a4-pair"] = [json.loads(raw(s).replace(b"a3b-pair", b"a4-pair")) for s in starts["a3b-pair"]]
def changed(s, form):
    """replaces the first literal read of a natural by an operation on two literals of that natural"""
    d = json.loads(raw(s))
    for n in d["program"]["definitions"].values():
        for o, site in n["sites"].items():
            if site[0] == "literal" and (not isinstance(d["pool"][site[1]], list) or d["pool"][site[1]][0] == "natural"):
                n["sites"][o] = form("zl", "zr"); n["sites"]["zl"] = ["literal", site[1]]; n["sites"]["zr"] = ["literal", site[1]]; return d
prim = lambda name: lambda x, y: ["prim", name, [x, y]]
flat = lambda name: lambda x, y: [name, x, y]
KNOWN = {"a4-pair": (prim, "and"), "a3b-pair": (prim, "add"), "a3a-pair": (prim, "add"), "b8-pair": (prim, "divmod"), "b13-pair": (prim, "sub"), "a1-add-pair": (prim, "add"), "a2-pair": (flat, "add"), "b11-pair": (flat, "add")}
bad = 0
for profile in sorted(starts):
    chosen = next((s for s in starts[profile] if run(s)[0] == 0 and run(s)[1] and changed(s, prim("x"))), None)
    if chosen is None: print(profile, "NO START"); bad += 1; continue
    if profile in KNOWN:
        form, name = KNOWN[profile]; code, out, err = run(changed(chosen, form(name)))
        ok = code == 0 or "unknown" not in err; bad += not ok
        print("%-14s control %-8s exit %d %s %s" % (profile, name, code, err.strip()[:90], "" if ok else "WRONG"))
    for name in NAMES:
        for kind, form in (("prim", prim), ("flat", flat)):
            code, out, err = run(changed(chosen, form(name))); own = profile == "b8-pair" and name == "divmod" and kind == "prim"
            if profile == "a4-pair" and kind == "prim": want = (0, "") if BUILT or name not in ("mul", "divmod") else (2, name + " is not built in this evaluator yet at")
            elif own: want = (0, "")
            else: want = (2, "unknown ")
            ok = code == want[0] and want[1] in err and (code == 0) == bool(out); bad += not ok
            print("%-14s %-6s %s exit %d %s %s" % (profile, name, kind, code, err.strip()[:100], "" if ok else "WRONG"))
print("profiles", len(starts), "wrong", bad); sys.exit(bool(bad))
