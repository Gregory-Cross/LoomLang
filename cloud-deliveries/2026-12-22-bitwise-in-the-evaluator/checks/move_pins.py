"""After an edit of reference/ocaml/src/program.ml: moves the byte offsets of the two site tables and renews the pins in run.py
and stream_reference.py. Usage: move_pins.py OLD_REPO NEW_REPO   (NEW_REPO is a copy with the edited program.ml; its other files are rewritten)
A site moves with its text; a site whose first or last byte was edited away stops the script. No site is added: new code has none.
The digest of the Windows image in REFERENCE_IMAGES can't be made here and keeps its old value."""
import difflib, hashlib, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
old, new = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(old / "reference/ocaml"))
import run
sha = lambda b: hashlib.sha256(b).hexdigest()

def offset_map(a, b):
    """Byte offsets of equal text: lines first, then bytes inside changed hunks that touch a site."""
    la, lb = a.splitlines(True), b.splitlines(True)
    oa, ob = [0], [0]
    for x in la: oa.append(oa[-1] + len(x))
    for x in lb: ob.append(ob[-1] + len(x))
    spans, hunks = [], []
    for tag, i, j, k, l in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        (spans if tag == "equal" else hunks).append((oa[i], oa[j], ob[k], ob[l]))
    def move(byte):                      # the new place of one old byte
        for p, q, r, _ in spans:
            if p <= byte < q: return r + byte - p
        for p, q, r, s in hunks:
            if p <= byte < q:
                for x, y, n in difflib.SequenceMatcher(None, a[p:q], b[r:s], autojunk=False).get_matching_blocks():
                    if p + x <= byte < p + x + n: return r + y + byte - p - x
        raise SystemExit("the edit removed a site's byte %d: %r" % (byte, a[byte:byte + 60]))
    return lambda start, end: (move(start), move(end - 1) + 1)

src = "reference/ocaml/src/"
a, b = (old / src / "program.ml").read_bytes(), (new / src / "program.ml").read_bytes()
# 1. read sites, on the source as written
text = (old / src / "program-sites.json").read_text(encoding="utf-8"); table = json.loads(text)
shape = next(k for k in ({"indent": 2}, {"indent": 1}, {"separators": (",", ":")}) for e in ("", "\n") if json.dumps(table, **k) + e == text)
tail = text[len(json.dumps(table, **shape)):]
staged_a = run.instrument_sites(a, table, "program"); move = offset_map(a, b)
changed = []
for s in table["sites"]:
    was = a[s["start"]:s["end"]]; s["start"], s["end"] = move(s["start"], s["end"])
    if b[s["start"]:s["end"]] != was: changed.append((s["id"], was.decode(), b[s["start"]:s["end"]].decode()))
table["source_sha256"] = sha(b)
sites = (json.dumps(table, **shape) + tail).encode(); (new / src / "program-sites.json").write_bytes(sites)
for c in changed: print("site %d has new text inside:\n  %s\n  %s" % c)
# 2. guard sites, on the instrumented source
staged_b = run.instrument_sites(b, table, "program")
text = (old / src / "guard-sites.json").read_text(encoding="utf-8"); guards = json.loads(text)
shape = next(k for k in ({"indent": 2}, {"indent": 1}, {"separators": (",", ":")}) for e in ("", "\n") if json.dumps(guards, **k) + e == text)
tail = text[len(json.dumps(guards, **shape)):]
g = guards["modules"]["program.ml"]; assert g["source_sha256"] == sha(staged_a); move = offset_map(staged_a, staged_b)
for s in g["sites"]:
    p, q, r, t = s["range"]; p2, t2 = move(p, t); q2, r2 = move(q, r); s["range"] = [p2, q2, r2, t2]
    assert staged_b[p2:t2] == staged_a[p:t], s["site"]
g["source_sha256"] = sha(staged_b)
guard = (json.dumps(guards, **shape) + tail).encode(); (new / src / "guard-sites.json").write_bytes(guard)
# 3. the pins of run.py
runner = (old / "reference/ocaml/run.py").read_bytes().decode()
def pin(pattern, value):
    global runner
    runner, n = re.subn(pattern, lambda m: m[1] + value + m[2], runner); assert n == 1, (pattern, n)
regions = b.count(b"(* probe only *)")
run.READ_REGIONS["program.ml"] = regions
lock = {"bytes": len(b), "sha256": sha(b)}
regular = run.guard_profile(run.program_profile(b, False, lock), False)
probe = run.guard_profile(run.instrument_guard_sites(run.instrument_sites(run.program_profile(b, True, lock), table, "program"), g), True)
pin(r"(?m)()^[0-9a-f]{64} \d+( program\.ml)$", "%s %d" % (sha(b), len(b)))
pin(r"( 'program\.ml': )\d+(,)", str(regions))
where = runner.index("REGULAR_SOURCES = "); head, runner = runner[:where], runner[where:]
def entry(data): return "(%d, '%s')" % (len(data), sha(data))
at = runner.index("REFERENCE_IMAGES = "); block, rest = runner[:at], runner[at:]
runner = block; pin(r"( 'program\.ml': )\(\d+, '[0-9a-f]{64}'\)()", entry(regular)); block = runner
at = rest.index("PROBE_SOURCES = "); mid, last = rest[:at], rest[at:]
runner = mid; pin(r"(SITE_TABLES = \{'program': )\(\d+, '[0-9a-f]{64}'\)()", entry(sites)); mid = runner
runner = last; pin(r"( 'program\.ml': )\(\d+, '[0-9a-f]{64}'\)()", entry(probe)); pin(r"(\nGUARD_SITES = )\(\d+, '[0-9a-f]{64}'\)()", entry(guard)); last = runner
runner = (head + block + mid + last).encode(); (new / "reference/ocaml/run.py").write_bytes(runner)
stream = "compiler/m2/development/stream_reference.py"; t = (old / stream).read_bytes().decode()
t, n = re.subn(r'(RUNNER_SHA256 = ")[0-9a-f]{64}(")', lambda m: m[1] + sha(runner) + m[2], t); assert n == 1
(new / stream).write_bytes(t.encode())
print("sites moved: %d read, %d guard; probe regions %d; run.py %s" % (len(table["sites"]), len(g["sites"]), regions, sha(runner)))
