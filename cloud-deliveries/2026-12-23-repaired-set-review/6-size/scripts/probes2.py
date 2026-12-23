"""probes.py S OUTFOLDER : faults of this reader, each aimed at one document that loses nothing when it is taken away. Written before the run."""
import json, sys
from pathlib import Path
S, O = Path(sys.argv[1]), Path(sys.argv[2]); O.mkdir(exist_ok=True)
sch = '      let stopped = Option.map (fun cause ->\n        let stop = host_stop definition occurrence visit true cause in'
bd = 'else (let _loom_ord5_180649_0 = ((if (((left) < (right))) then 0 else 2)) in'
P = [
 ("reader-no-escapes", "an escape by the number of a character is taken as it is written", [("      if text.[!pos] = '\\\\' then fail", "      if text.[!pos] = '\\\\' && not (!pos+1 < n && text.[!pos+1] = 'u') then fail")], "json_in.ml"),
 ("reader-64-open-containers", "the bound of open containers is 63", [("let depth_bound = 64", "let depth_bound = 63")], "json_in.ml"),
 ("stop-target-is-not-a-let", "a stop at a let is accepted (it is never reached)", [("              | Some (Let _ | Case_of _ | For _) -> `Structural\n", "              | Some (Let _) when (match s.intervention with Some t -> let a,b,_ = t.target in a = name && b = occurrence | None -> false) -> `Priced\n              | Some (Let _ | Case_of _ | For _) -> `Structural\n")]),
 ("a-dead-rule-body-reads-an-unbound-local", "an unbound local is let through in a body that no run selects", [("         | [] -> (let _loom_ord4_77099_0", "         | [] when (match d.shape with Ruled ({patterns;_} :: rest) when List.for_all (function Var _ -> true | _ -> false) patterns -> List.exists (fun r -> r.body = occurrence) rest | _ -> false) -> Hashtbl.replace resolved occurrence (Parameter_of (d.name, List.hd d.parameters))\n         | [] -> (let _loom_ord4_77099_0")]),
 ("two-grounds-two-analyses-in-one-definition", "of the coverage grounds in one definition only the first counts", [("             range @ repeated @ coverage)", "             let coverage = if coverage <> [] && Hashtbl.mem covered_once d.name then [] else (if coverage <> [] then Hashtbl.replace covered_once d.name (); coverage) in\n             range @ repeated @ coverage)"), ("  let analyses =\n    List.concat_map (fun d ->", "  let covered_once = Hashtbl.create 4 in\n  let analyses =\n    List.concat_map (fun d ->")]),
 ("three-grounds-a-repeated-number-out-of-range", "a repeated number out of range gives one ground for its range", [("                 if Nat.compare alternative choice.c_count >= 0\n                 then Some (at \"branch-number-out-of-range\"", "                 if Nat.compare alternative choice.c_count >= 0 && not (List.exists (fun (p, a, _) -> p < position && Nat.equal a alternative) numbered)\n                 then Some (at \"branch-number-out-of-range\"")]),
 ("names-of-a-length-the-document-has", "a length takes the name of an equal number of the document", None),
 ("the-selection-names-a-definition-too", "the sample is taken at the site's name in any definition", [("    if paid.p_definition=selected_definition && paid.p_occurrence", "    if paid.p_occurrence")]),
]
for n, (doc, title, edits, *f) in enumerate(P, 1):
    if not edits: continue
    f = f[0] if f else "program.ml"; t = (S/"ref-decided-src"/f).read_bytes().decode()
    for a, b in edits:
        if a == b: continue
        assert t.count(a) == 1, (doc, t.count(a), a[:70]); t = t.replace(a, b)
    json.dump(dict(key="R%02d" % n, side="evaluator", names="decided", title=title, given=["probe/"+doc], texts={f: t}), open(O/("evaluator-R%02d.json" % n), "w"))
