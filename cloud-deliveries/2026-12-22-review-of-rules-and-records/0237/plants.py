"""Evaluators with one planted fault each: which of the author's starts notice it, publicly (projection) or only in the private lines?
usage: python3 -B plants.py [NAME..]    Builds go to the scratch folder. Every plant replaces exact single texts of the staged program.ml.
Bounds: 22 starts x 2 observers, 7 extra starts x 2, and for a fault the 22 miss the grid of the 33 templates x 297 grants (linked-exact, stops at the first start that notices)."""
import json, os, pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from common import *
from panel_own import document, templates
from extra import EXTRA
REF, OUT = SCRATCH / "ref", SCRATCH / "work-0237/plants"
ENV = {**os.environ, "PATH": str(SCRATCH / "ocaml5/bin") + ":" + os.environ["PATH"]}
CON = 'Some (obj ["payload_depth", i depth; "reason", str "non-case"])'
EMPTY = '| _ -> Some (obj ["payload_depth", i (depth + 1); "reason", str "non-empty-payload"]))'
OUTSIDE = "        | Case_node _ | Natural_node | Tuple_node _ ->\n          (* A subject outside the analysis's choice"
REFS = "  let pending_subjects : (string * Json.t) list list ref = ref [] in\n"
RULE = '             reached [ "rejected", Json.Arr (List.rev rejected);\n                       "selected"'
VAR = "              let binder = Variable_of (target, index, x) in\n"
P = {
 "analysis ignores the choice": [("| Case_node tag when tag.choice_token = choice.c_token ->", "| Case_node tag when true ->")],
 "outside subject takes the else": [(OUTSIDE, "        | Case_node _ | Natural_node | Tuple_node _ when otherwise <> None ->\n          let body = Option.get otherwise in let install = prepare None in\n          select [read_header] [\"body\", site_json env.d.name body; \"kind\", str \"else\"]; install (); eval env body k\n" + OUTSIDE)],
 "ordinal used as written position": [("if Nat.equal number alternative then Some", "if Nat.equal (Nat.of_int position) alternative then Some")],
 "binding of a rejected head kept": [(REFS, REFS + "  let kept = ref [] in\n"), ("      attempt 0 [] rules", "      kept := []; attempt 0 [] rules"), ("           | Some (position, failure) ->\n             let candidate", "           | Some (position, failure) ->\n             kept := bound @ !kept;\n             let candidate"),
     (VAR, VAR + "              let reference, body = match List.find_opt (fun (b,_,_,_) -> match b with Variable_of (_,_,y) -> String.equal x y | _ -> false) !kept with Some (_,r,_,b) -> r,b | None -> reference, body in\n")],
 "heads not restarted after a self call": [(REFS, REFS + "  let last_rule = ref 0 in\n"), ("      attempt 0 [] rules", "      let from = if String.equal env.d.name target then !last_rule else 0 in\n      attempt from [] (List.filteri (fun n _ -> n >= from) rules)"), (RULE, "             last_rule := index;\n" + RULE)],
 "payload of an empty child pattern not tested": [(EMPTY, "| _ -> None)")],
 "held not empty in a failure": [('[ "failure", obj [ "held", Json.Arr [];', '[ "failure", obj [ "held", Json.Arr (List.map (shown []) (match result with Failure (_,_,l) -> l | _ -> []));')],
 "unmatched shown as a stop": [("    | Failure (definition, check, arguments) ->\n      let arguments = List.mapi", "    | Failure _ when true -> [\"stop\", obj [\"axis\", str \"work\"]]\n    | Failure (definition, check, arguments) ->\n      let arguments = List.mapi")],
 "head ignores the choice": [("| Case_node tag when tag.token = expected.token ->", "| Case_node tag when Nat.equal tag.alternative expected.alternative ->")],
 "last matching head wins": [("      attempt 0 [] rules", "      attempt (List.length rules - 1) [] (List.rev rules)"), ("attempt (index + 1) (candidate :: rejected) rest", "attempt (index - 1) (candidate :: rejected) rest")],
 "inner tag of a head not tested": [("| Case_node tag when tag.token = expected.token ->", "| Case_node tag when tag.token = expected.token || depth > 0 ->")],
 "tuple costs one work less": [("(Nat.add total (Nat.of_int (j + 1)))", "(Nat.add total (Nat.of_int j))")],
 "sample taken before the debit": [("      w.selected <- Some (q, Core.available a);", "      w.selected <- Some (q, plus (Core.available a) q);")],
 "analysis visits not counted": [("let next = Int64.succ n in", "let next = if n < 0L then n else 1L in")],
 # Faults I expected the 22 to miss.
 "constructor head takes a natural or tuple": [(CON, "None")],
 "failure in a subject written as a cut": [("    | Failed (definition, arguments) ->\n      propagate", "    | Failed (definition, arguments) ->\n      subjects_cut (\"stop\", str \"failure\");\n      propagate")],
 "construction stop shown as work": [('| Cut axis -> ["stop", obj ["axis", str axis]]', '| Cut _ -> ["stop", obj ["axis", str "work"]]')],
 "sample ignores the visit: the last one": [("       Nat.equal selected_visit (Nat.of_int paid.p_visit) then\n      w.selected", "       true then\n      w.selected")],
 "no selected commit: initial pair as available": [("| None -> zero, Core.available a in\n      [\"available\"", "| None -> zero, grant in\n      [\"available\"")],
 "only the innermost pending subject is cut": [("[cause]))\n      !pending_subjects", "[cause]))\n      (match !pending_subjects with x :: _ -> [x] | [] -> [])")],
 "a hit is not said to be interned": [('"interned", Json.Bool interned;\n                 "reference", reference_json reference; "slots"', '"interned", Json.Bool false;\n                 "reference", reference_json reference; "slots"')],
 "argument of a self call written straight into the parameter": [(REFS, REFS + "  let straight = ref false in\n"),
     ("        let suppliers = if e3 s.profile then Some (Array.make (List.length arguments) None) else None in", "        straight := String.equal env.d.name target && (match env.d.shape with Plain _ -> true | Ruled _ -> false);\n        let suppliers = if e3 s.profile then Some (Array.make (List.length arguments) None) else None in"),
     ("      eval inner child (fun o -> producer := outer;", "      eval inner child (fun o -> producer := outer;\n        let env = if !straight then { env with bindings = (Parameter_of (env.d.name, List.nth env.d.parameters (position - 1)), Parameter (o.reference, prefix ())) :: env.bindings } else env in")],
}
def build(name, edits):
    d = OUT / name.replace(" ", "-").replace(":", ""); 
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(REF, d); p = d / "program.ml"; t = p.read_text(encoding="utf-8")
    for old, new in edits:
        assert t.count(old) == 1, (name, t.count(old), old[:80]); t = t.replace(old, new)
    p.write_text(t, encoding="utf-8")
    for a in (["-c", "program.ml"], ["-c", "admission.ml"], ["-c", "driver.ml"], ["-o", "evaluator", *[m + ".cmx" for m in "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()]]):
        r = subprocess.run(["ocamlopt", "-w", "-a", *a], cwd=d, env=ENV, capture_output=True, text=True); assert r.returncode == 0, (name, r.stderr[:1500])
    return d / "evaluator"
healthy = {}
def seen(exe, doc, obs):
    """'' or 'public', 'private' (projection equal, private lines differ) or 'crash'."""
    key = json.dumps(doc, sort_keys=True) + obs
    if key not in healthy: healthy[key] = run(EXE, doc, obs)
    a, b = healthy[key], run(exe, doc, obs)
    if a[0] == b[0] and a[3] == b[3]: return ""
    if b[0] != a[0] or not b[1]: return "crash"
    return "public" if a[1][-1].get("projection") != b[1][-1].get("projection") else "private"
starts = [s["document"] for s in json.load(open(AUTHOR / "PAPER-STARTS.json"))]
FIRST_TEN = [17, 1, 10, 11, 18, 3, 15, 2, 12, 19]   # REPORT.md section 4, by the number of the start in PAPER-STARTS.json
grid = [(document(n, v, d, W, C)) for n, v, d in templates() for W in range(32, -1, -1) for C in range(8, -1, -1)]
if __name__ == "__main__":
    want = sys.argv[1:]; table = []
    OUT.mkdir(parents=True, exist_ok=True)
    for name, edits in P.items():
        if want and name not in want: continue
        exe = build(name, edits); by = {}
        for n, d in enumerate(starts, 1):
            for obs in ("ordinary", "linked-exact"):
                r = seen(exe, d, obs)
                if r: by.setdefault(r, set()).add(n)
        loud = by.get("public", set()) | by.get("crash", set()); quiet = by.get("private", set()) - loud
        line = f"{name:62} 22: public {sorted(loud) or '-'}{' (crash)' if by.get('crash') else ''} | private only {sorted(quiet) or '-'} | first ten: {'public' if loud & set(FIRST_TEN) else 'private' if quiet & set(FIRST_TEN) else 'NOT CAUGHT'}"
        if not loud and not quiet:
            hit = None
            with ThreadPoolExecutor(4) as ex:
                for k in range(0, len(grid), 200):
                    r = list(ex.map(lambda d: seen(exe, d, "linked-exact"), grid[k:k + 200]))
                    hits = [(d["start"], d["grant"], x) for d, x in zip(grid[k:k + 200], r) if x]
                    if hits: hit = hits[0]; break
            line += f" | grid: {hit if hit else 'NOT CAUGHT in ' + str(len(grid)) + ' runs'}"
        line += " | extra: " + (", ".join(f"{k} {seen(exe, d, 'linked-exact')}" for k, d in EXTRA.items() if seen(exe, d, "linked-exact")) or "-")
        print(line, flush=True)
