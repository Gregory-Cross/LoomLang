#!/usr/bin/env python3
"""Plant faults in copies of this folder and its pages; the check that is named for each must notice it.

    faults.py [WORD...]        only the faults for a check of that name, or with the word in the title

Build first: the copies start from this folder's .lake, so only what a fault touches is built again. A fault for check 4
must build, so that the comparison finds it and not Lean. The control has no fault and must pass all five checks. In every copy
the shelf's program 09 is laid out in another way, since its layout is free; a fault in it is planted on top of that.
Exit 1 if a fault is not noticed or the control fails."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue
from each_other import each_other, elsewhere, false_note, one_name, past_the_kernel, quiet_audit

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[2]
E3 = "compiler/m2/editions/E3/"
SHELF = "examples/09-shortest-walk/program.json"
FAULTS = [                                                     # check, title, file, text, instead
    ("quotes", "a sentence of the page changes", ROOT, E3 + "EDITION.md", "Failure pays nothing.", "Failure pays the work."),
    ("quotes", "a quotation is wrong by one word", HERE, "LoomE3/Price.lean", '"Quote w from headers."', '"Quote w from the headers."'),
    ("quotes", "a quotation loses its quotation marks", HERE, "LoomE3/Price.lean", '"Quote w from headers."', "Quote w from headers."),
    ("pins", "a space is added to the edition", ROOT, E3 + "EDITION.md", "Failure pays nothing.", "Failure pays nothing. "),
    ("pins", "a price changes in the descriptor", ROOT, E3 + "descriptor.json", '"bits(x+y)"', '"bits(x)"'),
    ("build", "a proof is missing", HERE, "LoomE3/Names/Memory.lean", "Name.doc d ≠ Name.formed m := by simp", "Name.doc d ≠ Name.formed m := by admit"),
    ("build", "an axiom is added", HERE, "LoomE3/Names/Paid.lean", "/-! ## The theorems -/", "axiom anything : ∀ n : Nat, n = 0"),
    ("build", "a false theorem goes in past the kernel, in the file that holds the others together", HERE, "LoomE3.lean", "import LoomE3.Decode\n", "import LoomE3.Decode\n" + past_the_kernel("LoomE3")),
    ("build", "two files prove each other's axiom, so that together they show none", HERE, *each_other("LoomE3"),
     "LoomE3.lean", "import LoomE3.Checks\n", "import LoomE3.Checks\nimport LoomE3.V\n"),
    ("build", "a file makes the audit quiet, and has an axiom", HERE, *quiet_audit("LoomE3"), "LoomE3.lean", "import LoomE3.Checks\n", "import LoomE3.Checks\nimport LoomE3.Q\n"),
    ("build", "a proof is missing under a name that the audit doesn't look at", HERE, *elsewhere("LoomE3"), "LoomE3.lean", "import LoomE3.Checks\n", "import LoomE3.Checks\nimport LoomE3.Q\n"),
    ("build", "a missing proof hides behind a second theorem of its name", HERE, *one_name("LoomE3"), "LoomE3.lean", "import LoomE3.Checks\n", "import LoomE3.Checks\nimport LoomE3.V\n"),
    ("build", "a term has a false note, which the kernel believes", HERE, *false_note("LoomE3"), "LoomE3.lean", "import LoomE3.Checks\n", "import LoomE3.Checks\nimport LoomE3.Q\n"),
    ("build", "a proof trusts the compiler", HERE, "LoomE3/Names/Old.lean", "Name.formed 2 ∈ held (new 4 23) := by decide", "Name.formed 2 ∈ held (new 4 23) := by decide +native"),
    ("build", "a false theorem goes in past the kernel", HERE, "LoomE3/Programs/Lemmas.lean", "import LoomE3.Rules\n", "import LoomE3.Rules\nimport Lean.Elab.Command\n",
     "LoomE3/Programs/Lemmas.lean", "namespace LoomE3\n", "namespace LoomE3\nset_option debug.skipKernelTC true in\nrun_cmd Lean.Elab.Command.liftCoreM <| Lean.addDecl (.thmDecl { name := `LoomE3.no, levelParams := [], type := Lean.mkConst ``False, value := Lean.mkConst ``True.intro })\n"),
    ("build", "the audit counts no theorem", HERE, "checks/Audit.lean", "then count := count + 1", "then count := count"),
    ("build", "a refused event is paid", HERE, "LoomE3/Run.lean",
     ".stop ⟨.cut ⟨s, v, q.row.ifRefused, .work, q.work, q.lo, q.hi, b, q.operands⟩, b, t⟩",
     ".stop ⟨.cut ⟨s, v, q.row.ifRefused, .work, q.work, q.lo, q.hi, b, q.operands⟩, b', t⟩"),
    ("build", "a refused get tells its route", HERE, "LoomE3/Price.lean", "  | .getInside | .getOutside => [.getInside, .getOutside]\n", ""),
    ("build", "two values get one number", HERE, "LoomE3/Names/Named.lean", "form n _ := (.formed n, n + 1)", "form n _ := (.formed (n / 2 + 1), n + 1)"),
    ("build", "a formed zero keeps the name of the document's zero", HERE, "LoomE3/Names/Named.lean",
     "form n _ := (.formed n, n + 1)", "form n k := if k = .nat 0 then (.doc .zero, n) else (.formed n, n + 1)"),
    ("build", "a rule reads a name: con0 wants the admitted empty tuple", HERE, "LoomE3/Names/Run.lean",
     "| .con0 c j, .case _ c' j' (.tuple _ []) => if", "| .con0 c j, .case _ c' j' (.tuple (.doc _) []) => if"),
    ("build", "the interval of a sum is too narrow", HERE, "LoomE3/Price.lean", "def addHi (a b : Nat) : Nat := max a b + 1", "def addHi (a b : Nat) : Nat := max a b"),
    ("build", "a constructor pattern ignores its case number", HERE, "LoomE3/Run.lean",
     "| .con1 c j p, .case c' j' v => if c = c' ∧ j = j' then", "| .con1 c j p, .case c' j' v => if c = c' ∧ j' = j' then"),
    ("build", "a covered run need not return this value", HERE, "LoomE3/Refused.lean", "    (p ≤ k → o.result = e ∧ total o.trace = p ∧ k = p + o.bal) ∧", "    (p ≤ k → o.result.finished = true ∧ total o.trace = p ∧ k = p + o.bal) ∧"),
    ("build", "the claim on all inputs forgets the checks before entry", HERE, "LoomE3/Rules.lean",
     "Nonempty A ∧ ∀ a, P.enters none (enc a) = true ∧ Returns", "Nonempty A ∧ ∀ a, Returns"),
    ("build", "a claim on no input at all passes, every proof mended", HERE, "LoomE3/Rules.lean",
     "Nonempty A ∧ ∀ a, P.enters none (enc a) = true ∧ Returns", "(True ∨ Nonempty A) ∧ ∀ a, P.enters none (enc a) = true ∧ Returns",
     "LoomE3/Rules.lean", "Nonempty A ∧ ∀ a, P.enters none (enc a) = true ∧ ∃", "(True ∨ Nonempty A) ∧ ∀ a, P.enters none (enc a) = true ∧ ∃",
     "LoomE3/Programs/Parity.lean", "⟨⟨0⟩, fun n", "⟨.inl trivial, fun n", "LoomE3/Programs/TupleSum.lean", "⟨⟨[]⟩, fun l", "⟨.inl trivial, fun l",
     "LoomE3/Programs/Sum.lean", "⟨⟨0⟩, fun n", "⟨.inl trivial, fun n", "LoomE3/Programs/Gcd.lean", "⟨⟨(0, 0)⟩, fun q", "⟨.inl trivial, fun q",
     "LoomE3/Programs/Search.lean", "⟨⟨(0, [])⟩, fun q", "⟨.inl trivial, fun q", "LoomE3/Programs/Edges.lean", "⟨⟨(0, [])⟩, fun q", "⟨.inl trivial, fun q"),
    ("build", "the shelf's check of the edges begins with another question", ROOT, SHELF,
     '"s014": ["call", "vertex", ["s015", "s018"]]', '"s014": ["call", "vertex", ["s018", "s015"]]'),
    ("build", "a turn forgets the call", HERE, "LoomE3/Programs/Edges.lean", "(read + lit + (addQuote j 1).price))) + call)", "(read + lit + (addQuote j 1).price))))"),
    ("build", "an edge may begin at point 0", HERE, "LoomE3/Programs/Edges.lean", "decide (1 ≤ x) && decide (x ≤ n)", "decide (x ≤ n)"),
    ("build", "a proved program returns 0 for 1", HERE, "LoomE3/Programs/Parity.lean", '(1,.lit (at_ "oneBase") (.nat 1))]\n    (some', '(1,.lit (at_ "oneBase") (.nat 0))]\n    (some'),
    ("build", "a claimed price forgets the entry", HERE, "LoomE3/Programs/Parity.lean", "Pair := entryQuote.price + price n", "Pair := price n"),
    ("build", "two sites of a proved program get one name", HERE, "LoomE3/Programs/TupleSum.lean", '(.loc (at_ "i3") 2)', '(.loc (at_ "i2") 2)',
     "LoomE3/Programs/TupleSumWrong.lean", '(.loc (at_ "i3") 2)', '(.loc (at_ "i2") 2)',
     "LoomE3/Programs/TupleSumLoop.lean", '(.loc (at_ "i3") 2)', '(.loc (at_ "i2") 2)'),
    ("build", "a claim gets a hypothesis that nothing meets", HERE, "LoomE3/Programs/TupleSum.lean", "(hx : ∀ vs, x ≠ .tuple vs) :", "(hx : ∀ vs, x ≠ .tuple vs) (_ : False) :"),
    ("fingerprints", "a theorem says less, and its proof goes through", HERE, "LoomE3/Refused.lean",
     "theorem get_route_hidden (vs ws : List Value) (i : Nat) :", "theorem get_route_hidden (vs ws : List Value) (i : Nat) (_ : ws = []) :"),
    ("fingerprints", "a definition under a theorem is nearly emptied, and all proofs go through", HERE, "LoomE3/Programs/Pell.lean",
     "  a0*a0 < d ∧ d < (a0+1)*(a0+1)\n", "  a0*a0 < d ∧ d < (a0+1)*(a0+1) ∧ d < 4\n",
     "LoomE3/Programs/Pell.lean", "Int.ofNat_lt.mpr h.2\n", "Int.ofNat_lt.mpr h.2.1\n"),
    ("compare", "a sum costs less scratch work", HERE, "LoomE3/Price.lean", "work := a + b + (m + 1) + 4 * pw a b", "work := a + b + (m + 1) + 3 * pw a b"),
    ("compare", "wrong bytes in a text are replaced, not refused", HERE, "Main.lean", "match Decode.documentOfBytes bytes with",
     "match Decode.document (String.ofList ((String.fromUTF8? bytes).map String.toList |>.getD (bytes.toList.map fun b => if b < 128 then Char.ofNat b.toNat else '\uFFFD'))) with"),
    ("compare", "the last document of a file without a line feed is lost", HERE, "Main.lean", "  return lines.push (b.extract start b.size)", "  return lines"),
    ("compare", "a carriage return ends a line", HERE, "Main.lean", "    if b[i]! = 10 then", "    if b[i]! = 10 ∨ b[i]! = 13 then"),
    ("build", "the way back from a run to the body goes in one direction, the proofs mended", HERE, "LoomE3/Rules.lean",
     "Runs P none x k o ↔ Ends P none (bodyStart P x e k) o := by", "Runs P none x k o → Ends P none (bodyStart P x e k) o := by",
     "LoomE3/Rules.lean", "ends_iff, run_go h₁, run_go h₂]\n", "ends_iff, run_go h₁, run_go h₂]; exact id\n",
     "LoomE3/Rules.lean", "(runs_iff_body hd hb hk).1 h", "runs_iff_body hd hb hk h"),
    ("compare", "a right text with U+FFFD is refused", HERE, "LoomE3/Decode.lean", "  | some text => document text\n",
     "  | some text => if text.contains '\uFFFD' then bad \"not UTF-8\" else document text\n",
     "LoomE3/Decode.lean", "    · cases ht; exact ⟨_, rfl, h⟩\n", "    · split at h\n      · cases h\n      · cases ht; exact ⟨_, rfl, h⟩\n"),
    ("compare", "less and greater are exchanged", HERE, "LoomE3/Price.lean", ".case order (if x < y then 0 else if x = y then 1 else 2)",
     ".case order (if x < y then 2 else if x = y then 1 else 0)", "LoomE3/Names/Run.lean", ".form (.case order (if x < y then 0 else if x = y then 1 else 2)",
     ".form (.case order (if x < y then 2 else if x = y then 1 else 0)"),
    ("compare", "a case contributes two", HERE, "LoomE3/Value.lean", "  | .case _ _ _ => 1", "  | .case _ _ _ => 2"),
    ("compare", "the label of the hash is not looked at", HERE, "LoomE3/Decode.lean", '[("canonical", "K0"), ("hash", "H0")]', '[("canonical", "K0")]'),
    ("compare", "a ground counts once for a shared reserved label", HERE, "LoomE3/Decode.lean", "then return known", "then return known.take 0"),
    ("compare", "a second option is one ground less", HERE, "LoomE3/Decode.lean", 'if before.contains c.name then ground', 'if before.contains c.name && c.name != "option" then ground'),
    ("compare", "the document's zero keeps its label", HERE, "LoomE3/Decode.lean", "if v = .nat 0 then Names.DocName.zero else .label r", "Names.DocName.label r"),
    ("compare", "else sees the binder of the arm", HERE, "LoomE3/Decode.lean", "else some <$> expr cx d scope els", 'else some <$> expr cx d (s!"{own}.b0" :: scope) els'),
    ("compare", "failure arguments are counted from zero", HERE, "Main.lean", "reads (toString (i + 1)) v", "reads (toString i) v"),
    ("compare", "the answers name another start", HERE, "Main.lean", "    (d.name, if d.grounds", "    (d.name ++ \"x\", if d.grounds"),
    ("compare", "linked-exact shows the balance at the end", HERE, "Main.lean", "| some (e, after) => (⟨e.work, e.cons⟩, after)", "| some (e, _) => (⟨e.work, e.cons⟩, final)"),
]


def read(where, file):
    """The text in which a fault is planted. The shelf's program always comes on one line, whatever its layout is."""
    text = (where / file).read_text(encoding="utf-8")
    return json.dumps(json.loads(text), ensure_ascii=False) if file == SHELF else text


