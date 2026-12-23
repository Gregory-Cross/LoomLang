"""Plants one fault at a time in a scratch copy of the reference evaluator and records which documents show it.
python3 -B faults.py BUILD_DIR SCRATCH BANK_DIR REPO [NAME...]   BUILD_DIR: a finished build (staged sources, .cmx) of build_reference.sh, whose
check against the locks is left out for the faulty copies. Writes SCRATCH/kills.json; kills.py makes the tables.
Shown visibly: exit, projection, debits or number of events differ (all that 0308 compares). Shown in the record: exit or any byte of stdout differs.
Bounds: 10 s a run (a run that reaches it counts as shown), 2 processes, linked-exact observer (it has every line of ordinary and the sample)."""
import hashlib, json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import model
F = {   # name: (what, [(old text, new text)]); each old text must stand once, or as often as a number says
"P1": ("add pays without the carry place", [("max left_width right_width + 1 else left_width in", "max left_width right_width else left_width in")]),
"P2": ("sub reserves the wider operand", [("max left_width right_width + 1 else left_width in", "max left_width right_width + 1 else max left_width right_width in")]),
"P3": ("p from a+b+1", [("Nat.bits (Nat.of_int (2 * (a + b + 2)))", "Nat.bits (Nat.of_int (2 * (a + b + 1)))")]),
"P4": ("equal-width compare without its scan price", [("then Nat.add Nat.one (scale 2 (Nat.of_int a)) else Nat.one in", "then Nat.one else Nat.one in")]),
"P5": ("wrong-kind and outside get count an index as one", [("(Nat.of_int amount) (Nat.of_int width)) Nat.one in", "(Nat.of_int amount) (Nat.of_int (match tag, other with Tuple_node j, Natural_node when Nat.compare (natural_of_id (Core.id (digits numbers index_reference))) (Nat.of_int j) < 0 -> width | _ -> 1))) Nat.one in")]),
"P6": ("length pays one digit", [("let q = Nat.add Nat.one size, size in", "let q = Nat.add Nat.one Nat.one, Nat.one in")]),
"P7": ("a tuple constructs j", [("_loom_ord5_286342_1 = (Nat.of_int (j + 1))", "_loom_ord5_286342_1 = (Nat.of_int j)")]),
"P8": ("a case works h+1", [("else Nat.add total (Nat.of_int 2), Nat.of_int 2", "else Nat.add total (Nat.of_int 1), Nat.of_int 2")]),
"P9": ("a none contributes zero", [("if unit_cases s || legacy_none () then Some 1 else None", "if legacy_none () then Some 0 else Some 1")]),
"P10": ("a ruled call pays two", [("~q:one ~quote:[quote_field]", "~q:(match callee.shape with Ruled _ -> Nat.of_int 2, Nat.zero | _ -> one) ~quote:[quote_field]")]),
"V1": ("carry lost at place 2", [("carry := cell lsr 1;", "carry := if index = 2 then 0 else cell lsr 1;")]),
"V2": ("sub drops right digits past the left width", [("let right = if (((index) < (b))) then read 2 index else 0 in\n      let cell = left - right", "let right = if index < b && index < a then read 2 index else 0 in\n      let cell = left - right")]),
"V3": ("sub with its operands exchanged", [("    let naturals = Option.get (current ()).nums in\n    let definition = env.d.name in", "    let naturals = Option.get (current ()).nums in\n    let left, right = if adding then left, right else right, left in\n    let definition = env.d.name in")]),
"V4": ("unequal widths ordered the wrong way", [("(if (((a) < (b))) then 0 else 2)", "(if (((a) < (b))) then 2 else 0)")]),
"V5": ("equal widths ordered the wrong way", [("(if (((left) < (right))) then 0 else 2)", "(if (((left) < (right))) then 2 else 0)")]),
"V6": ("compare never reads place zero", [("if (((j) < (0))) then 1,Json.Null", "if j < 1 then 1,Json.Null")]),
"V7": ("equal gives order.0", [("if (((j) < (0))) then 1,Json.Null", "if (((j) < (0))) then 0,Json.Null")]),
"V8": ("the last field is outside", [("Some n -> n < arity | None -> false", "Some n -> n < arity - 1 | None -> false")]),
"V9": ("an index as wide as the arity is outside", [("(Nat.bits (Nat.of_int arity)) > 0", "(Nat.bits (Nat.of_int arity)) >= 0")]),
"V10": ("fields counted from the end", [("slot_of first (n+1)", "(match header_of first with Tuple_node j -> slot_of first (j-n) | _ -> assert false)"), (".children.(n) in", ".children.(Array.length (Bodies.find container.body_id owners.bodies).children-1-n) in")]),
"V11": ("digits from place 4 on lost in add", [("let left = if (((index) < (a))) then read 1 index else 0 in\n      let right = if (((index) < (b))) then read 2 index else 0 in\n      let cell = left + right", "let left = if index < a && index < 4 then read 1 index else 0 in\n      let right = if index < b && index < 4 then read 2 index else 0 in\n      let cell = left + right")]),
"A1": ("an outside subject of the same count is taken as the choice", [("tag.choice_token = choice.c_token", "Nat.equal tag.count choice.c_count")]),
"A2": ("analysis visits stay 1", [("let next = Int64.succ n in", "let next = 1L in")]),
"A3": ("origin left out at a call's quote", [("| Structural (origin, Some _) -> [\"origin\",origin]\n", "| Structural (_, Some _) -> []\n")]),
"A4": ("let's bound_at_prefix one too high", [("(\"bound_at_prefix\", i prefix)", "(\"bound_at_prefix\", i (prefix+1))")]),
"A5": ("branch's bound_at_prefix one too high", [("_loom_ord5_265415_4 = (\"bound_at_prefix\", i (prefix ()))", "_loom_ord5_265415_4 = (\"bound_at_prefix\", i (prefix () + 1))")]),
"A6": ("cuts of nested subjects outer first", [("(ledger () @ identity @ [cause]))\n      !pending_subjects", "(ledger () @ identity @ [cause]))\n      (List.rev !pending_subjects)")]),
"A7": ("a failure writes subject cuts", [("| Failed (definition, arguments) ->\n", "| Failed (definition, arguments) ->\n      subjects_cut (\"stop\", Json.Null);\n")]),
"R1": ("a head compares the number and not the choice", [("Case_node tag when tag.token = expected.token", "Case_node tag when Nat.equal tag.alternative expected.alternative")]),
"R2": ("a head tests only the outermost constructor", [("Case_node tag when tag.token = expected.token", "Case_node tag when depth > 0 || tag.token = expected.token")]),
"R3": ("any tuple is an empty payload", [("| Tuple_node 0 -> None", "| Tuple_node _ -> None")]),
"R4": ("any payload is empty", [("| _ -> Some (obj [\"payload_depth\", i (depth + 1); \"reason\", str \"non-empty-payload\"])", "| _ -> None")]),
"R5": ("heads look at positions 1 and 2 only", [("(match matches position 0 p argument argument.reference body with", "(match (if position > 2 && (match p with Var _ -> false | _ -> true) then None else matches position 0 p argument argument.reference body) with")]),
"R6": ("failure names its arguments in reverse", [("raise (Failed (target, references))", "raise (Failed (target, List.rev references))")]),
"R7": ("failure names the caller", [("raise (Failed (target, references))", "raise (Failed (env.d.name, references))")]),
"R8": ("rejected heads listed in reverse", [("\"rejected\", Json.Arr (List.rev rejected)", "\"rejected\", Json.Arr rejected", 2)]),
"R9": ("no line for an unreached head choice", [("| Ruled _ -> selection visit [\"phase\", str \"WorkCheck\"; \"selection\", str \"unreached\"]", "| Ruled _ -> ()")]),
"R10": ("no head is tried after the first", [("attempt (index + 1) (candidate :: rejected) rest", "attempt (index + 1) (candidate :: rejected) []")]),
"M1": ("both axes short reports construction", [("refuse \"work\" check quoted view", "refuse (if Nat.compare qc bc > 0 then \"construction\" else \"work\") check quoted view")]),
"M2": ("exact construction funding refused", [("Nat.compare qc bc <= 0", "Nat.compare qc bc < 0", 2)]),
"M3": ("class of a deficit from its least member", [("if (((most) = (Nat.zero))) then \"sufficient\"", "if (((least) = (Nat.zero))) then \"sufficient\"")]),
"M4": ("widths of an equal-width sub up to a", [("then Range (1, max 1 (a - 1))", "then Range (1, a)")]),
"M5": ("one width for every equal-width add", [("       (((a) >= (2)))\n    then Either (m + 1, m + 1)", "       a >= 1\n    then Either (m + 1, m + 1)")]),
"N1": ("a computed number finds no equal one", [("let found = identify naturals key in", "let found = None in")]),
"N2": ("a formation finds no equal one", [("| Some reference -> true, reference\n    | None ->\n      let reference = fresh ()", "| Some reference when false -> true, reference\n    | _ ->\n      let reference = fresh ()")]),
"N3": ("a measured length finds no equal one", [("match identify numbers key with", "match None with")]),
"O1": ("sample at the last visit", [("Nat.equal selected_visit (Nat.of_int paid.p_visit)", "true")]),
"O2": ("sample before the debit", [("w.selected <- Some (q, Core.available a)", "w.selected <- Some (q, plus (Core.available a) q)")]),
"O3": ("no comma between fields", [("if pos > 1 then Buffer.add_char b ',';", "")]),
"B1": ("the screen does not look through lets", [("| Let (_, body) -> check body\n", "| Let (_, _) -> ()\n")]),
"B2": ("the screen looks at the first operand only", [("check l; check r; None", "check l; None")]),
"B3": ("the screen also refuses call arguments", [("| _, Call (callee, _) -> Some callee\n            | _, Length x", "| _, Call (callee, args) -> List.iter check args; Some callee\n            | _, Length x")]),
"B4": ("an incomplete coverage is not counted", [("((Nat.compare (count) (expected) < 0))", "(false && Nat.compare count expected < 0)")]),
"B5": ("a3a-pair is not known", [("let e3 = function \"a3a-pair\" | \"a3b-pair\" -> true", "let e3 = function \"a3b-pair\" -> true")]),
"B6": ("a stop after commit is reported as before", [("\"after\",str \"commit\";", "\"after\",str \"hold\";")]),
"B7": ("a shared operand is refused", [("when e3 s.profile && l = r ->", "when false && l = r ->")]),
}
# Added after the first tables were seen: P9 planted nothing (edition 3 never asks `empty` there), so P9b; and faults that need a form in a place,
# which the author's criterion is made for.
F.update({
"P9b": ("a none contributes zero to a tuple or case", [("(Nat.add total (Nat.of_int width)) empty rest)", "(Nat.add total (Nat.of_int (match constants with Some c when o.reference = c.c_none -> 0 | _ -> width))) empty rest)")]),
"X1": ("a let as call argument has no supplier", [("| Let (_,body) -> supplying body\n", "| Let (_,_) -> [site]\n")]),
"X2": ("an else as call argument has no supplier", [("(match otherwise with None -> [] | Some body -> supplying body)", "[]")]),
"X3": ("a subject as call argument has no supplier", [("supplying subject @\n", "")]),
"X4": ("no pending argument from position 3 on", [("let inner = { env with pending_arguments = env.pending_arguments @ [pending] } in", "let inner = if position > 2 then env else { env with pending_arguments = env.pending_arguments @ [pending] } in")]),
"X5": ("a rule body forgets the pending formations", [("pending_construction = env.pending_construction }\n               rule.body", "pending_construction = [] }\n               rule.body")]),
"X6": ("the finished fields of a pending formation in reverse", [("Json.Arr (shown (List.rev reversed))", "Json.Arr (shown reversed)")]),
"X7": ("a third field's contribution is one", [("(Nat.add total (Nat.of_int width)) empty rest)", "(Nat.add total (Nat.of_int (if position > 2 then 1 else width))) empty rest)")]),
})
def documents(bank, repo): return [("bank/" + d["start"], d) for d in model.banks(bank)] + list(model.own(repo))
def one(ref, d):
    b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    try: p = subprocess.run([ref, d["batch"] + "/" + d["start"], "linked-exact", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=10)
    except subprocess.TimeoutExpired: return None
    return p.returncode, p.stdout
def seen(r):
    if r is None: return "timeout"
    w = c = n = 0; proj = None
    for l in r[1].splitlines():
        try: j = json.loads(l)
        except ValueError: return "broken"
        if j["kind"] == "private-event": w += j["event_debit"][0]; c += j["event_debit"][1]; n += "commit" in j["terminal"]
        elif j["kind"] != "private-structure": proj = j.get("projection", j.get("report"))
    return [r[0], w, c, n, proj]
def build(src, out, edits):
    if out.exists(): shutil.rmtree(out)
    shutil.copytree(src, out); p = out / "program.ml"; t = p.read_text(encoding="utf-8")
    for old, new, *k in edits:
        assert t.count(old) == (k[0] if k else 1), (old, t.count(old)); t = t.replace(old, new)
    p.write_text(t, encoding="utf-8")
    mods = ["program", "admission", "driver"]
    for m in mods: subprocess.run(["ocamlopt", "-open", "Compat", "-w", "-a", "-c", m + ".ml"], cwd=out, check=True)
    subprocess.run(["ocamlopt", "-o", "ref"] + [m + ".cmx" for m in "compat nat json json_in probe_switch core resolved_graph arithmetic".split() + mods], cwd=out, check=True)
    return str(out / "ref")
def main():
    src, scratch, bank, repo = map(Path, sys.argv[1:5]); names = sys.argv[5:] or list(F)
    docs = documents(str(bank), str(repo)); digest = lambda r: r and (r[0], hashlib.sha256(r[1]).hexdigest())
    base = {n: digest(one(str(src / "ref"), d)) for n, d in docs}; vis = {}
    store = scratch / "kills.json"; done = json.loads(store.read_text()) if store.exists() else {}
    def fault(name):
        ref = build(src, scratch / ("fault-" + name), F[name][1]); v, r = [], []
        for n, d in docs:
            x = one(ref, d)
            if digest(x) == base[n]: continue
            r.append(n)
            if n not in vis: vis[n] = seen(one(str(src / "ref"), d))
            if seen(x) != vis[n]: v.append(n)
        shutil.rmtree(scratch / ("fault-" + name)); return name, v, r
    with ThreadPoolExecutor(2) as pool:
        for name, v, r in pool.map(fault, names):
            done[name] = [v, r]; store.write_text(json.dumps(done)); print(name, F[name][0], "visible", len(v), "record", len(r), flush=True)
if __name__ == "__main__": main()
