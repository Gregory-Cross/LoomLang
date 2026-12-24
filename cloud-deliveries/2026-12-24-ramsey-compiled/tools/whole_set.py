"""Every start of edition 4's set through linux-compile.py's own functions, both observers.
  LOOM_TREE=TREE python3 -B whole_set.py EVALUATOR PART PARTS > part.jsonl"""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile
tree = pathlib.Path(os.environ["LOOM_TREE"]).resolve(); sp = importlib.util.spec_from_file_location("lc", tree / "compiler/linux-compile.py"); lc = importlib.util.module_from_spec(sp); sp.loader.exec_module(lc)
ev, part, parts = pathlib.Path(sys.argv[1]).resolve(), int(sys.argv[2]), int(sys.argv[3]); t = tree / "compiler/m2/editions/E4/tests"
names = [l.split("\t")[0] for l in (t / "SET.tsv").read_text().splitlines()[1:]]; docs = (t / "starts.jsonl").read_bytes().split(b"\n")[:-1]; assert len(names) == len(docs)
def out(**x): print(json.dumps(x, ensure_ascii=False), flush=True)
for name, raw in list(zip(names, docs))[part::parts]:
    raw += b"\n"
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d, "p")
        try: lc.build(raw, f)
        except subprocess.CalledProcessError as e: out(name=name, verdict="GCC FAILED"); continue
        except Exception as e: out(name=name, verdict="NOT COMPILED", why=type(e).__name__ + ": " + str(e)[:120]); continue
        for o in ("ordinary", "linked-exact"):
            try: a, b = lc.evaluator(ev, raw, o), lc.compiled(f, raw, o)
            except Exception as e: out(name=name, observer=o, verdict="NO OFFER", why=str(e)[:120]); continue
            w, at = lc.compare(a, b, 60); out(name=name, observer=o, verdict=w, bytes=at, ending=(b.ending or "")[:40], exits=[a.exit, b.exit], said=b.said.decode(errors="replace")[:120])