def write(where, file, text):
    if file == SHELF:                                           # a line feed before it, and every member on its own line
        text = "\n" + json.dumps(json.loads(text), ensure_ascii=False, indent=2) + "\n"
    (where / file).write_bytes(text.encode("utf-8"))


def copy(place):
    """The pages that the checks read, and this folder with its build."""
    folder = place / HERE.relative_to(ROOT)
    shutil.copytree(HERE, folder, ignore=shutil.ignore_patterns("__pycache__"))
    pages = {p for f in [*HERE.glob("*.lean"), *HERE.glob("*.md"), *HERE.glob("LoomE3/**/*.lean")]
             for p in re.findall(r"SOURCE ([\w./-]+\.\w+):", f.read_text(encoding="utf-8"))}
    for p in pages | {E3 + "EDITION.md", E3 + "descriptor.json", SHELF}:
        (place / p).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / p, place / p)
    write(place, SHELF, read(ROOT, SHELF))
    return folder


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    words, processors = sys.argv[1:], Queue()
    for c in sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else [None]:
        processors.put(c)
    todo = [("control", "no fault", None)] + [f for f in FAULTS]
    todo = [f for f in todo if not words or any(w == f[0] or w in f[1] for w in words)]

    for check, title, where, *edits in todo:                    # before anything is built
        for file, old, _ in zip(edits[::3], edits[1::3], edits[2::3]):
            n = 1 if old is None else read(where, file).count(old)      # None: a new file
            assert n == 1, f"{title}: the text to replace occurs {n} times in {file}"

    def plant(fault):
        check, title, where, *edits = fault
        cpu, began = processors.get(), time.time()
        def run(args, cwd):
            p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "LEAN_NUM_THREADS": "1"},
                               preexec_fn=(lambda: os.sched_setaffinity(0, {cpu})) if cpu is not None else None)
            return p.returncode, (p.stdout + p.stderr).strip()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                folder = copy(Path(tmp))
                for file, old, new in zip(edits[::3], edits[1::3], edits[2::3]):
                    root = folder if where == HERE else Path(tmp)
                    write(root, file, new if old is None else read(root, file).replace(old, new))
                call = lambda name: run([sys.executable, "-B", f"checks/{name}.py"], folder)
                if check == "control":
                    done = [(n, *call(n)) for n in ("quotes", "pins", "build", "compare", "fingerprints")]
                    good, said = all(c == 0 for _, c, _ in done), "; ".join(f"{n} exit {c}" for n, c, _ in done)
                else:
                    code, out = run(["lake", "build", "e3run"], folder) if check == "compare" else (0, "")
                    if code:
                        good, said = False, "does not build: " + out[-300:]
                    else:
                        code, out = call(check)
                        lines = out.split("\n")
                        said = next((l.strip() for l in lines if re.search("error|warning:", l)), None) or \
                            next((l.strip() for l in lines if l.startswith("  ")), lines[0])
                        good = code == 1 and (check != "fingerprints" or "moved: " in out)   # not because it doesn't build
                return good, check, title, said[:230], time.time() - began
        finally:
            processors.put(cpu)

    with ThreadPoolExecutor(processors.qsize()) as pool:
        rows = list(pool.map(plant, todo))
    for good, check, title, said, seconds in rows:
        print(f"{'ok ' if good else 'BAD'} {check:8} {title} ({seconds:.0f} s)\n      {said}")
    print(f"faults: {sum(r[0] for r in rows if r[1] != 'control')} noticed of {sum(r[1] != 'control' for r in rows)}")
    return 0 if rows and all(r[0] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
