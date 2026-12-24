"""Build the image of a start with gcc on Linux, if asked with an edited text of the emitter, run it, and compare its record with the evaluator's."""
import json, sys, tempfile, importlib.util
from pathlib import Path
TREE, EVALUATOR = Path(sys.argv[1]), sys.argv[2]
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("run", TREE / "compiler/m2/editions/E3/tests/run.py")
run = importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
FOLDER = tempfile.mkdtemp()
compiled = run.Compiled(TREE, FOLDER)
import a1_bundle, calls
sys.path.insert(0, str(TREE / "compiler/m2/development"))
emit = a1_bundle.emit

def start(sites, root, W=1000, C=1000, x=5, pool=None, schedule="no-external-interruption", profile="a3b-pair", select=None, parameter="x", entry="main"):
    d = dict(canonical="K0", hash="H0", profile=profile)
    c = dict(admission="A", admission_map="M", build="B", program="P", export="b", scope="serial-root", schedule=schedule, descriptors=d)
    pool = dict(pool or {}); pool["input"] = x
    return dict(batch="T", start="t", selection=select or [entry, root, 1], admissions=dict(h="input"), offered=["h"], builtin_pool=[],
                grant=dict(W=W, C=C), context=c, pool=pool, declarations={},
                program=dict(entry=entry, definitions={entry: dict(parameters=[parameter], root=root, sites=sites)}))

def raw(s): return (json.dumps(s, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
def text(s): return emit(raw(s), "production")[0].decode()

def image(s, edits=(), name="p"):
    """{observer: (exit, record, message)}"""
    def edited(*a, **k):
        t, meta = emit(*a, **k)
        for old, new in edits:
            assert t.count(old.encode()) == 1, (t.count(old.encode()), old)
            t = t.replace(old.encode(), new.encode())
        return t, meta
    a1_bundle.emit = edited
    try: return compiled.answers(name + str(edits), raw(s))
    finally: a1_bundle.emit = emit

def evaluator(s): return {o: run.ask_evaluator(EVALUATOR, raw(s), o) for o in run.OBSERVERS}
