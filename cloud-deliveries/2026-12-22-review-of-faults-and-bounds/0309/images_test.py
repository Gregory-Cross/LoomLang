"""Whole compiled programs under AddressSanitizer and UndefinedBehaviorSanitizer against the reference evaluator, complete bytes, both observers, both builds.
python3 -B images_test.py REPO REF TOOLS NEW_FOLDER [plant|short]     REPO: a copy with the patch in it. REF: the evaluator. TOOLS: folder shared of the review of stops and refusals.
All start files of edition 3 (mixed, derived, gaps, prices), then own starts whose labels need escapes. `short`: images that lose the last byte of a label, which must differ.
`plant`: images without the backslash in the escape set: no start of edition 3 can show that, see escapes_e1.py.
NEW_FOLDER/outputs.json has one digest for each run: `cmp` those of the base and of the patched copy."""
import collections, concurrent.futures as cf, hashlib, json, os, re, sys, time
from pathlib import Path
REPO, REF, TOOLS, OUT = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]).resolve()
sys.path[:0] = [str(TOOLS), str(TOOLS / "compiled")]
import linux_images, ref
A = linux_images.load(REPO); import a1_emit
OUT.mkdir(parents=True)
gcc = OUT / "gcc"; gcc.write_text("#!/bin/sh\nexec %s -g -fsanitize=address,undefined -fno-sanitize-recover=all \"$@\"\n" % A.TOOLS[0][0]); gcc.chmod(0o755)
A.TOOLS = ((gcc, None),)
(OUT / "b").mkdir(); build = A.workshop(OUT / "b")[0]
E3 = REPO / "compiler/m2/editions/E3"
def base(n): return json.loads((E3 / n).read_bytes())
STRANGE = {"quote": 'q"q', "only a quote": '"', "two quotes": '""', "backslash": "b\\b", "backslash at the end": "b\\", "backslash u": "\\u0041", "newline": "l\nl", "tab, return, form feed, backspace": "\t\r\f\b",
           "bytes 1 and 31": "\x01\x1f", "DEL": "d\x7f", "slash": "a/b", "e acute": "\u00e9", "line separator": "\u2028", "outside the first plane": "\U0001d53d", "mixed": 'x\u00e9"\\\n\x02\u2028y', "300 plain": "p" * 300, "300 with a quote last": "p" * 299 + '"', "1200 plain": "w" * 1200, "NUL": "n\0n", "empty": ""}
def rename(d, old, new):
    if isinstance(d, dict): return {(new if k == old else k): rename(v, old, new) for k, v in d.items()}
    if isinstance(d, list): return [rename(v, old, new) for v in d]
    return new if d == old else d
def own():
    g = base("mixed/G28.json")
    for what, s in STRANGE.items():
        d = rename(g, "a", s); yield "choice: " + what, d
        d = json.loads(json.dumps(g)); d["program"]["definitions"]["d"]["sites"] = rename(d["program"]["definitions"]["d"]["sites"], "n1", s); yield "site: " + what, d
        d = rename(g, "v0", s); yield "value: " + what, d
        d = json.loads(json.dumps(g)); d["context"].update(program=s, build=s, admission=s, export="b" + s, scope="serial-root"); d["batch"] = "B" + s; yield "context: " + what, d
        d = json.loads(json.dumps(g)); d["context"]["schedule"] = dict(selection=["d", "n1", 1], after="hold", cause=s); yield "cause: " + what, d
files = [f.relative_to(E3).as_posix() for k in ("mixed", "derived", "gaps", "prices") for f in sorted((E3 / k).glob("*.json"))]
docs = [("file", f, base(f)) for f in files] + [("own", n, d) for n, d in own()]
PLANT = []
if sys.argv[5:]:
    t = (REPO / "compiler/m2/runtime/a1_records.c").read_text(); v = "*end" if "*first" in t else "p[n]"
    PLANT = [("m1_records.c", " && %s != '\\\\')" % v, ")")] if sys.argv[5] != "short" else [("m1_records.c", *(("(size_t)(end - first)", "(size_t)(end - first) - (end != first)") if v == "*end" else ("p, n)", "p, n - (n != 0))")))]; docs = [d for d in docs if d[0] == "own"]
