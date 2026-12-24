"""python3 -B faults.py BUILD LIMITS.py NEW_FOLDER : twelve faults of a second reader, each planted in the sources and the evaluator of a copy of BUILD (Linux build of
linux-quickstart.py), then LIMITS.py is run on that copy. SEEN needs exit 1. `untouched` is the control: exit 0."""
import concurrent.futures as cf, shutil, subprocess, sys
from pathlib import Path
MODULES = "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
STEPS = "                if !steps > walk_bound then begin"
FAULTS = [
    ("untouched", "driver", "let input_bound = 8_000_000", "let input_bound = 8_000_000"),
    ("one container more is taken", "json_in", "if depth >= depth_bound then", "if depth > depth_bound then"),
    ("one entry less is taken under the roots, edition 3 and later", "program", STEPS, STEPS.replace(">", ">=")),
    ("one entry more is taken under the roots, edition 3 and later", "program", STEPS, STEPS.replace("> walk_bound", "> walk_bound + 1")),
    ("reserved faults: one less is taken", "program", "if !reserved_total > walk_bound then", "if !reserved_total >= walk_bound then"),
    ("reserved values are walked without any limit", "program", STEPS, STEPS.replace("if ", "if not reserved && ")),
    ("one context less is taken", "program", "(_loom_ord4_143290_0) > (_loom_ord4_143290_1)) then", "_loom_ord4_143290_0 >= _loom_ord4_143290_1) then"),
    ("the search ends one event early", "program", "if (((count) > (event_bound))) then", "if count >= event_bound then"),
    ("CAPPED names no number", "program", '["event_bound", i Completion.event_bound; "status", str "CAPPED"]', '["status", str "CAPPED"]'),
    ("an admission may be one level deeper", "admission", "let depth = List.length path in", "let depth = max 0 (List.length path - 1) in"),
    ("too long an input ends with exit 0 and no record", "driver", '    argument_error k (Printf.sprintf "a start of more than %d bytes" input_bound);', "    exit 0;"),
    ("too long an input is refused after a line on standard output", "driver", '    argument_error k (Printf.sprintf "a start of more than %d bytes" input_bound);', '    (print_endline "{}"; argument_error k (Printf.sprintf "a start of more than %d bytes" input_bound));'),
    ("the real number itself is one more", "json_in", "let depth_bound = 64", "let depth_bound = 65"),
    ("a second, smaller limit beside the first: 50,000 entries", "program", STEPS, STEPS.replace("then", "|| !steps > 50_000 then")),
]
build, limits, work = (Path(x).resolve() for x in sys.argv[1:4]); work.mkdir()
if "prerr_endline" in (build / "driver.ml").read_text(encoding="utf-8"):      # edition 4 says it in other words
    LONG = '(prerr_endline (Printf.sprintf "program: a start of more than %d bytes" input_bound); exit 2);'
    FAULTS = [(w, m, LONG if "a start of more" in o else o, "exit 0;" if n.strip() == "exit 0;" else LONG.replace("(prerr", '(print_endline "{}"; prerr') if "a start of more" in o else n) for w, m, o, n in FAULTS]


def one(k):
    what, module, old, new = FAULTS[k]; b = work / str(k); b.mkdir()
    for f in build.iterdir():
        if f.suffix in (".ml", ".mli", ".cmi", ".cmx", ".o"): shutil.copy2(f, b)
    p = b / (module + ".ml"); t = p.read_text(encoding="utf-8"); assert t.count(old) == 1, (what, t.count(old)); p.write_text(t.replace(old, new), encoding="utf-8")
    cc = lambda *a: subprocess.run(["ocamlopt", "-w", "-a", *a], cwd=b, check=True)
    for m in MODULES[MODULES.index(module):]: cc("-open", "Compat", "-c", m + ".ml")
    cc("-o", "evaluator", "compat.cmx", *(m + ".cmx" for m in MODULES))
    r = subprocess.run([sys.executable, "-I", "-B", str(limits), str(b), str(work / ("copy%d" % k))], capture_output=True, text=True)
    said = [x for x in (r.stdout + r.stderr).splitlines() if x.startswith("FAILED ")]
    return "%-8s exit %d  %s%s" % ("SEEN" if r.returncode == 1 and (said or "FAILED" in r.stdout) else "GREEN" if r.returncode == 0 else "?", r.returncode, what, "  [%d] %s" % (len(said), said[0][:150]) if said else "")


with cf.ThreadPoolExecutor(3) as pool:
    for row in pool.map(one, range(len(FAULTS))): print(row, flush=True)
