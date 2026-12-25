#!/usr/bin/env python3
"""plant.py BUILD NEW_FOLDER    Plants each breach of the nine rules in a copy of the reference evaluator that
reference/ocaml/linux-quickstart.py has built in BUILD, and compiles it: NEW_FOLDER/<name>/evaluator. Needs ocamlopt (4.14 was used)."""
import pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

FAILED = '''    | Failed (definition, arguments) ->
      propagate "failure"'''
EMPTY = '''  Index.close index;
  (values,index,Some {c_empty;c_none}),p'''
DIRECT = '''  let direct wanted = List.exists (fun l -> wanted (List.assoc l s.pool))
    (reserved @ List.filter_map (fun h -> lookup_key "b8-offered-root" h s.admissions) s.offered
     @ List.concat_map (fun d -> List.filter_map (function _, Literal l -> Some l | _ -> None) d.sites) s.definitions) in
'''
BODY = "body (if mixed then (fun result -> leave_scope 1; k result) else k)"
OWN = '''body (fun result -> leave_scope 1; k (match result.witness with
                 | Structural (%s, Some %s) -> { result with witness = Structural (%s, Some %s) }
                 | _ -> result))'''
MINE = '''(obj ["activation", i env.activation; "visit", i visit; "definition", str env.d.name; "occurrence", str occurrence; "origin", str "Q-CaseNone"; "site", str site])'''
# number of the rule, name, edits. An edit is (old, new)
PLANTS = [
    (1, "redeclared-keeps-count", [("    | _ -> Unavailable)", "    | c :: _, _ -> Resolved c | _ -> Unavailable)")]),
    (2, "count-is-no-content", [("Written_case (choice,Nat.to_decimal count,", 'Written_case (choice,"",')]),
    (3, "no-bound-of-visits", [("if !steps > walk_bound then begin", "if false then begin")]),
    (3, "number-is-no-visit", [("                incr steps;\n                if !steps", "                (match Hashtbl.find entries r with Nat_entry _ -> () | _ -> incr steps);\n                if !steps")]),
    (4, "empty-tuple-inside-unused", [(EMPTY, DIRECT + '''  let c_empty = if direct (function Tuple_entry [] -> true | _ -> false) || c_empty = Builtin_empty then c_empty else begin
    put Builtin_empty {header=Tuple_node 0; slots=[]; contribution=Some 1; empty=true; payload=None}; Builtin_empty end in
''' + EMPTY)]),
    (4, "none-inside-unused", [(EMPTY, DIRECT + '''  let c_none = if direct (function Case_entry ("option",_,n,_,_) -> Nat.equal n Nat.zero | _ -> false) || c_none = Builtin_none then c_none else begin
    put Builtin_none {header=Case_node s.none_tag; slots=[c_empty]; contribution=Some 1; empty=false; payload=None}; Builtin_none end in
''' + EMPTY)]),
    (5, "outer-analysis-gives-origin", [(BODY, OWN % ("_", "p", MINE, "p"))]),
    (5, "outer-subject-pays", [(BODY, OWN % ("origin", "_", "origin", "(paid_of o)"))]),
    (6, "origin-at-depth-0-only", [('| Structural (origin, Some _) -> ["argument_origin", origin]', '| Structural (origin, Some _) when depth = 0 -> ["argument_origin", origin]')]),
    (7, "unmatched-cuts-subjects", [(FAILED, FAILED.replace("      propagate", '      subjects_cut ("stop", obj ["definition", str definition]);\n      propagate'))]),
    (8, "position-after-sorting", [('''             let binder = Branch_of (env.d.name, occurrence, position) in
''', '''             let binder = Branch_of (env.d.name, occurrence, position) in
             let position = List.length (List.filter (fun (_, a, _) -> Nat.compare a tag.alternative < 0) (Branch_map.entries branches)) in
''')]),
    (8, "position-after-sorting-in-report", [("              if e3 s.profile then located_only detail (locus ())", '''              if e3 s.profile then
                let position = List.length (List.filter (fun (p, a, _) -> let c = Nat.compare a alternative in c < 0 || (c = 0 && p < position)) numbered) in
                located_only detail (locus ())''')]),
    (9, "both-places-two-grounds", [('''  let constructors =
    List.concat_map (fun d ->
      List.filter_map (fun (occurrence, n) ->
''', '''  let constructors =
    List.concat_map (fun d ->
      List.concat_map (fun (occurrence, n) -> (function None -> [] | Some f ->
          if List.exists (function _, Primitive (_, (l, r)) -> l = occurrence && r = occurrence | _ -> false) d.sites then [f; f] else [f]) (
'''), ('''           | Tag _ | No_count -> None)
        | _ -> None)
''', '''           | Tag _ | No_count -> None)
        | _ -> None))
''')]),
]


def build(base, out, plant):
    _, name, edits = plant
    folder = out / name
    shutil.copytree(base, folder)
    source = folder / "program.ml"
    text = source.read_text(encoding="utf-8")
    for old, new in edits:
        if text.count(old) != 1: raise SystemExit("%s: its place is there %d times" % (name, text.count(old)))
        text = text.replace(old, new)
    source.write_text(text, encoding="utf-8")
    units = "compat nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
    for words in (*(["-open", "Compat", "-c", u + ".ml"] for u in ("program", "admission", "driver")), ["-o", "evaluator"] + [u + ".cmx" for u in units]):
        p = subprocess.run(["ocamlopt", *words], cwd=folder, capture_output=True, text=True)
        if p.returncode: raise SystemExit("%s: %s" % (name, p.stderr[-1500:]))
    return name


def main():
    base, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    out.mkdir()
    with ThreadPoolExecutor(3) as pool:
        for name in pool.map(lambda p: build(base, out, p), PLANTS): print("built", name)


if __name__ == "__main__": main()
