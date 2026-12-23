"""probes.py S OUTFOLDER : faults of this reader, each aimed at one document that loses nothing when it is taken away. Written before the run."""
import json, sys
from pathlib import Path
S, O = Path(sys.argv[1]), Path(sys.argv[2]); O.mkdir(exist_ok=True)
sch = '      let stopped = Option.map (fun cause ->\n        let stop = host_stop definition occurrence visit true cause in'
bd = 'else (let _loom_ord5_180649_0 = ((if (((left) < (right))) then 0 else 2)) in'
P = [
 ("no-other-member-in-the-program", "an unknown member of the program is accepted", [('  only ["entry"; "definitions"] program;\n', '')]),
 ("no-other-member-in-the-definition", "an unknown member of a definition is accepted", [('    only (["parameters"; "root"; "rules"; "sites"] @\n      (if guard_mode then ["conditions"; "result_check"] else [])) j;\n', '')]),
 ("binary-has-w-digits", "the width written beside binary digits isn't compared with them", [('if (((width) <> (Nat.of_int length))) then', 'if width_input.path = "" && (((width) <> (Nat.of_int length))) then')]),
 ("operand-of-compare-is-an-analysis", "the first operand of compare isn't looked at by the screen", [('            | _, (Primitive (_, (l,r)) | Get (l,r) | Sum', '            | _, Primitive (_, (_,r)) -> check r; None\n            | _, (Get (l,r) | Sum')]),
 ("operand-of-sub-is-an-analysis", "the first operand of sub isn't looked at by the screen", [(' | Get (l,r) | Sum (l,r) | Subtract (l,r)) ->\n                check l; check r; None', ' | Get (l,r) | Sum (l,r)) ->\n                check l; check r; None\n            | _, Subtract (_,r) -> check r; None')]),
 ("compare-33-digits-that-differ-at-digit-31", "a difference at digit 31 of wider numbers is taken for the other order", [(bd, 'else (let _loom_ord5_180649_0 = ((if (((left) < (right))) <> (j = 31 && a > 32) then 0 else 2)) in')]),
 ("compare-34-digits-that-differ-at-digit-32", "a difference at digit 32 is taken for the other order", [(bd, 'else (let _loom_ord5_180649_0 = ((if (((left) < (right))) <> (j = 32) then 0 else 2)) in')]),
 ("compare-65-digits-that-differ-at-digit-63", "a difference at digit 63 is taken for the other order", [(bd, 'else (let _loom_ord5_180649_0 = ((if (((left) < (right))) <> (j = 63) then 0 else 2)) in')]),
 ("compare-66-digits-that-differ-at-digit-64", "a difference at digit 64 is taken for the other order", [(bd, 'else (let _loom_ord5_180649_0 = ((if (((left) < (right))) <> (j = 64) then 0 else 2)) in')]),
 ("prices-of-compare", "of two equal numbers wider than one digit the order says greater", [('      if (((j) < (0))) then 1,Json.Null', '      if (((j) < (0))) then (if a = 3 then 2 else 1),Json.Null')]),
 ("context-names-choices-in-byte-order", "choices are ordered without regard to upper and lower case", [('List.stable_sort (fun (x,_) (y,_) -> String.compare x y) declarations', 'List.stable_sort (fun (x,_) (y,_) -> String.compare (String.lowercase_ascii x) (String.lowercase_ascii y)) declarations')]),
 ("reader-no-escapes", "an escaped quotation mark or stroke is read; other escapes are refused", [("      if text.[!pos] = '\\\\' then fail path \"escape sequences are not accepted\";", "      if text.[!pos] = '\\\\' then (if !pos+1 < n && (text.[!pos+1] = '\"' || text.[!pos+1] = '\\\\') then incr pos else if !pos+1 < n && text.[!pos+1] <> 'u' then () else fail path \"escape sequences are not accepted\");")], "json_in.ml"),
 ("stop-commit-at-call", "a stop after the commit of a call is not taken", [(sch, sch.replace('Option.map (fun cause ->', 'Option.map (fun cause ->', 1)), ('        cause,stop) (scheduled definition occurrence visit true) in', '        cause,stop) (if kind = "call" then None else scheduled definition occurrence visit true) in')]),
 ("stop-commit-at-local", "a stop after the commit of a local read is not taken", [('        cause,stop) (scheduled definition occurrence visit true) in', '        cause,stop) (if kind = "local" then None else scheduled definition occurrence visit true) in')]),
 ("a-literal-names-an-entry", "a literal outside the pool is not looked for in a definition other than the entry", [('((has_key "literal-target" (_loom_ord4_77480_0) (_loom_ord4_77480_1)))) then', '((has_key "literal-target" (_loom_ord4_77480_0) (_loom_ord4_77480_1)))) && d.name = s.entry then')]),
 ("a-call-has-no-argument-too-many", "a call with too many arguments is accepted", [('if (((count) <> (expected))) then\n          (let _loom_ord4_77990_0', 'if (((count) < (expected))) then\n          (let _loom_ord4_77990_0')]),
 ("report-head-arity", "a head with too many patterns gives no ground", [('            if (((count) = (expected))) then []\n            else [(let _loom_ord4_124450_0', '            if (((count) >= (expected))) then []\n            else [(let _loom_ord4_124450_0')]),
 ("pool-numeral-and-binary-are-one-content", "two equal naturals in the pool are accepted", [('       | Some _, Written_natural _ -> fail (Input.path "/pool" r)', '       | Some _, Written_natural _ when false -> fail (Input.path "/pool" r)'), ('             if Hashtbl.mem contents descriptor then', '             if (match descriptor with Written_natural _ -> false | _ -> true) && Hashtbl.mem contents descriptor then')]),
 ("canonical-is-K0", "only the label for hash is held to H0", [('(word descriptors "canonical" <> "K0" || word descriptors "hash" <> "H0")', '(word descriptors "hash" <> "H0")')]),
 ("hash-is-H0", "only the label for canonical is held to K0", [('(word descriptors "canonical" <> "K0" || word descriptors "hash" <> "H0")', '(word descriptors "canonical" <> "K0")')]),
 ("names-of-a-length-the-document-has", "a tuple whose slots hold one reference twice is formed once (its second formation shares the name)", [('                 if mixed then false,fresh_name () else Index.intern index key ~fresh:fresh_name', '                 if mixed && (match slots with [a;b] -> a = b | _ -> false) then Index.intern (fork_index false) key ~fresh:fresh_name else if mixed then false,fresh_name () else Index.intern index key ~fresh:fresh_name')]),
 ("names-of-tuples-with-the-same-parts-in-another-order", "a tuple of two different literals shares the name of one with the same parts in another order", [('                 if mixed then false,fresh_name () else Index.intern index key ~fresh:fresh_name', '                 if mixed && kind = "tuple" && List.length slots = 2 && List.for_all (fun (_, o) -> match o.reference with Formed _ -> false | _ -> true) completed then Index.intern (fork_index false) (key_header, List.sort compare slots) ~fresh:fresh_name else if mixed then false,fresh_name () else Index.intern index key ~fresh:fresh_name')]),
 ("the-selection-names-a-definition-too", "the sample is taken at the site's name in any definition", [('      if definition = selected_definition && occurrence = selected_occurrence\n', '      if occurrence = selected_occurrence\n')]),
 ("two-grounds-two-analyses-in-one-definition", "a duplicate declared analysis fault in one definition is kept once", []),
]
for n, (doc, title, edits, *f) in enumerate(P, 1):
    if not edits: continue
    f = f[0] if f else "program.ml"; t = (S/"ref-decided-src"/f).read_bytes().decode()
    for a, b in edits:
        if a == b: continue
        assert t.count(a) == 1, (doc, t.count(a), a[:70]); t = t.replace(a, b)
    json.dump(dict(key="Q%02d" % n, side="evaluator", names="decided", title=title, given=["probe/"+doc], texts={f: t}), open(O/("evaluator-Q%02d.json" % n), "w"))
