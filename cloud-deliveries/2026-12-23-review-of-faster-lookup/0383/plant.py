"""Builds a copy of the evaluator with my faults, one at a time chosen by the environment variable LOOM_FAULT (empty: none).
usage: plant.py BUILT_REFERENCE_DIR NEW_DIR"""
import shutil, subprocess, sys
from pathlib import Path
F = [  # name, old text, new text; every old text occurs exactly once
 ("noelse", "| Case_node tag when tag.choice_token = choice.c_token ->\n          (* The branch map", "| Case_node tag when tag.choice_token = choice.c_token && not (flt \"noelse\" && Branch_map.find branches tag.alternative = None) ->\n          (* The branch map"),
 ("builtin", "| Case_node tag when tag.choice_token = choice.c_token && not (", "| Case_node tag when tag.choice_token = choice.c_token && not (flt \"builtin\" && choice.c_token < 3) && not ("),
 ("armpos", "             let payload = slot_of o.reference 1 in\n             let binder", "             let payload = slot_of o.reference 1 in\n             let shown = if flt \"armpos\" then position + 1 else position in\n             let binder"),
 ("armpos", 'let _loom_ord5_266065_1 = ("position", i position) in', 'let _loom_ord5_266065_1 = ("position", i shown) in'),
 ("getfirst", "let result = slot_of first (n+1) in", "let n = if flt \"getfirst\" then 0 else n in let result = slot_of first (n+1) in"),
 ("carry", "      carry := cell lsr 1;\n      keep index (cell land 1)", "      carry := if flt \"carry\" && index >= 4 then 0 else cell lsr 1;\n      keep index (cell land 1)"),
 ("lowfirst", "      let order,difference = visit (a-1) in order,", "      let rec up j = if j >= a then 1,Json.Null else let left = read 1 j \"compare\" in let right = read 2 j \"compare\" in\n        if left = right then up (j+1) else (if left < right then 0 else 2), i j in\n      let order,difference = if flt \"lowfirst\" then up 0 else visit (a-1) in order,"),
 ("nohit", "    match query index key with\n    | Some reference -> true, reference\n    | None ->\n      let reference = fresh ()", "    match query index key with\n    | Some reference when not (flt \"nohit\" && snd key <> []) -> true, reference\n    | _ ->\n      let reference = fresh ()"),
 ("third", "(Nat.add total (Nat.of_int (j + 1)))", "(Nat.add total (Nat.of_int (if flt \"third\" && j > 2 then j else j + 1)))"),
 ("args2", "Parameter_of (target,p),Parameter (o.reference,ordinal)) callee.parameters completed in", "Parameter_of (target,p),Parameter (((if flt \"args2\" then snd (List.hd completed) else o).reference),ordinal)) callee.parameters completed in"),
 ("act3", "w.activation_id <- w.activation_id+1;", "w.activation_id <- (if flt \"act3\" then min 2 (w.activation_id+1) else w.activation_id+1);"),
 ("cutorder", "@ [cause]))\n      !pending_subjects", "@ [cause]))\n      (if flt \"cutorder\" then List.rev !pending_subjects else !pending_subjects)"),
 ("ruleprefix", '("bound_at_prefix", i paid.p_ordinal)', '("bound_at_prefix", i (if flt "ruleprefix" then paid.p_ordinal - 1 else paid.p_ordinal))'),
 ("unreached", '| Ruled _ -> selection visit ["phase", str "WorkCheck"', '| Ruled _ when flt "unreached" -> ()\n         | Ruled _ -> selection visit ["phase", str "WorkCheck"'),
 ("sample", '| None -> zero, Core.available a in\n      ["available"', '| None -> zero, Core.available a in\n      let available = if flt "sample" && selected_occurrence <> "entry" then Core.available a else available in\n      ["available"'),
 ("subrange", "else if (((a) = (b))) then Range (1, max 1 (a - 1))", "else if (((a) = (b))) then Range (1, if flt \"subrange\" && a > 2 then a else max 1 (a - 1))"),
 ("deeptag", "| Case_node tag when tag.token = expected.token ->\n", "| Case_node tag when tag.token = expected.token || (flt \"deeptag\" && depth > 0) ->\n"),
]
if __name__ == "__main__":
    src, dst = map(Path, sys.argv[1:3]); shutil.copytree(src, dst); p = dst / "program.ml"; s = p.read_text()
    for name, a, b in F:
        assert s.count(a) == 1, (name, s.count(a)); s = s.replace(a, b)
    p.write_text('let flt = let f = try Sys.getenv "LOOM_FAULT" with Not_found -> "" in fun s -> f = s\n' + s)
    for m in ("program", "admission", "driver"):
        for f in ([m + ".mli"] if (dst / (m + ".mli")).exists() else []) + [m + ".ml"]:
            subprocess.run(["ocamlopt", "-open", "Compat", "-w", "-a", "-c", f], cwd=dst, check=True)
    subprocess.run(["ocamlopt", "-o", "ref", "compat.cmx"] + [m + ".cmx" for m in "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()], cwd=dst, check=True)
    print("built with", len({n for n, *_ in F}), "faults")
