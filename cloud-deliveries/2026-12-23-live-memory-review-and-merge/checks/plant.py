"""plant.py REPO scope|last WORK SEEDS [name...] : each fault alone into program.ml of a patched checkout, built, then compare.py's
comparison on drawn programs. Reports by how many programs it is seen. A fault that isn't seen is printed as SILENT."""
import shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent; repo, rule, work, seeds = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]).resolve(), int(sys.argv[4]); only = sys.argv[5:]
src = (repo / "reference/ocaml/src/program.ml").read_text(encoding="utf-8")
F = {   # name: (rules, [(old, new), ...])
 "refusal-counts-in-largest": ("sl", [("pending_amount := if affordable then amount else Nat.zero;", "if not affordable && Nat.compare amount !largest > 0 then largest := amount; pending_amount := if affordable then amount else Nat.zero;")]),
 "hold-counts-in-largest": ("sl", [("pending_amount := if affordable then amount else Nat.zero;", "if affordable && Nat.compare amount !largest > 0 then largest := amount; pending_amount := if affordable then amount else Nat.zero;")]),
 "stop-at-commit-not-in-largest": ("sl", [("if Nat.compare !pending_amount !largest > 0 then largest", "if stopped = None && Nat.compare !pending_amount !largest > 0 then largest")]),
 "live-before-construction": ("sl", [("        if construction_ok then\n          match live_check", "        if construction_ok || not (fst (live_check (if pair_check then qc else opened))) then\n          match live_check")]),
 "release-line-lost": ("sl", [("         fragment \"Release\" [\"pair\",released];\n         refuse \"LiveCheck\" \"live\"", "         refuse \"LiveCheck\" \"live\"")]),
 "jump-pays-room": ("sl", [("let opened = if limited && Option.is_none jump then room callee else 0 in\n    opens := opened;", "let opened = if limited && Option.is_none jump then room callee else 0 in\n    opens := (if limited then room callee else 0);")]),
 "jump-leaves-last-parameter": ("s", [("drop_below owners lowest (bound 0 lowest.older)", "drop_below owners lowest (max 0 (bound 0 lowest.older - 1))")]),
 "any-last-call-is-jump": ("sl", [("| Some _ as back when callee.name = env.d.name -> back", "| Some _ as back -> back")]),
 "entry-unchecked": ("sl", [("let opened = if limited then room entry else 0 in\n      opens := opened;", "let opened = if limited then room entry else 0 in\n      opens := 0;")]),
 "rule-body-not-whole": ("sl", [("(* The new activation of a jump returns to where the old one would have. *)", "let ruled_ = (match callee.shape with Ruled _ -> true | _ -> false) in"), ("let whole = if limited then Some return else None in\n    match callee.shape", "let whole = if limited && not ruled_ then Some return else None in\n    match callee.shape")]),
 "room-else-has-a-binder": ("sl", [("None -> 1 | Some body -> at body))", "None -> 1 | Some body -> 1 + at body))")]),
 "room-shared-child-once": ("sl", [("Primitive (_, (l, r)) -> children_of [l; r]", "Primitive (_, (l, r)) -> if l = r then at l else children_of [l; r]")]),
 "room-skips-get-index": ("sl", [("| Get (l, r) | Sum (l, r) | Subtract (l, r) | Primitive (_, (l, r)) -> children_of [l; r]", "| Get (l, _) -> at l | Sum (l, r) | Subtract (l, r) | Primitive (_, (l, r)) -> children_of [l; r]")]),
 "room-only-first-rule": ("sl", [("Ruled rules -> List.fold_left (fun n rule ->\n              max n", "Ruled rules -> List.fold_left (fun n rule -> if n > 0 then n else\n              max n")]),
 "fields-of-the-dead-stay": ("sl", [("owners.alive <- Nat.sub_trunc owners.alive b.cost;", "if b.parent = 0 then owners.alive <- Nat.sub_trunc owners.alive b.cost;")]),
 "repeated-field-retained-once": ("sl", [("Bodies.add id (n+1) counts) Bodies.empty children in", "Bodies.add id 1 counts) Bodies.empty children in")]),
 "deficit-without-growth": ("sl", [("\"deficit\",Json.Num (Nat.sub_trunc amount limit)", "\"deficit\",Json.Num (Nat.sub_trunc amount (Nat.add limit growth))")]),
 "unreached-says-work": ("sl", [("if axis = \"live\" then \"LiveCheck\" else \"WorkCheck\"); \"selection\"", "\"WorkCheck\"); \"selection\"")]),
 "ruled-return-keeps-room": ("sl", [("      rooms := !rooms - opened;\n", "      (match callee.shape with Ruled _ -> () | _ -> rooms := !rooms - opened);\n")]),
 "length-shares-equal": ("sl", [("(if limited then None else identify numbers key)", "identify numbers key")]),
 "compare-shares-equal": ("sl", [("if limited then false,fresh () else Index.intern index (key,slots) ~fresh", "Index.intern index (key,slots) ~fresh")]),
 "missing-L-is-no-ground": ("sl", [("(not (live s.profile) || List.mem_assoc \"L\" s.grant)", "true")]),
 "rooms-not-in-amount": ("sl", [("Nat.add (Nat.add values (Nat.of_int !rooms)) growth", "Nat.add values growth")]),
 "else-ends-nothing": ("l", [("last_read env (occurrence, Some (List.length (Branch_map.entries branches)));", "")]),
 "shared-child-of-add-forgotten": ("l", [("      obtain ~keep:(kept env first second) 1 first [] (fun left ->\n        let left_origin = completed_operand env.d.name 1 (first,left) in\n        obtain 2 second [left_origin] (fun right ->\n          let right_origin = completed_operand env.d.name 2 (second,right) in\n", "      obtain 1 first [] (fun left ->\n        let left_origin = completed_operand env.d.name 1 (first,left) in\n        obtain 2 second [left_origin] (fun right ->\n          let right_origin = completed_operand env.d.name 2 (second,right) in\n", 2)]),
 "shared-child-of-compare-forgotten": ("l", [("      obtain ~keep:(kept env first second) 1 first [] (fun left ->\n        let left_origin = completed_operand env.d.name 1 (first,left) in\n        obtain 2 second [left_origin] (fun right ->\n          let right_origin = completed_operand env.d.name 2 (second,right) in\n", "      obtain 1 first [] (fun left ->\n        let left_origin = completed_operand env.d.name 1 (first,left) in\n        obtain 2 second [left_origin] (fun right ->\n          let right_origin = completed_operand env.d.name 2 (second,right) in\n", 1)]),
 "keep-goes-into-the-callee": ("l", [("pending_construction = env.pending_construction; whole; keep = min_int } in\n      last_read inner (\"\", None);", "pending_construction = env.pending_construction; whole; keep = env.keep } in\n      last_read inner (\"\", None);")]),
 "keep-goes-into-a-rule": ("l", [("pending_construction = env.pending_construction; whole; keep = min_int } in\n             last_read inner (\"\", Some index);", "pending_construction = env.pending_construction; whole; keep = env.keep } in\n             last_read inner (\"\", Some index);")]),
 "keep-of-the-inner-operation-wins": ("l", [("if limited && first = second then List.length env.bindings else env.keep in", "if limited && first = second then List.length env.bindings else min_int in")]),
 "keep-one-too-low": ("l", [("if limited && first = second then List.length env.bindings else", "if limited && first = second then List.length env.bindings - 1 else")]),
 "unread-payload-stays": ("l", [("(if unread then [count] else []) @", "")]),
 "unread-rule-variable-stays": ("l", [("add key count (lazy (unread @ List.init below", "add key count (lazy ((if below > 0 then [] else unread) @ List.init below")]),
 "only-last-parameter-of-a-rule-ends": ("l", [("List.init below (fun n -> -1 - n)", "List.init (min 1 below) (fun n -> -1 - n)")]),
 "larger-set-thrown-away": ("l", [("if size > all_size then Depths.fold Depths.add all fresh, size + all_size", "if size > all_size then fresh, size")]),
 "ends-in-the-largest-branch-lost": ("l", [("if position = largest then descending others", "if position = largest then []")]),
 "subject-forgets-after": ("l", [("walk scope count subject (needed, both, both_size)", "walk scope count subject (needed, all, all_size)")]),
 "second-of-get-not-later": ("l", [("let between = walk scope count r after in\n            if l = r then between else walk scope count l between", "let between = walk scope count r after in\n            if l = r then between else let (_ : Depths.t * Depths.t * int) = walk scope count l after in between")]),
}
import os; LO = os.environ.get("LO", "0")
def one(name):
    rules, edits = F[name]; t = src
    if rule[0] not in rules: return None
    for a, b, *nth in edits:
        if nth:                                                   # the nth of several equal places
            i = -1
            for _ in range(nth[0]): i = t.index(a, i + 1)
            t = t[:i] + b + t[i + len(a):]; continue
        if t.count(a) != 1: return "%-36s PLACE FOUND %d TIMES" % (name, t.count(a))
        t = t.replace(a, b)
    w = work / (rule + "-" + name); shutil.rmtree(w, ignore_errors=True); r = w / "repo/reference"; r.mkdir(parents=True)
    shutil.copytree(repo / "reference/ocaml", r / "ocaml"); (r / "ocaml/src/program.ml").write_text(t, encoding="utf-8")
    p = subprocess.run([sys.executable, "-B", str(H / "build.py"), str(w / "repo"), str(w / "b")], capture_output=True, text=True)
    if p.returncode: return "%-36s NOT BUILT %s" % (name, (p.stdout + p.stderr)[-600:])
    p = subprocess.run([sys.executable, "-B", str(H / "compare.py"), str(w / "b/evaluator"), rule, LO, str(int(LO) + seeds), "--jobs", "1"], capture_output=True, text=True)
    shutil.rmtree(w); l = p.stdout.splitlines(); n = int(l[0].split(" in ")[1].split()[0]) if l else -1
    k = [x for x in l if x.startswith("Counter")]
    return "%-36s %s in %d of %d programs  %s" % (name, "seen  " if n > 0 else "SILENT", n, seeds, k[0][9:150] if k else "")
work.mkdir(exist_ok=True)
with ThreadPoolExecutor(3) as p:
    for l in p.map(one, only or F): l and print(l, flush=True)
