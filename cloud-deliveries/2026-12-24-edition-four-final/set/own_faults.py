"""The documents of ../docs/a_asked.py, g_gaps.py and h_rest.py, each against a fault made for it.   python3 own_faults.py STARTS.jsonl RECORDS.jsonl PART PARTS
One line for each fault: what it is, the document written for it, does it fail, how many of the first 552 fail, which other new documents fail."""
import sys
import closed, lab
P = "program.ml"
SAME = "let reference = if mixed then fresh_name () else begin"
FAULTS = [
 ("equal-value-formed-twice", "a number that was formed before gets no new name", [(P, SAME, "let reference = if mixed then (let old = References.fold (fun n v a -> match n with Formed _ when a = None && Core.id v = key -> Some n | _ -> a) (staged_numbers naturals).formed_digits None in let f = fresh_name () in Option.value old ~default:f) else begin")]),
 ("zero-computed-beside-zero-of-pool", "a formed zero is called the standing zero", [(P, SAME, "let reference = if mixed then (let f = fresh_name () in if B8.is_zero value then Canonical_zero else f) else begin")]),
 ("number-compared-with-itself formed-compared-with-itself", "one site in both places of `compare` is evaluated once", [(P, "        obtain 2 second [left_origin] (fun right ->\n          let right_origin = completed_operand env.d.name 2 (second,right) in\n          let source = obj [\"operands\",Json.Arr [left_origin;right_origin]] in\n          k (match op with", "        (if first = second && op = Compare then (fun f -> f left) else obtain 2 second [left_origin]) (fun right ->\n          let right_origin = completed_operand env.d.name 2 (second,right) in\n          let source = obj [\"operands\",Json.Arr [left_origin;right_origin]] in\n          k (match op with")]),
 ("empty-tuple-used-as-constant", "the empty tuple of the pool isn't found, the built-in one stands beside it", [(P, "let c_empty = builtin \"/builtin_pool\" (Tuple_header,[]) Builtin_empty\n    {header=Tuple_node 0; slots=[]; contribution=Some 1; empty=true; payload=None} in", "let c_empty = put Builtin_empty {header=Tuple_node 0; slots=[]; contribution=Some 1; empty=true; payload=None}; Builtin_empty in")]),
 ("empty-tuple-in-pool-not-used", "every value of the pool counts as used", [(P, "  List.iter (fun label -> ignore (install label)) reserved;\n", "  List.iter (fun label -> ignore (install label)) reserved;\n  List.iter (fun (label, _) -> ignore (install label)) s.pool;\n")]),
 ("rules-that-nobody-calls", "a literal of a definition that nobody calls uses nothing", [(P, "| _ -> ()) d.sites) s.definitions;\n  List.iter (fun label -> ignore (install label)) reserved;", "| _ -> ()) d.sites) (List.filter (fun d -> d.name = s.entry || List.exists (fun e -> List.exists (function _, Call ({label; _}, _) -> label = d.name | _ -> false) e.sites) s.definitions) s.definitions);\n  List.iter (fun label -> ignore (install label)) reserved;")]),
 ("written-case-number-equals-its-count", "a written case may have the number of its count", [(P, "           | Tag tag when Nat.compare alternative tag.count >= 0 ->\n             report", "           | Tag tag when Nat.compare alternative tag.count > 0 ->\n             report")]),
 ("pattern-number-equals-its-count", "a pattern may have the number of its count", [(P, "tag.count >= 0 ->\n                  [located_only \"pattern", "tag.count > 0 ->\n                  [located_only \"pattern")]),
 ("rule-that-is-never-tried", "the last rule is tried first", [(P, "attempt 0 [] rules", "attempt 0 [] (List.rev rules)")]),
 ("mul-not-under-prim-is-refused", "the reader takes [\"mul\",left,right]", [(P, "  | (\"add\" | \"sub\") as op when tuple_mode ->\n", "  | \"mul\" when e4_mode -> let _, (x, (y, ())) = unpack j three xs in let left = text x in let right = text y in Primitive (Mul, (left, right))\n  | (\"add\" | \"sub\") as op when tuple_mode ->\n")]),
 ("ruled-call-stopped-before-quote ruled-call-stopped-hold ruled-call-stopped-commit", "a stop of the schedule at a call by rules tells the selection too", [(P, "      with Stopped (_, _, visit) as stop ->\n", "      with Boundary _ as stop -> (match callee.shape with Ruled _ -> selection 1 [\"phase\", str \"WorkCheck\"; \"selection\", str \"unreached\"] | Plain _ -> ()); raise stop\n      | Stopped (_, _, visit) as stop ->\n")]),
 ("case-of-a-choice-declared-twice", "a constructor of a choice without a unique resolution is a ground of its own", [(P, "| Tag _ | No_count -> None)", "| No_count -> report \"undeclared-choice\" [] | Tag _ -> None)")]),
 ("stored-case-of-a-choice-declared-twice", "so is a stored one", [(P, "| Unavailable -> false\n                    | Undeclared -> true", "| Unavailable -> true\n                    | Undeclared -> true")]),
 ("length-of-a-case get-from-a-case get-at-a-case", "the header of a case says builtin_none, as in the older profiles", [(P, "| Case_node _ -> if e3 s.profile then [\"kind\",str \"case\"] else", "| Case_node _ -> if not (e3 s.profile) then [\"kind\",str \"case\"] else")]),
 ("pattern-without-child-meets-a-payload", "a pattern without a child fits any payload", [(P, "| _ -> Some (obj [\"payload_depth\", i (depth + 1); \"reason\", str \"non-empty-payload\"]))", "| _ -> None)")]),
 ("pattern-without-child-meets-the-empty-tuple", "a pattern without a child fits no payload", [(P, "| Tuple_node 0 -> None\n", "| Tuple_node 0 -> Some (obj [\"payload_depth\", i (depth + 1); \"reason\", str \"non-empty-payload\"])\n")]),
 ("bare-none-meets-a-rule", "a binding of a rule doesn't show the origin of a none without a payment", [(P, "| Structural (origin, Some _) -> [\"argument_origin\", origin]\n                      | _ -> []) @\n                     [ (_loom_ord5_280077_0)", "| Structural (origin, Some _) -> []\n                      | _ -> []) @\n                     [ (_loom_ord5_280077_0)")]),
 ("bare-none-is-analysed", "an analysis of a none without a payment shows no origin", [(P, "        let origin = match o.witness with Paid p -> paid_json p | Structural (origin, _) -> origin in\n        let subject_reference", "        let origin = match o.witness with Paid p -> paid_json p | Structural (origin, _) -> Json.Null in\n        let subject_reference")]),
 ("screen-under-a-tuple-of-a-rule", "the screen doesn't look under a tuple in a rule", [(P, "        | Tuple members -> List.iter mark members\n        | Case (_, _, _, payload) -> mark payload", "        | Tuple members -> ()\n        | Case (_, _, _, payload) -> mark payload")]),
 ("screen-under-a-case-of-a-rule", "the screen doesn't look under a case in a rule", [(P, "        | Tuple members -> List.iter mark members\n        | Case (_, _, _, payload) -> mark payload", "        | Tuple members -> List.iter mark members\n        | Case (_, _, _, payload) -> ()")]),
]


if __name__ == "__main__":
    listed = closed.new_documents(*sys.argv[1:3]); part, parts = map(int, sys.argv[3:5]); bad = 0
    for names, what, edits in FAULTS[part::parts]:
        ev, why = lab.build(lab.WORK / f"own{part}", [lab.replaced(*e) for e in edits])
        if not ev: print(names, what, "DOESN'T COMPILE", why[:300], sep="\t"); bad += 1; continue
        new, old = lab.seen_by(ev, listed), lab.seen_by(ev, lab.e4()); fail = all(n in new for n in names.split()); bad += not fail
        print(names, what, "fails" if fail else "DOESN'T FAIL: " + " ".join(n for n in names.split() if n not in new), len(old), " ".join(sorted(set(new) - set(names.split()))[:4]) + (f" and {len(new) - 4 - len(names.split())} more" if len(new) > 4 + len(names.split()) else ""), sep="\t", flush=True)
    sys.exit(bad > 0)
