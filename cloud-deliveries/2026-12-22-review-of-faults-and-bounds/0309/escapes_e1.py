"""Edition 1 is the only one whose reader takes escapes, so only there can the slow part of `string` run. python3 -B escapes_e1.py REPO TOOLS NEW_FOLDER [plant]
A. Each frozen start of compiler/m2/frozen that builds and has a frozen stream: the image's bytes against that stream. (Some streams belong to planted images or older rules: outputs.json is for a comparison of two copies.)
B. AW02c with labels that need escapes: expected is its frozen stream with the label's JSON spelling (Python's) put in. Images under AddressSanitizer and UndefinedBehaviorSanitizer."""
import collections, concurrent.futures as cf, hashlib, json, sys, time
from pathlib import Path
REPO, TOOLS, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[3]).resolve()
sys.path[:0] = [str(TOOLS / "compiled")]
import linux_images
A = linux_images.load(REPO); import a1_emit
OUT.mkdir(parents=True); (OUT / "b").mkdir()
gcc = OUT / "gcc"; gcc.write_text("#!/bin/sh\nexec %s -g -fsanitize=address,undefined -fno-sanitize-recover=all \"$@\"\n" % A.TOOLS[0][0]); gcc.chmod(0o755); A.TOOLS = ((gcc, None),)
build = A.workshop(OUT / "b")[0]; began = time.time(); Z = REPO / "compiler/m2/frozen"; OBS = ("ordinary", "linked-exact"); outputs = {}
def serve(image, d, o):
    got = linux_images.child(image, a1_emit.prepare(A.raw(d), o)[1])
    if "Sanitizer" in got[2] or "runtime error" in got[2]: raise RuntimeError(got[2][:2000])
    return got
def frozen(f):
    want = {o: f.parent.parent / "streams" / (f.stem + "-" + o + ".jsonl") for o in OBS}; want = {o: p.read_bytes() for o, p in want.items() if p.is_file()}
    if not want: return [("no frozen stream of that name",)]
    try: d = json.loads(f.read_bytes()); name = a1_emit.edition_name(d["context"]["descriptors"]["profile"]); image = build(str(f), d, "production", [])
    except (ValueError, KeyError, TypeError, AssertionError) as e: return [("the emitter refuses it",)]
    rows = []
    for o, w in want.items():
        try: got = serve(image, d, o)
        except ValueError: rows.append(("the emitter refuses it",)); continue
        outputs["%s %s" % (f.relative_to(Z).as_posix(), o)] = hashlib.sha256(json.dumps([*got[:3], {**got[3], "challenge": 0}], sort_keys=True).encode()).hexdigest()
        rows.append((name, "same bytes" if got[1].encode() == w else "another stream", "exit %d" % got[0]))
    image.unlink(); return rows
bad = 0; plant = []
if sys.argv[4:]:
    t = (REPO / "compiler/m2/runtime/a1_records.c").read_text(); v = "*end" if "*first" in t else "p[n]"; plant = [("m1_records.c", " && %s != '\\\\')" % v, ")")]
else:
    with cf.ThreadPoolExecutor(2) as pool: rows = [r for x in pool.map(frozen, sorted(Z.glob("**/starts/*.json"))) for r in x]
    for r, n in sorted(collections.Counter(rows).items()): print("A %5d  %s" % (n, "  ".join(r)))
g = json.loads((Z / "A1/addenda/AW02c/starts/AW02c.json").read_bytes()); image = build("AW02c", g, "production", plant)
STRANGE = ['q"q', '"', '""', "b\\b", "b\\", "\\", "l\nl", "\t\r\f\b", "\x01\x1f\x0b", "d\x7f", "a/b", "\u00e9", "\u2028", "\U0001d53d", 'x\u00e9"\\\n\x02\u2028y', "p" * 299 + '"', '"' + "p" * 600, '"' * 700, "\x02" * 700, "w" * 1200, ""] + [chr(c) for c in range(1, 128)]
OLD = dict(admission="A0", admission_map="map-AW02", build="B0", program="FZ-AW02"); n = collections.Counter()
for s in STRANGE:
    for keys in [[k] for k in OLD] + [list(OLD)]:
        for o in OBS:
            d = json.loads(json.dumps(g)); w = (Z / ("A1/addenda/AW02c/streams/AW02c-%s.jsonl" % o)).read_text(encoding="utf-8")
            for k in keys: d["context"][k] = s; w = w.replace(json.dumps(OLD[k]), json.dumps(s, ensure_ascii=False))
            try: got = serve(image, d, o); ok = got[:3] == (0, w, ""); outputs["B %r %s %s" % (s, keys, o)] = hashlib.sha256(got[1].encode()).hexdigest()
            except (ValueError, RuntimeError) as e: got = (str(e)[:300],); ok = False
            n["same bytes" if ok else "DIFFERENT", "escapes in it" if "\\" in json.dumps(s, ensure_ascii=False) else "none"] += 1
            if not ok: bad += 1; bad <= 3 and print("  first different:", repr(s)[:40], keys, o, got[0])
for k, c in sorted(n.items()): print("B %5d  %s  %s" % (c, *k))
(OUT / "outputs.json").write_text(json.dumps(outputs, indent=0, sort_keys=True)); print("seconds %.0f" % (time.time() - began)); sys.exit(bool(bad))
