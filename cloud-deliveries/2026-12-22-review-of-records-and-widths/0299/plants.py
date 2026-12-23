"""Faulty evaluators, and how many programs notice each: a whole stream (exit and bytes) differs from the healthy evaluator's.

usage: python3 -B plants.py build HEALTHY_FOLDER OUT NAME...      OCaml on PATH; HEALTHY_FOLDER is a build_linux.py output; no NAME: list them
       python3 -B plants.py count TOOLS HEALTHY OUT/NAME/evaluator FILE...   FILE: .json starts or PROGRAMS.jsonl; both observers"""
import collections, hashlib, json, pathlib, pickle, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
G = lambda a, op, b: "(((%s) %s (%s)))" % (a, op, b)     # the regular profile writes its guards so
PLANTS = {   # name: [(old, new)...], each old text once in program.ml
 "compare-wider-left-equal": [("if %s then 0 else 2" % G("a", "<", "b"), "if a < b then 0 else 1")],
 "no-restart-after-self-call": [("module Difference = struct", "let plant_rule : (int, int) Hashtbl.t = Hashtbl.create 16\nmodule Difference = struct"),
    ("      attempt 0 [] rules\n", "      let from = if env.d.name = target then (try Hashtbl.find plant_rule env.activation with Not_found -> 0) else 0 in\n      attempt from [] (List.filteri (fun n _ -> n >= from) rules)\n"),
    ("             install ();\n             eval { activation = fresh; d = callee;", "             install (); Hashtbl.replace plant_rule fresh index;\n             eval { activation = fresh; d = callee;")],
 "bare-pattern-takes-any-tuple": [("                     | Tuple_node 0 -> None\n                     | _ -> Some (obj [\"payload_depth\", i (depth + 1); \"reason\", str \"non-empty-payload\"]))", "                     | Tuple_node _ -> None\n                     | _ -> Some (obj [\"payload_depth\", i (depth + 1); \"reason\", str \"non-empty-payload\"]))")],
 "sample-ignores-visit": [("       Nat.equal selected_visit (Nat.of_int paid.p_visit) then\n      w.selected", "       true then\n      w.selected")],
 "stop-ignores-visit": [("%s then Some timer.cause" % G("v", "=", "Nat.of_int visit"), "true then Some timer.cause")],
 "compare-reads-32-digits": [("let order,difference = visit (a-1) in order", "let order,difference = visit (min (a-1) 31) in order")],
 "undetermined-said-short": [('if %s then "undetermined"' % G("least", "=", "Nat.zero"), 'if %s then "short"' % G("least", "=", "Nat.zero"))],
 "failure-arguments-reversed": [("raise (Failed (target, references))", "raise (Failed (target, List.rev references))")],
 "no-line-for-unpaid-ruled-call": [('| Ruled _ -> selection visit ["phase", str "WorkCheck"; "selection", str "unreached"]', "| Ruled _ -> ()")],
 "get-takes-the-first-field": [("first (n+1) in", "first 1 in")],
 "difference-forgets-the-borrow": [("borrow := if %s then 1 else 0" % G("cell", "<", "0"), "borrow := 0")],
 "case-costs-one-more": [("else Nat.add total (Nat.of_int 2), Nat.of_int 2", "else Nat.add total (Nat.of_int 3), Nat.of_int 2")]}
def build(healthy, out, name):
    d = pathlib.Path(out) / name; shutil.copytree(healthy, d); p = d / "program.ml"; t = p.read_text(encoding="utf-8")
    for old, new in PLANTS[name]:
        n = t.count(old); assert n == 1, (name, n, old); t = t.replace(old, new)
    p.write_text(t, encoding="utf-8")
    for m in ("program.ml", "admission.ml", "driver.ml"): subprocess.run(["ocamlopt", "-w", "-a", "-c", m], cwd=d, check=True)
    subprocess.run(["ocamlopt", "-o", "evaluator"] + [m + ".cmx" for m in ("nat", "json", "json_in", "probe_switch", "core", "resolved_graph", "arithmetic", "program", "admission", "driver")], cwd=d, check=True); print("built", name)
def stream(exe, raw, o):
    d = json.loads(raw); r = subprocess.run([exe, d["batch"] + "/" + d["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True); return r.returncode, hashlib.sha256(r.stdout).digest()
def one(job): exe, raw = job; return [stream(exe, raw, o) for o in ("ordinary", "linked-exact")]
def streams(exe, raws):
    with ProcessPoolExecutor(2) as p: return list(p.map(one, [(exe, b) for b in raws], chunksize=50))
if __name__ == "__main__":
    if sys.argv[1:2] != ["count"]:
        if len(sys.argv) < 5: print(*PLANTS); sys.exit()
        for n in sys.argv[4:]: build(sys.argv[2], sys.argv[3], n)
        sys.exit()
    for f in sys.argv[5:]:
        if f.endswith(".jsonl"): raws = [json.loads(l)["text"].encode() for l in open(f, encoding="utf-8")]
        else: x = json.load(open(f, encoding="utf-8")); raws = [json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode() for d in (x if isinstance(x, list) else [x])]
        c = pathlib.Path(f + ".healthy")                       # the healthy streams, kept beside FILE
        if not c.exists(): c.write_bytes(pickle.dumps(streams(sys.argv[3], raws)))
        r = [[x != y for x, y in zip(a, b)] for a, b in zip(pickle.loads(c.read_bytes()), streams(sys.argv[4], raws))]
        first = next((k for k, x in enumerate(r) if any(x)), None)
        print(pathlib.Path(sys.argv[4]).parent.name, "|", pathlib.Path(f).name, "|", sum(any(x) for x in r), "of", len(r), "programs notice; ordinary", sum(x[0] for x in r), "linked-exact", sum(x[1] for x in r), "first at", first)
