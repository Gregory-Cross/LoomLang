"""For each start: is the program with a record the same file before and after the patch? Then a note by both observers, and `check` of each against the
evaluator. argv: part, parts, out. OUTSIDE names the folder of the note programs."""
import collections, contextlib, hashlib, importlib.util, io, json, os, pathlib, resource, sys, time, types
sys.dont_write_bytecode = True
S = pathlib.Path(os.environ["S"]); part, parts = int(sys.argv[1]), int(sys.argv[2]); out = open(sys.argv[3] + ".%d" % part, "w"); NOTE = os.environ.get("NOTE", "exe/note")
spec = importlib.util.spec_from_file_location("rn", S/"note/compiler/run-note.py"); rn = importlib.util.module_from_spec(spec); spec.loader.exec_module(rn)
W = S/"work"/("s%d" % os.getpid()); W.mkdir(parents=True); sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def quiet(f, *a):
    b = io.StringIO()
    with contextlib.redirect_stdout(b), contextlib.redirect_stderr(b): x = f(*a)
    return x, b.getvalue()
for i, l in enumerate(open(os.environ.get("LIST") or S/"starts/list.tsv")):
    if i % parts != part: continue
    name, path = l.rstrip("\n").split("\t"); row = {"name": name}; a, b, n = S/"exe/base"/str(i), S/"exe/same"/str(i), S/NOTE/str(i)
    if os.environ.get("ONLY_NOTE"): row["same"] = None
    elif (a/"not").exists() and (b/"not").exists(): row["same"] = (a/"not").read_text() == (b/"not").read_text()
    else: row["same"] = (a/"program").exists() and (b/"program").exists() and sha(a/"program") == sha(b/"program") and (a/"manifest.json").exists()
    if (n/"not").exists(): row["not"] = (n/"not").read_text()[:200]
    else:
        raw = pathlib.Path(path).read_bytes()
        for obs in ("ordinary", "linked-exact"):
            note = W/("%d.note" % i); x, said = quiet(rn.note_of, n, raw, note, obs)
            end = next((k[16:] for k in said.split("\n") if k.startswith("claimed ending")), "?")
            y, verdict = quiet(rn.check, types.SimpleNamespace(start=pathlib.Path(path), note=note, evaluator=S/"ev/evaluator", folder=n, record=None, seconds=300))
            row[obs] = [x, end[:120], y, verdict[:300] if y else verdict.split("\n")[0][:20]]; note.unlink()
    out.write(json.dumps(row, ensure_ascii=False) + "\n"); out.flush()
W.rmdir()
