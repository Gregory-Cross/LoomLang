"""Right texts of edition 4's own compiler, given to the second checker's command line. Changes neither tree.
python3 -B right_texts.py S collect|run|plant|deep       S: the folder with ed4, proofs, x/dot; results go to S/run9"""
import csv, hashlib, importlib, json, os, re, resource, runpy, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
sys.set_int_max_str_digits(0)
S = Path(sys.argv[1]); ED4, OUT = S / "ed4", S / "run9"
CHECKERS = {"e4": S / "x/dot/checker/checker.py", "e3": S / "x/dot/checker/e3_checker.py"}
sys.path[:0] = [str(ED4 / "compiler/m2" / d) for d in ("machine", "development", "")]
sha = lambda b: hashlib.sha256(b).hexdigest()
enc = lambda d: (json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n").encode()

def profile(d):
    try: return d["context"]["descriptors"]["profile"]
    except (KeyError, TypeError): return None

def is_start(x): return isinstance(x, dict) and isinstance(x.get("program"), dict) and "definitions" in x["program"]

def walk(x, src, where, whole=None):
    """Every start document inside a JSON value, also in strings that hold JSON."""
    if is_start(x): yield src, where, whole or enc(x); return
    if isinstance(x, dict): items = x.items()
    elif isinstance(x, list): items = enumerate(x)
    elif isinstance(x, str) and len(x) > 60 and x.lstrip()[:1] in ("{", "["):
        try: x = [json.loads(x)]
        except ValueError: return
        items = enumerate(x); src += " (string)"
    else: return
    named = {}                                                                 # a1_jumps.json, a1_rules.json: a row can be another row's start with its own grant
    for k, v in items:
        if isinstance(v, dict) and "name" in v and is_start(v.get("start")): named[v["name"]] = v["start"]
        elif isinstance(v, dict) and "grant" in v and v.get("of") in named:
            named[v["name"]] = dict(named[v["of"]], grant=v["grant"], start=v["name"]); yield src, f"{where}/{k} of", enc(named[v["name"]]); continue
        yield from walk(v, src, f"{where}/{k}")

def files(tree):
    for f in subprocess.check_output(["git", "-C", str(S / tree), "ls-files", "-z"]).decode().split("\0")[:-1] if (S / tree / ".git").exists() \
            else sorted(str(p.relative_to(S / tree)) for p in (S / tree).rglob("*") if p.is_file()):
        p = S / tree / f
        if not p.is_file(): continue
        if f.endswith(".json"):
            b = p.read_bytes()
            try: d = json.loads(b)
            except ValueError: print("not JSON:", tree, f); continue
            yield from walk(d, f, "", b)
            if re.fullmatch(r"reference/ocaml/.*starts\.json", f):         # rows that name a graph or a program and hold no program themselves
                for k, r in enumerate(d if isinstance(d, list) else d.get("starts", [])):
                    if not is_start(r) and not (isinstance(r, dict) and any(map(is_start, r.values()))): yield f + " (rows without a program)", str(k), enc(r)
        elif f.endswith(".jsonl"):
            for k, line in enumerate(p.read_bytes().split(b"\n")[:-1]):
                try: d = json.loads(line)
                except ValueError: d = None
                if d is None: yield f, f"line {k}", line + b"\n"
                else: yield from walk(d, f, f"line {k}", line + b"\n")
        elif f.endswith((".md", ".py", ".js", ".lean", ".mjs", ".txt", ".ml", ".rs")):
            t = p.read_text(encoding="utf-8", errors="replace")
            if '"definitions"' in t:
                for m in re.finditer(r"\{", t):
                    try: d, _ = json.JSONDecoder().raw_decode(t, m.start())
                    except (ValueError, RecursionError): continue
                    if is_start(d): yield f + " (in the text)", str(m.start()), enc(d)

def shelf(tree):
    run = runpy.run_path(str(S / tree / "examples/run.py"))
    for row in json.loads((S / tree / "examples/catalogue.json").read_bytes()):
        for i in (1, 2):
            g = S / tree / "examples" / row["name"]
            _, b, _ = run["make_start"](json.loads((g / "program.json").read_bytes()), row["kind"], json.loads((g / f"input-{i}.json").read_bytes()), *([row["profile"]] if "profile" in row else []))
            yield "SHELF examples/", f"{row['name']}/input-{i}", b
    js = "const e=require(process.argv[1]);process.stdout.write(JSON.stringify(e.map(x=>[x.id,x.document])))"
    for name, text in json.loads(subprocess.check_output(["node", "-e", js, str(S / tree / "playground/examples.js")])):
        yield "SHELF playground/examples.js", name, text.encode()

def built():
    """Starts that E4's development tests make in Python."""
    m = importlib.import_module("a4_ends")
    for x in m.STARTS: yield "development/a4_ends.py", (x[0] if isinstance(x, tuple) else x)["start"], enc(x[0] if isinstance(x, tuple) else x)
    m = importlib.import_module("a4_storage")
    for n in m.CASES:
        for stop in (None, "n"): yield "development/a4_storage.py", f"{n} {stop}", enc(m.start(n, stop))
    m = importlib.import_module("a4_limit")
    for c in m.CASES: yield "development/a4_limit.py", c[0], enc(m.start(*c[1:5]))

def collect():
    docs = {}
    def add(tree, src, where, raw, variant="as written"):
        r = docs.setdefault(sha(raw), dict(raw=raw.decode("latin-1"), variant=variant, seen=[]))
        r["seen"].append([tree, src, where]); return raw
    for tree in ("ed4", "proofs"):
        for x in (*files(tree), *shelf(tree)): add(tree, *x)
    for x in built(): add("ed4", *x)
    for r in list(docs.values()):                                              # E4 has every form of E3: the same start under a4-pair
        try: d = json.loads(r["raw"].encode("latin-1"))
        except ValueError: continue
        if profile(d) in ("a3a-pair", "a3b-pair"):
            d["context"]["descriptors"]["profile"] = "a4-pair"
            try: swapped = enc(d)
            except UnicodeEncodeError: continue                                # half a surrogate pair: no text under any profile
            for t, s, w in r["seen"]: add(t, s, w, swapped, "E3 start under a4-pair")
    with (OUT / "starts.jsonl").open("w") as f:
        for h, r in docs.items(): f.write(json.dumps(dict(r, sha=h)) + "\n")
    print(len(docs), "different documents,", sum(len(r["seen"]) for r in docs.values()), "places")

def ask(which, text, start, observer):
    limit = lambda: resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
    t = time.monotonic()
    with tempfile.TemporaryDirectory(dir=OUT) as q:
        a, b = Path(q, "text.c"), Path(q, "start.json"); a.write_bytes(text); b.write_bytes(start)
        try: p = subprocess.run([sys.executable, "-B", "-E", "-s", str(CHECKERS[which]), str(a), str(b), observer], capture_output=True, timeout=120, preexec_fn=limit, cwd=q)
        except subprocess.TimeoutExpired: return dict(end="timeout", s=120)
    first = p.stdout.split(b"\n")[0].decode("utf-8", "replace")[:300]
    end = "yes" if p.returncode == 0 and first.startswith("yes (") else "refused" if p.returncode == 1 and first.startswith("no") and not p.stderr else "crash"
    return dict(end=end, said="" if end == "yes" else first, stderr=p.stderr.decode("utf-8", "replace")[-300:], code=p.returncode, s=round(time.monotonic() - t, 3))

def one(line):
    import a1_emit, calls
    r = json.loads(line); raw = r.pop("raw").encode("latin-1"); made = {}
    for mode in ("production", "development"):
        try: made[mode] = a1_emit.emit(raw, mode)[0]
        except Exception as e: made[mode] = f"{type(e).__name__}: {str(e)[:200]}"
    text = made["production"]; r["modes_agree"] = text == made["development"]
    try: r["profile"] = profile(json.loads(raw))
    except ValueError: r["profile"] = None
    if isinstance(text, str): return dict(r, compiler=text)
    try: r["same_from_calls"] = calls.emit(raw, "production")[0] == text       # a1_emit.emit is the front door and goes to calls.emit
    except Exception as e: r["same_from_calls"] = str(e)[:80]
    r.update(compiler="text", text_sha=sha(text), text_bytes=len(text), handed_over=text.count(b"a1_hand("), drivers=text.count(b"while((call=r->handed))"),
             image="report only" if b"root(run *r) { (void)r; return M1_INVALID; }" in text else "screened" if b"analysis as a live primitive operand at" in text.replace(b"\\040", b" ") else "active")
    r["ordinary"] = ask("e4", text, raw, "ordinary")
    if r["profile"] == "a4-pair" and r["variant"] == "as written": r["linked-exact"] = ask("e4", text, raw, "linked-exact")
    if r["profile"] in ("a3a-pair", "a3b-pair"): r["e3_checker"] = ask("e3", text, raw, "ordinary")
    return r

def run():
    t = time.monotonic()
    with ProcessPoolExecutor(3) as pool, (OUT / "results.jsonl").open("w") as f:
        for r in pool.map(one, (OUT / "starts.jsonl").read_text().splitlines(), chunksize=4): f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
    print("wall seconds", round(time.monotonic() - t))

def plant():
    """Texts of another program: none may get a yes, and the same starts with their own text must."""
    import a1_emit
    raws = {x["sha"]: x["raw"].encode("latin-1") for x in map(json.loads, (OUT / "starts.jsonl").open())}
    rows, seen = [], set()
    for r in map(json.loads, (OUT / "results.jsonl").open()):
        if r.get("ordinary", {}).get("end") == "yes":
            raw = raws[r["sha"]]; key = json.dumps(json.loads(raw)["program"]["definitions"], sort_keys=True)
            if key not in seen: seen.add(key); rows.append(raw)
    picked = rows[:: max(1, len(rows) // 6)][:6]
    with (OUT / "plants.jsonl").open("w") as f:
        for a, b in zip(picked, picked[1:]):
            text = a1_emit.emit(a, "production")[0]
            x = dict(text_of=json.loads(a)["start"], start=json.loads(b)["start"], own=ask("e4", text, a, "ordinary")["end"], other=ask("e4", text, b, "ordinary")); print(json.dumps(x)); f.write(json.dumps(x) + "\n")

def one_deep(x):
    """The text for 130 open frames, bare and with the prefix that a1_bundle.bundle puts before program.c. a1_bundle.deepest gives at least 130 to
    a program whose calls form a cycle: it has 1,044,576 bytes and refuses a frame of 4,000."""
    import calls
    r, raw = x; text = calls.emit(raw, "production", depth=130)[0]
    if text == calls.emit(raw, "production")[0]: return dict(r, end="same text as for 64")
    line = b"#define LOOM_A1 1\n#define LOOM_A2 1\n#define LOOM_A3 1\n#define LOOM_A4 1\n#define A1_FILL 0\n#define A1_DEPTH 130\n"
    return dict(r, **ask("e4", text, raw, "ordinary"), with_prefix=ask("e4", line + text, raw, "ordinary"))

def deep():
    raws = {x["sha"]: x["raw"].encode("latin-1") for x in map(json.loads, (OUT / "starts.jsonl").open())}
    rows = [(dict(sha=r["sha"], variant=r["variant"], seen=r["seen"]), raws[r["sha"]]) for r in map(json.loads, (OUT / "results.jsonl").open()) if r.get("ordinary", {}).get("end") == "yes"]
    with ProcessPoolExecutor(3) as pool, (OUT / "deep.jsonl").open("w") as f:
        for r in pool.map(one_deep, rows, chunksize=4): f.write(json.dumps(r) + "\n")

if __name__ == "__main__": dict(deep=deep, collect=collect, run=run, plant=plant)[sys.argv[2]]()
