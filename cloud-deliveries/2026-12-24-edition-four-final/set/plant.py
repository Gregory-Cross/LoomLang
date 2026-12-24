"""Each document of docs/v_later.py against a fault made for it, in a copy of the evaluator's sources.   python3 plant.py STARTS.jsonl RECORDS.jsonl
One line for each fault: the document, what is wrong, does it fail (it must), which documents of the set in LOOM_TREE fail beside it. LOOM_EV, LOOM_TREE, LOOM_WORK: see lab.py."""
import sys
import closed, lab
P, J = "program.ml", "json_in.ml"
FAULTS = [
 ("refuses-minus-zero", "the reader takes -0 for 0", [(J, "    | 'n' ->\n", "    | '-' when !pos + 1 < n && text.[!pos + 1] = '0' -> pos := !pos + 2; Json.Num Nat.zero\n    | 'n' ->\n")]),
 ("two-grounds-for-one-observer", "a faulty selection counts for ordinary too", [(P, 'if observer = "ordinary" then []\n  else\n    let definition, occurrence, visit = s.selection in', 'if observer = "" then []\n  else\n    let definition, occurrence, visit = s.selection in')]),
 ("two-grounds-for-one-observer", "a missing allowance hides a faulty selection", [(P, 'if observer = "ordinary" then []\n  else\n    let definition, occurrence, visit = s.selection in', 'if observer = "ordinary" || not (has_key "grant-presence" "C" s.grant) then []\n  else\n    let definition, occurrence, visit = s.selection in')]),
 ("screen-under-one-let", "the screen looks past two lets, but not past one", [(P, "          let inspect = function\n            | _, Call (callee, _) -> Some callee\n            | _, Length x -> check x; None", "          let check child = match site_node d child with\n            | Let (_, body) when (match site_node d body with Case_of _ -> true | _ -> false) -> ()\n            | _ -> check child in\n          let inspect = function\n            | _, Call (callee, _) -> Some callee\n            | _, Length x -> check x; None")]),
 ("stopped-in-a-branch-before-its-quote", "an analysis that has selected still counts as open", [(P, "pending_subjects := List.tl !pending_subjects;", "();")]),
 ("zero-shifted-by-300-digits", "the header of a number keeps its width in one byte", [(P, "let _loom_ord5_174754_1 = ((Nat.of_int b)) in\n                 Nat.add (_loom_ord5_174754_0)", "let _loom_ord5_174754_1 = ((Nat.of_int (b land 255))) in\n                 Nat.add (_loom_ord5_174754_0)")]),
 ("one-shifted-by-300-digits", "the power of a certified stop is kept in one byte", [(P, "plus = n a; power = b - 1 }", "plus = n a; power = (b - 1) land 255 }")]),
 ("03-div-computed-zero", "the sample is that of the first visit (this document of the older set has a selected second visit of one site in both places of a `prim`)", [(P, "Nat.equal selected_visit (Nat.of_int paid.p_visit) then", "paid.p_visit = 1 then")]),
]
if __name__ == "__main__":
    listed = closed.new_documents(*sys.argv[1:3]); bad = 0
    for i, (name, what, edits) in enumerate(FAULTS):
        ev, why = lab.build(lab.WORK / "later", [lab.replaced(*e) for e in edits])
        if not ev: print(name, what, "DOESN'T COMPILE", why[:600], sep="\t"); bad += 1; continue
        new, old = lab.seen_by(ev, listed), lab.seen_by(ev, lab.e4()); bad += name not in {**new, **old}
        print(name, what, "fails" if name in new or name in old else "DOESN'T FAIL", f"of the set {len([n for n in old])}", " ".join(sorted(set(new) - {name})[:5]), sep="\t", flush=True)
    sys.exit(bad > 0)
