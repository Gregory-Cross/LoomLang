#!/usr/bin/env python3
"""Plant faults in copies of this folder and of ../../E3; the check that is named for each must notice it.

    faults.py [--pages ROOT] [WORD...]      only the faults for a check of that name, or with the word in the title
                                            ROOT: another copy of the repository, from which the page of edition 4 is taken

Build first: the copies start from both folders' .lake. A fault for check 5 must build, so that the comparison finds it and not Lean.
The control has no fault and must pass all nine checks of this folder. "told" is no fault: edition 3 grows, and checks 3, 6 and 8 must pass
and say the new names. The faults in what is borrowed whole are planted by ../../E3.
Exit 1 if a fault is not noticed, a growth isn't told, or the control fails."""
import argparse, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE.parent / "E3/checks"))
from each_other import each_other, elsewhere, false_note, one_name, past_the_kernel, quiet_audit # that of E3
PAGE = "compiler/m2/editions/E4"
FAULTS = [                                                     # check, title, file, text, instead
    # what borrowing could do wrong
    ("edition3", "a price of edition 3 changes, and this text follows", "../E3/LoomE3/Price.lean", "def pw (a b : Nat) : Nat := bits (2 * (a + b + 2))", "def pw (a b : Nat) : Nat := bits (2 * (a + b + 1))"),
    ("build", "an old price changes in today's text", "LoomE4/Price.lean", "from addQuote until primEvent", 'from addQuote until primEvent reading "2 * (m + 1), cons := bits (x - y)" as "2 * m, cons := bits (x - y)"'),
    ("Real.lean", "a definition that both editions share changes for both", "LoomE4/Price.lean", "from Quote.known until addQuote",
     'from Quote.known until addQuote reading "bits (2 * (a + b + 2))" as "bits (2 * (a + b + 1))"'),
    ("build", "a row of edition 3 is read with another price", "LoomE4/Edition3/Text.lean", '"E3/LoomE3/Price.lean" without', '"E3/LoomE3/Price.lean" reading "callOrdinary 1 0" as "callOrdinary 2 0" without'),
    ("build", "a theorem that README.md names isn't borrowed", "LoomE4/Names/Compare.lean", "Compare.lean\"", "Compare.lean\" until two_ways_one_run"),
    ("build", "a borrowed range ends at a name that isn't there", "LoomE4/Total.lean", "until Op.priced_work", "until Op.priced_wrok"),
    ("build", "the paths of Windows are no longer read", "Borrow.lean", "(path.map fun c => if c == '\\\\' then '/' else c)", "path"),
    ("edition3", "a file is borrowed that isn't pinned", "../E3/LoomE3/Extra.lean", None, "theorem LoomE3.extra : True := trivial\n",
     "LoomE4/Extra.lean", None, 'import Borrow\n\nborrow "E3/LoomE3/Extra.lean"\n'),
    ("told", "LoomE3/Extra.lean|LoomE3.extra|SumAgain", "../E3/LoomE3/Extra.lean", None, "import LoomE3.Value\ntheorem LoomE3.extra : True := trivial\n",
     "../E3/LoomE3.lean", "import LoomE3.Checks\n", "import LoomE3.Extra\nimport LoomE3.Checks\n",
     "../E3/checks/programs.jsonl", None, lambda t: t + t.split("\n")[2].replace('"start":"Sum"', '"start":"SumAgain"') + "\n"),
    ("build", "a false theorem goes in past the kernel, in the file that holds the others together", "LoomE4.lean", "import LoomE4.Edition3.Real\n", "import LoomE4.Edition3.Real\n" + past_the_kernel("LoomE4")),
    ("build", "two files prove each other's axiom, so that together they show none", *each_other("LoomE4"), "LoomE4.lean", None, lambda t: "import LoomE4.V\n" + t),
    ("build", "a file makes the audit quiet, and has an axiom", *quiet_audit("LoomE4"), "LoomE4.lean", None, lambda t: "import LoomE4.Q\n" + t),
    ("build", "a proof is missing under a name that the audit doesn't look at", *elsewhere("LoomE4"), "LoomE4.lean", None, lambda t: "import LoomE4.Q\n" + t),
    ("build", "a missing proof hides behind a second theorem of its name", *one_name("LoomE4"), "LoomE4.lean", None, lambda t: "import LoomE4.V\n" + t),
    ("build", "a term has a false note, which the kernel believes", *false_note("LoomE4"), "LoomE4.lean", None, lambda t: "import LoomE4.Q\n" + t),
    ("pins", "a space is added to the page of edition 4", "../../../compiler/m2/editions/E4/EDITION.md", "# E4 ·", "# E4  ·"),
    ("quotes", "the page gives the short division its steps twice again", "../../../compiler/m2/editions/E4/EDITION.md", "| 8p | R | a+4 |", "| 8p | 2R | a+4 |"),
    ("build", "a borrowed file imports what this one doesn't", "LoomE4/Refused.lean", "import LoomE4.Allowance\n", ""),
    ("quotes", "a quotation is wrong by one word", "LoomE4/Names/Run.lean", '"Wrong kind returns the admitted none on payment."', '"Wrong kind returns an admitted none on payment."'),
    # the later operations, and the theorems on edition 3
    ("later", "a bitwise operation counts one step more", "LoomE4/Price.lean", "Nat := R + 1", "Nat := R + 2"),
    ("later", "a short division pays its steps twice", "LoomE4/Price.lean", "8 * pw a b + (a + 4)) (a + 4)", "8 * pw a b + 2 * (a + 4)) (a + 4)"),
    ("build", "the list of steps of a short division forgets a slot", "LoomE4/Steps.lean", ".head, .slot false, .slot true]\n\n", ".head, .slot false]\n\n"),
    ("later", "a refused division shows constructions from 5 again", "LoomE4/Price.lean", "else max 5 (a - b + 4), hi", "else 5, hi"),
    ("build", "the lower end of a refused division is one too high", "LoomE4/Price.lean", "else max 5 (a - b + 4), hi", "else max 5 (a - b + 5), hi"),
    ("build", "the remainder takes its number before the quotient", "LoomE4/Names/Run.lean",
     "    let a := R.form m (.nat q)\n    let b := R.form a.2 (.nat r)\n    let c := R.form b.2 (.tuple", "    let b := R.form m (.nat r)\n    let a := R.form b.2 (.nat q)\n    let c := R.form a.2 (.tuple"),
    ("testset", "a construction that is short by one is let through", "E4run.lean", "(\"axis\", quoted (if r.axis = .work", "(\"axis\", quoted (if r.axis = .work ∨ r.consDeficitLo = 1"),
    ("later", "the border between near and far right shifts moves", "LoomE4/Price.lean", "(if b ≤ bits a then b + R else 1)", "(if b < bits a then b + R else 1)"),
    ("build", "a left shift is refused without a price too early", "LoomE4/Refused.lean", "bits r.before.W + 2 ≤ bits y", "bits r.before.W + 1 ≤ bits y"),
    ("build", "a left shift of 0 falls under the certified stop", "LoomE4/Refused.lean", "  | [.shlNatural], .work, [_, .nat y] => decide", "  | [.shlNatural], .work, [_, .nat y] | [.shlZero], .work, [_, .nat y] => decide"),
    ("build", "a left shift of 0 pays for its amount", "LoomE4/Price.lean", "4 * bits (2 * (1 + 2)) + 1) 1", "4 * bits (2 * (1 + 2)) + b) 1"),
    ("later", "a left shift pays for a zero test again", "LoomE4/Price.lean", "4 * bits (2 * (R + 2)) + (b + R), cons := a + y", "4 * bits (2 * (R + 2)) + (b + 1 + R), cons := a + y"),
    ("build", "a shifted 1 may have width 1 again", "LoomE4/Price.lean", "cons := a + y, lo := a + leastOf b, hi := R", "cons := a + y, lo := if a = 1 then 1 else a + leastOf b, hi := R"),
    ("later", "a refused left shift of 0 is said to stop at WorkCheck", "E4run.lean", " | [.shlZero], _ | [.divmodZero], _", " | [.divmodZero], _"),
    ("later", "a left shift of 0 is said to read its amount", "LoomE4/Digits.lean", "if x = 0 then ⟨none, some []⟩\n    else ⟨some [⟨true, bits y - 1, 0, .amount⟩]", "if x = 0 then ⟨some [⟨true, bits y - 1, 0, .amount⟩], some []⟩\n    else ⟨some [⟨true, bits y - 1, 0, .amount⟩]"),
    ("later", "the old profile takes the later operations", "LoomE4/Decode.lean", "if cx.later then known ++ later else known", "known ++ later"),
    ("later", "or and xor are exchanged in the reader", "LoomE4/Decode.lean", '("or", .bor), ("xor", .bxor)', '("or", .bxor), ("xor", .bor)'),
    ("build", "a left shift no longer counts as forming a value", "LoomE4/Names/Count.lean", " | .shlNatural | .shrNatural | .mulNatural", " | .shrNatural | .mulNatural"),
    ("build", "every new run is an old one, but not the other way, the proof mended", "LoomE4/Edition3/Same.lean", "σ x k o ↔ ∃ o₀, Runs", "σ x k o → ∃ o₀, Runs",
     "LoomE4/Edition3/Same.lean", "⟨fun h => ends_down h _ rfl, fun ⟨_, h, e⟩ => e ▸ ends_up h⟩", "fun h => ends_down h _ rfl"),
    ("build", "a product by one digit may have a + b digits", "LoomE4/Price.lean", "if min a b = 1 then max a b else a + b", "a + b"),
    ("later", "the steps of a product forget the room for the result", "LoomE4/Price.lean", "(a * b + 2 * R), cons", "(a * b), cons"),
    ("later", "a division pays for one round less", "LoomE4/Price.lean", "K * (B + 1) + b", "(K - 1) * (B + 1) + b"),
    ("build", "a division pays for one step more than its list has", "LoomE4/Price.lean", "K * (B + 1) + b + (a + 4))", "K * (B + 1) + b + (a + 5))"),
    ("build", "a round of the long division starts with the wrong carry", "LoomE4/LongDivision.lean", "let c := if i = 0 then !h.sign else h.carry", "let c := if i = 0 then h.sign else h.carry"),
    ("build", "the long division has one round fewer", "LoomE4/LongDivision.lean", "(List.range' k (K - k)).reverse.flatMap", "(List.range' k (K - 1 - k)).reverse.flatMap"),
    ("build", "the sweep of a round has one place fewer", "LoomE4/LongDivision.lean", "(List.range (b + 1)).map (.column k) ++ [", "(List.range b).map (.column k) ++ ["),
    ("build", "a remainder below 0 isn't corrected", "LoomE4/LongDivision.lean", "let new := if h.sign then lowDigit old y c else old", "let new := old"),
    ("build", "the list of steps of a long division has one more", "LoomE4/LongDivision.lean", ".copyR ++ [.head, .slot false, .slot true]", ".copyR ++ [.head, .head, .slot false, .slot true]"),
    ("build", "the quotient's digit isn't put into the store", "LoomE4/LongDivision.lean", "| .quotient k => (!h.sign, {", "| .quotient k => (old, {"),
    ("build", "the emission of a long division copies one place of the quotient fewer", "LoomE4/LongDivision.lean", "(List.range K).reverse.map .copyQ ++", "(List.range (K - 1)).reverse.map .copyQ ++"),
    ("build", "a product loses the carry of a column", "LoomE4/LongProduct.lean", "sum := h.sum / 2, width", "sum := 0, width"),
    ("build", "a product has one column fewer", "LoomE4/LongProduct.lean", "(List.range (a + b)).flatMap (column a b)\n\n", "(List.range (a + b - 1)).flatMap (column a b)\n\n"),
    ("build", "a product forgets to keep a digit", "LoomE4/LongProduct.lean", "| .close k => (h.sum % 2 = 1, {", "| .close k => (old, {"),
    ("build", "the emission of a product reads its digits again", "LoomE4/Digits.lean", "⟨some (columns (bits x) (bits y)), some []⟩", "⟨some (columns (bits x) (bits y)), some (columns (bits x) (bits y))⟩"),
    ("later", "a division forgets its buffer", "LoomE4/Price.lean", "(B + K + 8 * pw a b)", "(K + 8 * pw a b)"),
    ("later", "the standing zero of a division isn't installed", "LoomE4/Decode.lean", "if divides && !found", "if false && divides && !found"),
    ("later", "a short division is said to stop at WorkCheck", "E4run.lean", " | [.divmodZero], _ | [.divmodShort], _ =>", " | [.divmodZero], _ =>"),
    ("later", "quotient and remainder are exchanged in the answer", "E4run.lean", "array [array [toString q, nameJson a], array [toString r, nameJson b]]", "array [array [toString r, nameJson b], array [toString q, nameJson a]]"),
    ("build", "a division by zero uses up a number for its zero", "LoomE4/Names/Run.lean", "if y = 0 then .form (.tuple [D.zero, .nat a x]) else .divide", "if y = 0 then .divide 0 x else .divide"),
    ("build", "a short division counts as one value", "LoomE4/Names/Count.lean", " | .mulNatural | .divmodZero => 1\n  | .divmodShort | .divmodFunded => 3", " | .mulNatural | .divmodZero | .divmodShort => 1\n  | .divmodFunded => 3"),
    ("build", "a division mentions only its tuple", "LoomE4/Names/Memory.lean", "| .divided _ _ a b c => a = .formed m ∨ b = .formed m ∨ c = .formed m", "| .divided _ _ _ _ c => c = .formed m"),
    ("build", "value k is the k-th only in a run without a division, the proofs mended",
     "LoomE4/Names/Paid.lean", "(key : Key) (a : Name)\n    (h : ((newRun", "(key : Key) (a : Name)\n    (_ : ∀ e ∈ (newRun D P σ x k).trace, formedBy e.base.row ≤ 1)\n    (h : ((newRun",
     "LoomE4/Names/Paid.lean", "refine kth_value_formed D P σ x k _ key a ?_", "refine (books_end D P σ x k).kth (key := key) ?_",
     "LoomE4/Names/Paid.lean", "have hk := kth_value_formed D P σ x k i", "have hk := fun key a => kth_value_formed D P σ x k i key a h1"),
    ("build", "a right shift copies one digit too many", "LoomE4/Digits.lean", "if bits x ≤ y then [] else [⟨false, y, bits x - 1, .copy⟩]", "if bits x ≤ y then [] else [⟨false, y - 1, bits x - 1, .copy⟩]"),
    ("build", "a division reads its divisor from the top", "LoomE4/Digits.lean", "⟨true, 0, b - 1, .divisor⟩]\n", "⟨true, b - 1, 0, .divisor⟩]\n"),
    ("build", "a comparison stops above the place where two numbers differ", "LoomE4/Digits.lean", "[⟨false, bits x - 1, bits (x ^^^ y) - 1, .compare⟩, ⟨true,", "[⟨false, bits x - 1, bits (x ^^^ y), .compare⟩, ⟨true,"),
    ("later", "the new profile has neither analyses nor rules", "LoomE4/Decode.lean", '"a4-pair" => pure (true, true)', '"a4-pair" => pure (false, true)'),
    ("later", "the profile a3a-pair takes the later operations", "LoomE4/Decode.lean", '"a3a-pair" => pure (false, false)', '"a3a-pair" => pure (false, true)'),
    # the rounds of the reader
    ("build", "the reader has one round for each letter, not two", "LoomE4/Decode.lean", "Reads J := readValueIn (2 * cs.length + 4)", "Reads J := readValueIn (cs.length + 4)"),
    ("build", "the walk through the pool has no round for its last label", "LoomE4/Decode.lean", "buildIn (pool.length + 2)", "buildIn pool.length"),
    ("build", "the labels that need a name are looked for one level deep", "LoomE4/Decode.lean", "closureIn (pool.length + 2)", "closureIn 1"),
    ("build", "a site may be reached twice", "LoomE4/Decode.lean", "  if (← MonadState.get).seen.contains o then bad s!\"site {own} reached twice\"\n", ""),
    # what a file says (Written.lean), the reader against it, and the kernel's way
    ("build", "a file: the rule for get has its two parts the other way round", "LoomE4/Written.lean", "Says N f sites scope (.str o) (.get ⟨f, o⟩ a' b')", "Says N f sites scope (.str o) (.get ⟨f, o⟩ b' a')"),
    ("build", "a file: the reader has the two parts of get the other way round", "LoomE4/Decode.lean", "    return .get s t (← expr cx d scope i)", "    return .get s (← expr cx d scope i) t"),
    ("build", "a file: the reader takes a site twice in any operation on two numbers", "LoomE4/Decode.lean", "← if l == r then pure left else expr cx d scope r", "← if l == r || true then pure left else expr cx d scope r"),
    ("build", "a file: two trees of different kinds are equal", "LoomE4/Decode.lean", "  | .obj l, .obj m => J.sameMembers l m\n  | _, _ => false", "  | .obj l, .obj m => J.sameMembers l m\n  | .null, .num _ => true\n  | _, _ => false"),
    ("build", "a file: the reader takes one byte more than the page allows", "LoomE4/Decode.lean", "if 8000000 < bytes.size", "if 8000001 < bytes.size"),
    ("build", "a file: the rules let a name stand for two binders", "LoomE4/Written.lean", "∀ k, scope[k]? = some b ↔ k = i", "scope[i]? = some b"),
    ("build", "a file: the rules let a member stand twice", "LoomE4/Written.lean", "(h : Members k l cs) (once : (l.map (·.1)).Nodup) :", "(h : Members k l cs) :"),
    ("build", "a file: the kernel's rules exchange the operands of an operation", "LoomE4/CodedRules.lean", "some (.prim ⟨nm f, nm o⟩ op l r)", "some (.prim ⟨nm f, nm o⟩ op r l)"),
    ("build", "a file: the kernel's text has no comma between two members", "LoomE4/Coded.lean", ".add ((⟨44, 1⟩ : Piece).add (pieceMembers l))", ".add (pieceMembers l)"),
    ("build", "a file: a call of a reordered program keeps its old number", "LoomE4/Reorder.lean", "| .call s f es => .call s (π f) (all es)", "| .call s f es => .call s f (all es)"),
    ("later", "div is read as a product", "LoomE4/Decode.lean", '("divmod", .divmod)]', '("divmod", .divmod), ("div", .mul)]'),
    ("build", "two old rows become one in the map", "LoomE4/Edition3/Same.lean", "| .getInside => .getInside", "| .getInside => .getOutside"),
    ("Beside", "a borrowed theorem arrives under another name", "LoomE4/Refused.lean", "Refused.lean\"", "Refused.lean\" reading \"theorem refused_below_price\" as \"theorem refused_below_a_price\""),
    ("Beside", "a borrowed theorem is lost while a new one of edition 3 has its counterpart, so that the number stays", "LoomE4/Refused.lean", "Refused.lean\"", "Refused.lean\" reading \"theorem refused_below_price\" as \"theorem refused_below_a_price\"",
     "../E3/LoomE3/Extra.lean", None, "import LoomE3.Value\ntheorem LoomE3.extra : True := trivial\n", "../E3/LoomE3.lean", "import LoomE3.Checks\n", "import LoomE3.Extra\nimport LoomE3.Checks\n",
     "LoomE4/Steps.lean", "namespace LoomE4\n", "namespace LoomE4\ntheorem extra : True := trivial\n"),
    ("build", "a proof runs compiled code, under a word that the search for words doesn't know", "LoomE4/Width.lean", "theorem bits_zero : bits 0 = 1 := by decide", "theorem bits_zero : bits 0 = 1 := by decide +native"),
    ("Statements", "a theorem gets a condition that every use fills in by itself", "LoomE4/Digits.lean", "theorem eq_of_digits {n m : Nat} (w : bits n = bits m) (h : ∀ i, i < bits n → n.testBit i = m.testBit i) : n = m", "theorem eq_of_digits {n m : Nat} (w : bits n = bits m) (h : ∀ i, i < bits n → n.testBit i = m.testBit i) (_ : n + 0 = n := rfl) : n = m"),
    ("later", "a left shift without construction writes its result first", "LoomE4/Names/Run.lean", "@[csimp] theorem nstep_eq_lazy", "theorem nstep_eq_lazy"),
]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--pages", type=Path, default=HERE.parents[2])
    p.add_argument("words", nargs="*")
    a = p.parse_args()
    pages, words = a.pages.resolve(), a.words
    assert (pages / PAGE).is_dir(), "the page of edition 4 isn't there: install it first, or name a copy of the repository that has it with --pages"
    todo = [f for f in [("control", "no fault"), *FAULTS] if not words or any(w == f[0] or w in f[1] for w in words)]
    for check, title, *edits in todo:                          # before anything is built
        for file, old, _ in zip(edits[::3], edits[1::3], edits[2::3]):
            if old is None:                                    # a file of its own, or a change that is made by a function
                continue
            n = ((pages if PAGE in file else HERE) / file.removeprefix("../../../")).read_text(encoding="utf-8").count(old)
            assert n == 1, f"{title}: the text to replace occurs {n} times in {file}"

    def plant(fault):
        check, title, *edits = fault
        began = time.time()
        with tempfile.TemporaryDirectory() as tmp:
            top = Path(tmp) / "reference/lean"
            for name in ("E3", "E4"):
                shutil.copytree(HERE.parent / name, top / name, ignore=shutil.ignore_patterns("__pycache__"))
            for page in ("compiler/m2/editions/E3", "docs/spec/evaluator"):
                shutil.copytree(HERE.parents[2] / page, Path(tmp) / page)
            shutil.copytree(pages / PAGE, Path(tmp) / PAGE)
            (Path(tmp) / "reference/ocaml").mkdir()
            shutil.copy(HERE.parents[2] / "reference/ocaml/PROGRAM-INPUT.md", Path(tmp) / "reference/ocaml")
            folder = top / "E4"
            for file, old, new in zip(edits[::3], edits[1::3], edits[2::3]):
                path = folder / file
                text = path.read_text(encoding="utf-8") if path.is_file() else ""
                path.write_bytes((new(text) if callable(new) else new if old is None else text.replace(old, new)).encode("utf-8"))
            def run(*args):
                p = subprocess.run(args, cwd=folder, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "LEAN_NUM_THREADS": "1"})
                return p.returncode, (p.stdout + p.stderr).strip()
            def call(name):
                if name == "Beside":
                    code, out = run("lake", "build", "@loomE3/LoomE3")
                    if code:
                        return code, out
                return run("lake", "env", "lean", f"checks/{name}.lean") if name in ("Statements", "Beside") else run(sys.executable, "-B", f"checks/{name}.py")
            if check == "control":
                done = [(n, call(n)[0]) for n in ("quotes", "pins", "build", "compare", "later", "edition3", "Statements", "Beside", "testset")]
                return all(c == 0 for _, c in done), check, title, "; ".join(f"{n} exit {c}" for n, c in done), time.time() - began
            if check == "told":
                done = {n: call(n) for n in ("edition3", "build", "Beside")}
                heard = [w in "".join(o for _, o in done.values()) for w in title.split("|")]
                return all(heard) and not any(c for c, _ in done.values()), check, title.replace("|", ", ") + ": new in edition 3", \
                    "; ".join(f"{n} exit {c}" for n, (c, _) in done.items()) + f"; {sum(heard)} of {len(heard)} names said", time.time() - began
            if check == "Real.lean":
                code, out = run("lake", "build", "LoomE4.Edition3.Real")
                said = next((l for l in out.split("\n") if "error: LoomE4/Edition3/Real.lean" in l), "not by Real.lean")
                return code == 1 and "Real.lean:" in said, check, title, said[:230], time.time() - began
            if check in ("later", "testset", "Statements", "Beside"):
                code, out = run("lake", "build", *(["e4run"] if check in ("later", "testset") else []))
                if code:
                    return False, check, title, "does not build: " + out[-300:], time.time() - began
            code, out = call(check)
            lines = out.split("\n")
            said = next((l.strip() for l in lines if re.search("error:|warning:|no theorem", l)), None) or next((l.strip() for l in lines if l.startswith("  ")), lines[0])
            return code == 1, check, title, said[:230], time.time() - began

    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        rows = []
        for r in pool.map(plant, todo):
            rows.append(r)
            good, check, title, said, seconds = r
            print(f"{'ok ' if good else 'BAD'} {check:9} {title} ({seconds:.0f} s)\n      {said}", flush=True)
    planted = [r for r in rows if r[1] not in ("control", "told")]
    print(f"faults: {sum(r[0] for r in planted)} noticed of {len(planted)}")
    return 0 if rows and all(r[0] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