def one(job):
    (kind, name, d), mode = job; rows = []
    try: image = build(kind + name, d, mode, PLANT)
    except Exception as e: image = "%s: %s" % (type(e).__name__, e)
    except SystemExit as e: raise RuntimeError("the build failed: %s" % e)
    for o in ("ordinary", "linked-exact"):
        try: code, out, err = ref.run(REF, d, o)
        except ValueError: rows.append((kind, "not runnable by name (NUL)" , "", name, 0, 0)); continue
        if isinstance(image, str): got, state = b"", ("no image", image.split(":")[1].strip()[:60] if "rule" in image else image[:100])
        else:
            try:
                wire = a1_emit.prepare(A.raw(d), o)[1]; c, text, e, live = linux_images.child(image, wire); got = text.encode(); outputs["%s %s %s" % (mode, name, o)] = hashlib.sha256(json.dumps([c, text, e, {**live, "challenge": 0}], sort_keys=True).encode()).hexdigest(); state = ("ran", c, e.strip()[:300])
                if "Sanitizer" in e or "runtime error" in e: state = ("SANITIZER REPORT", c, e[:1500])
            except (ValueError, UnicodeError) as e: got, state = b"", ("refused by the reader", str(e)[:60])
        cut = got.splitlines(keepends=True)  # an image holds 64 frames at most (a1_emit.DEPTH): it then stops by its guard, and what came before must be the evaluator's
        if code == 0 and state[:2] == ("ran", 0) and state[2] == "" and got != out and b'"stop":{"cause":"stack guard"}' in cut[-1] and out.startswith(b"".join(cut[:-2])): word = "the image's depth limit, same records before it"
        elif code == 0 and state[:2] == ("ran", 0) and state[2] == "": word = "same bytes" if got == out else "DIFFERENT"
        elif code == 0 and state[0] == "no image": word = "no image, evaluator runs"
        elif code == 0: word = "DIFFERENT: evaluator runs, compiled side " + str(state)
        elif state[0] == "ran" and state[1] == 0: word = "DIFFERENT: evaluator refuses, compiled side runs"
        else: word = "both refuse"
        end = ""
        if code == 0:
            p = json.loads(out.splitlines()[-1]).get("projection"); end = "refusal before the entry" if p is None else "stop" if "stop" in p else "return" if "result" in p else "?"
        rows.append((kind, word, end if word == "same bytes" else str(state)[:900 if "DIFF" in word else 130] + ("; evaluator: " + re.sub(r" at (byte )?[0-9/(].*", "", err.strip())[:90] if code else ""), name, len(out), out.count(b"\\")))
    if not isinstance(image, str): image.unlink()
    return rows
began = time.time(); outputs = {}
with cf.ThreadPoolExecutor(2) as pool: rows = [(m, *r) for m, rs in zip([m for m in ("production", "development") for _ in docs], pool.map(one, [(d, m) for m in ("production", "development") for d in docs])) for r in rs]
print("start files", collections.Counter(f.split("/")[0] for f in files), "own starts", sum(d[0] == "own" for d in docs))
for (m, k, w, e), n in sorted(collections.Counter(r[:4] for r in rows if "DIFF" not in r[2]).items()): print("%4d runs  %-11s %-4s %-26s %s" % (n, m, k, w, e))
for k in ("file", "own"):
    mine = [r for r in rows if r[1] == k and r[2] == "same bytes"]; print("%s: %d runs with the same bytes, %d bytes in all; with a backslash in the records: %d runs" % (k, len(mine), sum(r[5] for r in mine), sum(r[6] > 0 for r in mine)))
bad = [r for r in rows if "DIFF" in r[2]]
print("different:", len(bad))
for r in bad[:int(os.environ.get("SHOW", 12))]: print("  ", r[:5])
(OUT / "outputs.json").write_text(json.dumps(outputs, indent=0, sort_keys=True))  # exit, stdout, stderr and live record of each run, to compare two copies of the repository
print("seconds %.0f" % (time.time() - began)); sys.exit(bool(bad))
