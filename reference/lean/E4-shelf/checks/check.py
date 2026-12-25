#!/usr/bin/env python3
"""The check of this folder: it builds without a warning, on Lean's three axioms, about the programs of its data folder, and nothing under its theorems moved.

    check.py              build here, audit, and Lean's kernel reads every theorem of this folder again
    check.py --fresh      the same from nothing in a temporary folder, ../E3, ../E3-shelf and ../E4 included
    check.py --faults [WORD]    after a build: plants faults in copies (all, or those with WORD in the title); each must be noticed

One thread is used. Exit 1 if anything fails. ../E3, ../E3-shelf and ../E4 have their own checks."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[2]
PROGRAMS = {                                     # and in each one operation, as definition and site, here and in edition 3: a fault exchanges its operands
    "08-prime-proof-tree": (("rows", "s117"), ("rows", "s117")), "10-pell-least-solution": (("pair", "s1"), ("pair", "s7")),
    "13-code-distance": (("plainPair", "s24"), ("plainPair", "s24"))}
NEW = {"16-proth-prime": ("lt", "s1"), "17-binary-equations": ("lt", "s1"), "18-sorting-network": ("lt", "s1"), "19-primes-below": ("strike", "s8"),
       "20-ramsey-graph": ("lt", "s1"),
       "21-colours": ("edge", "s1"), "22-circuits": ("lt", "s1"), "24-linear-inequalities": ("fits", "s3"),
       "23-refutation": ("follows", "s5"), "25-never-negative": ("place", "s1"),     # edition 4 only
       "signed": ("difference", "s1"), "fractions": ("gcdNat", "s8")}     # ten definitions for negative numbers, and nine more for fractions, each with a main before them
SAME = {n: f"examples/{n}/program.json" for n in NEW}      # the shelf's own file of edition 4: the same bytes as the file in data
SAME.update({n: f"docs/start/{n}.json" for n in ("signed", "fractions")})      # on the pages for visitors
SAME["10-pell-least-solution"] = "examples/10-pell-least-solution/edition-4/program.json"
FIRST = {"01-add-and-budget": ("main", "sum"), "02-larger-number": ("main", "test"), "03-recursive-sum": ("sum", "dec"), "04-tuple-sum": ("walk", "inc"),
         "05-first-rule": ("pick", None),        # the same file for both editions; 05 has no such site: its two rules
         "09-shortest-walk": ("edgesFinite", "s001"), "11-planar-triangle": ("countF", "s001"), "12-irreducible-polynomial": ("mixed", "s1"),
         "14-changing-table": ("zeros", "test")}
FILES = ("03-recursive-sum", "06-check-a-double", *PROGRAMS)      # of these Shelf4/FromFile speaks
DATA = {f"reference/lean/E4-shelf/data/{n}.json": here for n, here in [*((n, here) for n, (here, _) in PROGRAMS.items()), *NEW.items()]}
SHELF = {f"examples/{n}/program.json": there for n, there in [*((n, there) for n, (_, there) in PROGRAMS.items()), *FIRST.items()]}


def name(n):
    return f"program {n[:2]}" if n[0].isdigit() else f"the definitions in {n}.json"


def run(args, cwd):
    p = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                       env={**os.environ, "LEAN_NUM_THREADS": "1"})
    return p.returncode, p.stdout


def check(place, say=print, write=()):
    sources = lambda: {f: f.read_bytes() for d in (place, *(place.parent / n for n in ("E3", "E3-shelf", "E4")), place.parents[2] / "examples", place.parents[2] / "docs/start") for f in d.rglob("*")
                       if f.is_file() and not {".lake", ".check", "__pycache__"} & set(f.parts)}
    given = sources()
    for n, shelf in SAME.items():
        if not (place.parents[2] / shelf).exists():
            other = [*(place.parents[2] / "examples").glob(f"*{n[2:]}/{shelf.split('/', 2)[2]}")]
            if other:                            # it only got another number
                say(f"shelf: {shelf} is now {other[0].relative_to(place.parents[2])}")
                return 1
            say(f"shelf: there is no {shelf}, so data/{n}.json was compared with the theorems alone")
        elif (place / f"data/{n}.json").read_bytes() != (place.parents[2] / shelf).read_bytes():
            say(f"data/{n}.json and {shelf} aren't the same bytes")
            return 1
    began = time.time()
    code, out = run(["lake", "build", "Shelf4", "LoomE4.Decode", "Shelf.Pell.ShelfAudit"], place)
    if code or "warning:" in out:
        say("\n".join(l for l in out.splitlines() if l.startswith(("error", "warning", "✖")))[-3000:])
        say("build: " + ("failed" if code else "warnings"))
        return 1
    say(f"build: passed in {time.time() - began:.0f} s")
    starts = sorted((place / "starts").glob("*.json"))
    code, out = run(["lake", "build", "Shelf4.Network.Pins"], place)      # the statements on 18 once more
    say(f"pins of 18: {'failed' if code or 'warning:' in out else 'passed'}")
    if code or "warning:" in out:
        return 1
    code, out = run(["lake", "env", "lean", "checks/Audit.lean"], place)
    say(re.sub(r"(?m)^\S+: info: ", "", out.strip())[-2000:])
    say(f"audit: {'failed' if code else 'passed'}")
    if code or any(f"program: {p}{n} is that of the theorems" not in out for n in PROGRAMS for p in ("", "data/")) or any(f"program: {n} is that of the theorems on both editions" not in out for n in FIRST) or any(f"program: data/{n} is that of the theorems" not in out for n in NEW) or "one definition: " not in out or any(f"file: starts/{f.name} is that of the theorems" not in out for f in starts) or any(f"program: ../../../examples/{n}/program.json is that of the theorems" not in out for n in FILES) or not starts:
        return 1
    with tempfile.TemporaryDirectory() as made:                         # the documents of Shelf4/FromFile are those that the shelf's runner makes
        for f in starts:
            code, out = run([sys.executable, "-B", str(place.parents[2] / "examples/run.py"), f.stem, "--prepare", "--records", str(Path(made) / f.stem)], place)
            if code or (Path(made) / f.stem / f"{f.stem}-input-1.start.json").read_bytes() != f.read_bytes():
                say(f"starts: examples/run.py makes another document than starts/{f.name} {out[-300:] if code else ''}")
                return 1
    say(f"starts: {len(starts)} documents, as examples/run.py makes them")
    if sources() != given:
        say("sources: a proof file changed a file while it was built or audited")
        return 1
    code, out = run([sys.executable, "-B", "../E3/checks/fingerprints.py", *write], place)
    say(out.strip()[-2000:])
    return int(bool(code) or "kernel again: " not in out)


def copy(tmp, built):
    skip = shutil.ignore_patterns("__pycache__", *([] if built else [".lake"]))
    for d in (HERE, *(HERE.parent / n for n in ("E3", "E3-shelf", "E4"))):
        shutil.copytree(d, tmp / d.relative_to(ROOT), ignore=skip)
    shutil.copytree(ROOT / "examples", tmp / "examples", ignore=skip)              # with run.py, which makes the documents of starts/
    for f in [f for f in SAME.values() if (ROOT / f).exists()]:
        (tmp / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / f, tmp / f)
    return tmp / HERE.relative_to(ROOT)


ALL = ["Shelf4/Code/Proved.lean", "Shelf4/Code/Content.lean", "Shelf4/Code/New.lean", "Shelf4/Code/Prices.lean", "Shelf4/Code/Same.lean"]
PRIME = """
theorem LoomE4.ShelfPrime.primeRun (σ : LoomE4.Schedule) (v : LoomE4.Value) (k : LoomE4.Pair) (o : LoomE4.Outcome) (h : LoomE4.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n c, v = question n c ∧ 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  let ⟨n, c, e, hp⟩ := wholeRun σ v k o h hy; ⟨n, c, e, hp.1, fun _ hd => hd⟩
"""
FAULTS = [
    ("a file: the start document of 08 asks about 11", "starts/08-prime-proof-tree.json", ":7,", ":11,"),
    ("a file: program 06 on the shelf reads the first field twice", "../../../examples/06-check-a-double/program.json", '"p1",\n            "idx1"', '"p1",\n            "idx0"'),
    ("a file: the theorem for any file of 03 leaves out the half", "Shelf4/FromFile/Small.lean", "m = n * (n + 1) / 2 := by", "m = n * (n + 1) := by"),
    ("a file: that for any file of 06 speaks of edition 3's profiles only, all proofs mended", "Shelf4/FromFile/Small.lean", "theorem double_any", "theorem double_any0", """
theorem LoomE4.FromFile.double_any {bytes : ByteArray} {t : LoomE4.Decode.J} (ht : LoomE4.Written.File bytes t)
    (c : LoomE4.Written.Coded.Carries t LoomE4.FromFile.p06.program LoomE4.FromFile.p06.declarations LoomE4.FromFile.p06.pool false) {o : LoomE4.Outcome}
    (h : LoomE4.Written.FileRuns bytes o) (yes : o.result = .returned (.case ⟨"truth", 2⟩ 1 (.tuple []))) :
    ∃ s n q more, LoomE4.Written.FileSays bytes s ∧ BothEditions.lower s.input = .tuple (.nat n :: .nat q :: more) ∧ n = 2 * q := LoomE4.FromFile.double_any0 ht c h yes
"""),
                                       # title, file, text, instead; no old text: put at the end; a fifth: the text everywhere, and this at the end
                                                 # a list as old text: other files too, each (file, text, instead)
                                                 # several files: a pattern, exchanged in all, and the end goes to the last; "mended" in the title: Lean must build it,
                                                 # and the pins must object too, when somebody writes the fingerprints anew without reading
    *((f"the file of {name(n)} asks another question", f"reference/lean/E4-shelf/data/{n}.json", None, None) for n in [*PROGRAMS, *NEW]),
    *((f"the shelf's file of {name(n)} has one blank more than that of the theorems", f"../../../{shelf}", None, " ") for n, shelf in SAME.items() if (ROOT / shelf).exists()),
    *((f"edition 3's program {n[:2]} asks another question", f"examples/{n}/program.json", None, None) for n in [*PROGRAMS, *FIRST]),
    ("on edition 4 the price is only an upper bound, all proofs mended", "Shelf4/Carry.lean", [
        ("Shelf4/Carry.lean", "theorem Behaves.carry ", "theorem Behaves.carry0 "), ("Shelf4/Carry.lean", "Behaves.carry (h", "Behaves.carry0 (h"),
        ("Shelf4/Older.lean", ":= Behaves.carry h", ":= Behaves.carry0 h")], """
theorem LoomE3.Behaves.carry {P : LoomE3.Program} {x : LoomE3.Value} {e : LoomE3.End} {p : LoomE3.Pair} (h : LoomE3.Behaves P none x e p) :
    ∃ q, LoomE4.Behaves P.on4 none (BothEditions.lift x) e.on4 q ∧ q ≤ p.on4 := ⟨_, h.carry0, Nat.le_refl _, Nat.le_refl _⟩
"""),
    ("what comes back to edition 3 is only that something returned, all proofs mended", "Shelf4/Carry.lean", [
        ("Shelf4/Carry.lean", "theorem returned_back ", "theorem returned_back0 "), ("Shelf4/First.lean", "returned_back", "returned_back0"),
        ("Shelf4/Older.lean", "returned_back", "returned_back0"),
        *((f"Shelf4/FromFile/{n}.lean", "returned_back", "returned_back0") for n in ("Prime", "Pell", "Code", "Small"))], """
theorem LoomE3.returned_back {P : LoomE3.Program} {σ : LoomE4.Schedule} {y w : LoomE4.Value} {k : LoomE4.Pair} {o : LoomE4.Outcome}
    (h : LoomE4.Runs P.on4 σ y k o) (hr : o.result = .returned w) :
    ∃ v k₀ o₀, LoomE3.Runs P none (BothEditions.lower y) k₀ o₀ ∧ o₀.result = .returned v := ⟨_, LoomE3.returned_back0 h hr⟩
"""),
    ("the theorem on 03 for edition 4 speaks of numbers only, all proofs mended", "Shelf4/First.lean", [
        ("Shelf4/First.lean", "theorem whole (y : Value) : Returns LoomE3.First03", "theorem whole0 (y : Value) : Returns LoomE3.First03"),
        ("Shelf4/FromFile/Small.lean", "First03.whole", "First03.whole0")], """
theorem LoomE4.First03.whole (y : LoomE4.Value) (_ : ∃ n, y = .nat n := by exact ⟨_, rfl⟩) :
    LoomE4.Returns LoomE3.First03.program.on4 y (BothEditions.lift (LoomE3.First03.answer (BothEditions.lower y))) (LoomE3.First03.price (BothEditions.lower y)).on4 := LoomE4.First03.whole0 y
"""),
    ("a shortest walk of 09 needn't be a cheapest one on edition 4, all proofs mended", "Shelf4/Older.lean", "theorem shortestRun", "theorem shortestRun0", """
theorem LoomE4.Older09.shortestRun {σ : LoomE4.Schedule} {k : LoomE4.Pair} {o : LoomE4.Outcome} (q : LoomE3.ShortestShelf.Input) (a b : Nat)
    (h : LoomE4.Runs LoomE3.ShortestShelf.program.on4 σ (BothEditions.lift q.encode) k o) (hr : o.result = .returned (.case ⟨"shortest", 1⟩ 0 (.tuple [.nat a, .nat b]))) :
    LoomE3.CertifiedWalk.Walk q.edges q.s q.t q.path ∧ LoomE3.CertifiedWalk.cost q.path = (a : Int) - (b : Int) :=
  let ⟨h1, h2, _⟩ := LoomE4.Older09.shortestRun0 q a b h hr; ⟨h1, h2⟩
"""),
    ("a yes of 11 no longer has Euler's count on edition 4, all proofs mended", "Shelf4/Older.lean", "theorem rotationRun", "theorem rotationRun0", """
theorem LoomE4.Older11.rotationRun {σ : LoomE4.Schedule} {y : LoomE4.Value} {k : LoomE4.Pair} {o : LoomE4.Outcome} (h : LoomE4.Runs LoomE3.ShelfPlanar.program.on4 σ y k o)
    (hr : o.result = .returned (.case ⟨"planar", 3⟩ 0 (.tuple []))) : ∃ n E R darts faces forest,
      y = BothEditions.lift (LoomE3.ShelfPlanar.question n E R darts faces forest) ∧ (∀ e ∈ E, e.1 < n ∧ e.2 < n) ∧ LoomE3.ShelfPlanar.Rotation n E R :=
  let ⟨n, E, R, D, F, A, hy, hE, h, _⟩ := LoomE4.Older11.rotationRun0 h hr; ⟨n, E, R, D, F, A, hy, hE, h⟩
"""),
    ("on edition 4 only the first kind of yes of 12 says irreducible, all proofs mended", "Shelf4/Older.lean", "theorem irreducibleRun", "theorem irreducibleRun0", """
theorem LoomE4.Older12.irreducibleRun {σ : LoomE4.Schedule} {y : LoomE4.Value} {k : LoomE4.Pair} {o : LoomE4.Outcome} (h : LoomE4.Runs LoomE3.Poly12.Generated.program.on4 σ y k o)
    (hr : o.result = .returned (.case ⟨"answer", 3⟩ 1 (.tuple []))) : ∃ as c, y = BothEditions.lift (LoomE3.ShelfPoly.question as c) ∧ as.getLastD 0 = 1 ∧
      LoomE3.ShelfPoly.Irreducible (as.map fun a : Int => (a : Rat)) := LoomE4.Older12.irreducibleRun0 h (.inl hr)
"""),
    ("the price of 14 is no longer a formula on edition 4, all proofs mended", "Shelf4/Older.lean", [
        ("Shelf4/Older.lean", "theorem returns ", "theorem returns0 "), ("Shelf4/Older.lean", ":= returns d", ":= returns0 d")], """
theorem LoomE4.Older14.returns (d : Nat) (xs : List (Table14.Key × Nat)) (ks : List Table14.Key) (hx : ∀ c ∈ xs, c.1.length = d) (hk : ∀ j ∈ ks, j.length = d) :
    ∃ p, LoomE4.Returns LoomE3.TableShelf.program.on4 (BothEditions.lift (LoomE3.TableShelf.input d xs ks)) (.nat (ks.map fun j => LoomE3.TableShelf.lastNat 0 j xs).sum) p :=
  ⟨_, LoomE4.Older14.returns0 d xs ks hx hk⟩
"""),
    ("edition 4 may refuse what edition 3 lets in, all proofs mended", "Shelf4/Enters.lean", [
        ("Shelf4/Enters.lean", "theorem enters_on4 ", "theorem enters_on4_both "), ("Shelf4/Older.lean", "enters_on4 ", "enters_on4_both ")], """
theorem LoomE3.enters_on4 (P : LoomE3.Program) (σ : LoomE3.Schedule) (x : LoomE3.Value)
    (h : P.on4.enters (σ.map LoomE3.Interrupt.on4) (BothEditions.lift x) = true) : P.enters σ x = true := LoomE3.enters_on4_both P σ x ▸ h
"""),
    ("the program of 05 is written otherwise for edition 4", "Shelf4/Carry.lean", "⟨P.declared.map choice, P.defs.map Def.on4, P.entry⟩", "⟨P.declared.map choice, P.defs.map Def.on4 ++ P.defs.map Def.on4, P.entry⟩"),
    ("a yes of 16 no longer says prime, all proofs mended", "Shelf4/Proth/Proved.lean", "theorem prothRun", "theorem prothRunPrime", """
theorem LoomE4.ProthShelf.prothRun {x : LoomE4.Value} {σ : LoomE4.Schedule} {k : LoomE4.Pair} {o : LoomE4.Outcome} (h : LoomE4.Runs ProthGenerated.program σ x k o) (hr : o.result = .returned (.nat 1)) :
    ∃ n c e a : Nat, x = LoomE4.ProthShelf.input n c e a ∧ LoomE4.ProthShelf.Good n c e a :=
  let ⟨n, c, e, a, h1, h2, _⟩ := LoomE4.ProthShelf.prothRunPrime h hr; ⟨n, c, e, a, h1, h2⟩
"""),
    ("a right certificate of 16 needn't get its yes, all proofs mended", "Shelf4/Proth/Proved.lean", "theorem yes_iff_good", "theorem yes_iff_good_both", """
theorem LoomE4.ProthShelf.yes_iff_good (x : LoomE4.Value) : (∃ σ k o, LoomE4.Runs ProthGenerated.program σ x k o ∧ o.result = .returned (.nat 1)) →
    ∃ n c e a : Nat, x = LoomE4.ProthShelf.input n c e a ∧ LoomE4.ProthShelf.Good n c e a := (LoomE4.ProthShelf.yes_iff_good_both x).1
"""),
    ("the price of 16 is no longer a formula, all proofs mended", "Shelf4/Proth/Cost.lean", "allowance_returns", "allowance_returns_formula", """
theorem LoomE4.ProthShelf.Price.allowance_returns (x : LoomE4.Value) : ∃ v p, LoomE4.Returns ProthGenerated.program x v p :=
  let ⟨v, h⟩ := LoomE4.ProthShelf.Price.allowance_returns_formula x; ⟨v, _, h⟩
"""),
    ("in 17 no solution means anything, all proofs mended", "Shelf4/Rows/Math.lean", [
        ("Shelf4/Rows/Math.lean", "def Inconsistent (n:Nat) (rs:List Nat) : Prop := ¬∃ x,Solves n rs x", "def Inconsistent (_n:Nat) (_rs:List Nat) : Prop := True\ndef Inconsistent0 (n:Nat) (rs:List Nat) : Prop := ¬∃ x,Solves n rs x"),
        ("Shelf4/Rows/Math.lean", "    (h:combine rs y=2^n) : Inconsistent n rs := by", "    (_h:combine rs y=2^n) : Inconsistent n rs := trivial\ntheorem contradiction_sound0 (n:Nat) (rs:List Nat) (y:Nat)\n    (h:combine rs y=2^n) : Inconsistent0 n rs := by"),
        ("Shelf4/Rows/Existence.lean", "(h : Inconsistent n rs) :", "(h : Inconsistent0 n rs) :"),
        ("Shelf4/Rows/Existence.lean", "have hinc : Inconsistent n (ts", "have hinc : Inconsistent0 n (ts"),
        ("Shelf4/Rows/Whole.lean", "    RowsMath.Inconsistent n rs ↔ ∃ w", "    RowsMath.Inconsistent0 n rs ↔ ∃ w"),
        ("Shelf4/Rows/Whole.lean", "exact contradiction_sound n rs w", "exact contradiction_sound0 n rs w")], None),
    ("in 17 the certificate of a system without a solution may be too long, all proofs mended", "Shelf4/Rows/Existence.lean", [
        ("Shelf4/Rows/Existence.lean", "theorem inconsistent_has_combination", "theorem has_combination"),
        ("Shelf4/Rows/Existence.lean", "end RowsMath", "theorem inconsistent_has_combination (n : Nat) (rs : List Nat) (hr : ∀ r ∈ rs, r < 2^(n+1)) (h : Inconsistent n rs) :\n    ∃ y, combine rs y = 2^n := let ⟨y, _, h⟩ := has_combination n rs hr h; ⟨y, h⟩\nend RowsMath"),
        ("Shelf4/Rows/Whole.lean", "RowsMath.inconsistent_has_combination", "RowsMath.has_combination")], None),
    ("the allowance of 17 is larger than the page says, and the run needn't be the only one, all proofs mended", "Shelf4/Rows/Allowance.lean", r"theorem enough_unsat", r"theorem enough_unsat_formula", """
open LoomE4 LoomE4.ShelfRows RowsMath Classical in
theorem LoomE4.ShelfRows.Price.enough_unsat (n:Nat) (rs:List Nat) (w b:Nat) (hv:Valid n rs) (hw:w<2^rs.length) (k:Pair) (hk:LoomE4.ShelfRows.Price.grant n rs.length (b+1)≤k):
    ∃ o, Runs program none (question n rs 1 w) k o ∧ o.result=.returned (if combine rs w=2^n then yesUnsat else no) :=
  let ⟨o, h1, _, h3, _⟩ := LoomE4.ShelfRows.Price.enough_unsat_formula n rs w (b+1) hv hw k hk; ⟨o, h1, h3⟩
"""),
    ("the theorems on 17 speak of a program with one definition more", "Shelf4/Rows/Program.lean", "def_unsat,def_main],7⟩", "def_unsat,def_main,def_main],7⟩"),
    ("in 18 nothing is ever sorted, all proofs mended", "Shelf4/Network/Zeros.lean", [
        ("Shelf4/Network/Zeros.lean", "SortedN", "SortedN0"), ("Shelf4/Network/Rearranged.lean", "SortedN", "SortedN0"),
        ("Shelf4/Network/Sound.lean", "exact badAll_setbit_witness n cs (starts n) (starts_init n) (starts_bound n) j ht",
         "exact have h := badAll_setbit_witness n cs (starts n) (starts_init n) (starts_bound n) j ht; ⟨h.1, h.2.1, h.2.2.1, id⟩")],
     "\ndef LoomE4.Network.SortedN (_ : List Nat) : Prop := False\n"),
    ("in 18 every list is zeros and ones, all proofs mended", ["Shelf4/Network/Zeros.lean"], r"\b(binary|zeroOne|badAll_setbit_witness)\b", r"\g<1>0", """
namespace LoomE4.Network
def binary (_ : List Nat) : Prop := True
theorem zeroOne (n : Nat) (cs : List Cmp) : sorts n cs ↔ ∀ xs : List Nat, xs.length = n → binary xs → SortedN (run cs xs) :=
  ⟨fun h xs hx _ => h xs hx, fun h xs hx => h xs hx trivial⟩
theorem badAll_setbit_witness (n : Nat) (cs : List Cmp) (columns : List Nat) (hinit : initial n columns) (hb : bounded (2^n) columns) (j : Nat)
    (hs : (badAll (2^n) (runPacked cs columns)).testBit j = true) :
    j < 2^n ∧ (inputBits n j).length = n ∧ binary (inputBits n j) ∧ ¬ SortedN (run cs (inputBits n j)) :=
  have h := badAll_setbit_witness0 n cs columns hinit hb j hs
  ⟨h.1, h.2.1, trivial, h.2.2.2⟩
end LoomE4.Network
"""),
    ("a yes of 18 speaks only of inputs that are sorted already, all proofs mended", "Shelf4/Network/Sound.lean", [
        ("Shelf4/Network/Sound.lean", " ∃ n cs, v = question n cs ∧ valid n cs ∧\n  ((o = yes ∧ (∀ xs : List Nat, xs.length = n → List.Perm (run cs xs) xs ∧", " ∃ n cs, v = question n cs ∧ valid n cs ∧\n  ((o = yes ∧ (∀ xs : List Nat, xs.length = n → List.Pairwise (fun a b => a ≤ b) xs → List.Perm (run cs xs) xs ∧"),
        ("Shelf4/Network/Sound.lean", "  exact ⟨n, cs, hv, hvalid, he.symm ▸ hs⟩", "  subst he\n  exact ⟨n, cs, hv, hvalid, hs.imp (fun h => ⟨h.1, fun xs hx _ => h.2 xs hx⟩) id⟩")], None),
    ("the sieve of 19 stops one p too early", "Shelf4/Count/Sieve.lean", "if _h : p * p < n then", "if _h : p * p + 1 < n then"),
    ("the program of 19 in Lean strikes with or", "Shelf4/Count/Program.lean", '⟨"strike", "s2"⟩ .band', '⟨"strike", "s2"⟩ .bor'),
    ("the theorem on 19 speaks only of runs that nobody interrupts, all proofs mended", "Shelf4/Count/Proved.lean", "countRun (σ : Schedule)", "countRun (σ : Schedule) (_ : σ = none)", ""),
    ("the primes below n are what the program answers, all proofs mended", ["Shelf4/Count/Proved.lean"], r"\b(countRun|countReturns)\b", r"\g<1>0", """
namespace LoomE4.ShelfCount
noncomputable def answers (n : Nat) : List Nat := match program.value program.entry [.nat n] with | some (.nat k) => List.replicate k 0 | _ => []
theorem answers_length (n : Nat) : (answers n).length = (Count.primesBelow n).length := by rw [answers, count_value]; simp
theorem countRun (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (v : Value) (h : Runs program σ x k o) (hv : o.result = .returned v) :
    (∃ n, x = .nat n ∧ v = .nat (answers n).length) ∨ ((∀ n, x ≠ .nat n) ∧ v = .case ⟨"option", 2⟩ 0 (.tuple [])) := by
  simpa only [answers_length] using countRun0 σ x k o v h hv
theorem countReturns (n : Nat) : ∃ p, Returns program (.nat n) (.nat (answers n).length) p := by rw [answers_length]; exact countReturns0 n
end LoomE4.ShelfCount
"""),
    ("the program of 20 in Lean takes or for and", "Shelf4/Graph/Program.lean", '⟨"bit","s0"⟩ .band', '⟨"bit","s0"⟩ .bor'),
    ("the theorem on 20 speaks only of runs that nobody interrupts, all proofs mended", "Shelf4/Graph/Answered.lean", "theorem graphRun {σ v k o a} (h :", "theorem graphRun {σ v k o a} (_ : σ = none) (h :", ""),
    ("in the graph on 42 points a point is joined to itself", "Shelf4/Graph/FortyTwo.lean", "[2280274621574,", "[2280274621575,"),
    ("in 21 the least number may be too large, all proofs mended", "Shelf4/Colours/Meaning.lean", [
        ("Shelf4/Colours/Meaning.lean", "∀ l, l < k → ¬ ∃ f, Colouring n rows l f", "∀ l, l + 1 < k → ¬ ∃ f, Colouring n rows l f"),
        ("Shelf4/Colours/Proved.lean", "  · rintro l hl ⟨f, hf, hd⟩", "  · rintro l hl' ⟨f, hf, hd⟩\n    have hl : l < 4 := by omega")], None),
    ("the program of 21 in Lean lets joined points have one colour", "Shelf4/Colours/Program.lean", '⟨"edges", "s45"⟩ (.nat 4)', '⟨"edges", "s45"⟩ (.nat 1)'),
    ("the theorem on 21 speaks only of allowances above 0, all proofs mended", "Shelf4/Colours/Proved.lean", "coloursRun", "coloursRun0", """
theorem LoomE4.Colours.coloursRun {σ : LoomE4.Schedule} {x : LoomE4.Value} {a : LoomE4.Pair} {o : LoomE4.Outcome} (h : LoomE4.Runs program σ x a o)
    (hr : o.result = .returned (.nat 1)) (_ : 0 < a.W) : ∃ n k rows c q, x = input n k rows c q ∧ Right n k rows c q ∧ Graph n rows ∧ Least n rows k := coloursRun0 h hr
"""),
    ("the allowance of 21 is too small by one comparison", "Shelf4/Colours/Allowance.lean", "let cmp := 31 +", "let cmp := 30 +"),
    ("the allowance of 21 helps only the graph without points, all proofs mended", "Shelf4/Colours/Allowance.lean", [("Shelf4/Colours/Allowance.lean", "theorem enough ", "theorem enough0 "),
        ("Shelf4/Colours/Allowance.lean", ":= enough hg ha", ":= enough0 hg ha")], """
theorem LoomE4.Colours.enough {n k : Nat} {rows c q : List Nat} (h : Right n k rows c q) {a : LoomE4.Pair} (ha : allowance n k ≤ a) (_ : n = 0) :
    ∃ o, LoomE4.Runs program none (input n k rows c q) a o ∧ o.result = .returned (.nat 1) ∧ LoomE4.total o.trace ≤ allowance n k := enough0 h ha
"""),
    ("a yes of 22 speaks of the input of zeros only, all proofs mended", "Shelf4/Circuits/Answered.lean", "circuitsRun", "circuitsRun0", """
theorem LoomE4.Circuits.circuitsRun {σ : LoomE4.Schedule} {x w : LoomE4.Value} {k : LoomE4.Pair} {o : LoomE4.Outcome} (h : LoomE4.Runs program σ x k o)
    (hr : o.result = .returned w) (hw : w = yes ∨ ∃ j, w = no j) :
    ∃ n a b, x = question n a b ∧ 0 < n ∧ validAt n a ∧ validAt n b ∧
      ((w = yes ∧ lastLine n (fun _ => false) a = lastLine n (fun _ => false) b) ∨
        ∃ j, w = no j ∧ j < 2 ^ n ∧ lastLine n (fun i => j.testBit i) a ≠ lastLine n (fun i => j.testBit i) b) :=
  let ⟨n, a, b, h1, h2, h3, h4, h5⟩ := circuitsRun0 h hr hw; ⟨n, a, b, h1, h2, h3, h4, h5.imp (fun h => ⟨h.1, h.2 _⟩) id⟩
"""),
    ("in 22 a gate 1 is an and, in the words of the theorem", "Shelf4/Circuits/Columns.lean", "else if op=1 then a||b", "else if op=1 then a&&b"),
    ("the program of 22 in Lean has an or for the xor", "Shelf4/Circuits/Program.lean", ".bxor", ".bor", ""),
    ("the program of 23 in Lean has an or for the and", "Shelf4/Refute/Program.lean", ".band", ".bor", ""),
    ("the theorem on 23 speaks only of runs that nobody interrupts, all proofs mended", "Shelf4/Refute/Proved.lean", "refutationRun", "refutationRun0", """
theorem LoomE4.Refute.refutationRun {σ : LoomE4.Schedule} {x : LoomE4.Value} {g : LoomE4.Pair} {o : LoomE4.Outcome} (h : LoomE4.Runs program σ x g o)
    (hr : o.result = .returned (.nat 1)) (_ : σ = none) : ∃ F steps, x = input F steps ∧ NoSolution F := refutationRun0 h hr
"""),
    ("in 23 only a formula with one clause or none has no solution, all proofs mended", "Shelf4/Refute/Meaning.lean", [
        ("Shelf4/Refute/Meaning.lean", "def NoSolution (F : List Clause) : Prop := ¬", "def NoSolution (F : List Clause) : Prop := F.length ≤ 1 → ¬"),
        ("Shelf4/Refute/Proved.lean", "by rw [input, hF], fun ⟨a, ha⟩", "by rw [input, hF], fun _ ⟨a, ha⟩")], None),
    ("the cap of 25 forgets one product of a square", "Shelf4/Squares/Cap/Tariff.lean", "+3*((b+S)*(b+S))", "+2*((b+S)*(b+S))"),
    ("the cap of 25 holds only for weights that aren't below 0, all proofs mended", "Shelf4/Squares/Cap/Whole.lean", "theorem capped", "theorem capped0", """
theorem LoomE4.SquaresCap.capped (h s : Nat) (P : LoomE4.SquaresCap.Poly25) (W : List LoomE4.SquaresCap.Weight25) (hh : 0 < h) (hP : ∀ u ∈ P, ∀ d ∈ u.2.2, d < h + h - 1)
    (hW : ∀ w ∈ W, ∀ u ∈ w.2.2, ∀ d ∈ u.2.2, d < h) (_ : ∀ w ∈ W, w.2.1 = 0) :
    LoomE4.Caps.Capped LoomE4.Squares.program (LoomE4.SquaresCap.input h s P W) (LoomE4.SquaresCap.cap h s P W) := LoomE4.SquaresCap.capped0 h s P W hh hP hW
"""),
    ("the cap of 10 is too small by one comparison in each row", "Shelf4/Pell/Cap/Counts.lean", "vec [110,7,10,19", "vec [110,7,10,18"),
    ("the cap of 10 holds only for a question without a row, all proofs mended", "Shelf4/Pell/Cap/Whole.lean", "theorem capped", "theorem capped0", """
theorem LoomE4.PellCap.capped (d x y mode a0 : Nat) (rows : List LoomE4.PellBound.Row) (_ : rows = []) :
    LoomE4.Caps.Capped LoomE4.ShelfPell.program (LoomE4.PellCap.input d x y mode a0 rows) (LoomE4.PellCap.cap d x y mode a0 rows) := LoomE4.PellCap.capped0 d x y mode a0 rows
"""),
    ("the cap of 23 is too small by one read", "Shelf4/Cap/Tariff.lean", "⟨68+54*B", "⟨67+54*B"),
    ("the cap of 23 holds only for evidence without a step, all proofs mended", "Shelf4/Refute/Cap/Whole.lean", "theorem capped", "theorem capped0", """
theorem LoomE4.RefuteCap.capped (F : List LoomE4.RefuteCap.Clause) (S : List LoomE4.RefuteCap.Step) (_ : S = []) :
    LoomE4.Caps.Capped LoomE4.Refute.program (LoomE4.RefuteCap.input F S) (LoomE4.RefuteCap.cap F S) := LoomE4.RefuteCap.capped0 F S
"""),
    ("a cap speaks only of runs with exactly that much, all proofs mended", "Shelf4/Cap/Runs.lean", [("Shelf4/Cap/Runs.lean", "∃ v, ∀ k, c ≤ k →", "∃ v, ∀ k, c = k →"),
        ("Shelf4/Cap/Runs.lean", "(hyes ⟨Nat.le_trans hc.1 hk.1, Nat.le_trans hc.2 hk.2⟩).1", "(hyes (hk ▸ hc)).1")], None),
    ("the program of 25 in Lean shifts the wrong way", "Shelf4/Squares/Program.lean", ".shl", ".shr", ""),
    ("25 speaks of whole numbers only, all proofs mended", "Shelf4/Squares/Proved.lean", "neverNegative", "neverNegative0", """
theorem LoomE4.Squares.neverNegative {σ : LoomE4.Schedule} {h s : Nat} {P : Poly} {W : LoomE4.Value} {g : LoomE4.Pair} {o : LoomE4.Outcome}
    (hrun : LoomE4.Runs program σ (.tuple [.nat h, .nat s, polyVal P, W]) g o) (hr : o.result = .returned (.nat 1)) (y : Nat → Int) : 0 ≤ eval y P := neverNegative0 hrun hr y
"""),
    ("a quotient of a negative number is rounded towards 0", "Shelf4/Signed/Library.lean", '⟨"dividePositive", "s42"⟩ (.nat 1)', '⟨"dividePositive", "s42"⟩ (.nat 0)'),
    ("the remainder of a signed division may be as large as the divisor, all proofs mended", "Shelf4/Signed/Proved.lean", [
        ("Shelf4/Signed/Proved.lean", "theorem divide_value", "theorem divide_value0"), ("Shelf4/Fractions/Proved.lean", "Signed.divide_value ", "Signed.divide_value0 ")], """
theorem LoomE4.Signed.divide_value {P : LoomE4.Program} {at_ : Nat → Nat} (h : LoomE4.Signed.Has P at_) {v : LoomE4.Value} {x : Int} (hv : LoomE4.Signed.Stands v x) {d : Nat} (hd : 0 < d) :
    ∃ (q : Int) (r : Nat), P.value (at_ 9) [v, .nat d] = some (.tuple [LoomE4.Signed.signed q, .nat r]) ∧ x = q * d + r ∧ r ≤ d :=
  let ⟨q, r, a, b, c⟩ := LoomE4.Signed.divide_value0 h hv hd; ⟨q, r, a, b, Nat.le_of_lt c⟩
"""),
    ("a product shown by 12 on edition 4 no longer says that no factor is a constant, all proofs mended", "Shelf4/Older.lean", "theorem productRun {", "theorem productRun0 {", """
open BothEditions LoomE3.ShelfPoly LoomE3.Poly12.Generated in
theorem LoomE4.Older12.productRun {σ : LoomE4.Schedule} {y : LoomE4.Value} {k : LoomE4.Pair} {o : LoomE4.Outcome} (h : LoomE4.Runs program.on4 σ y k o) (hr : o.result = .returned (.case ⟨"answer", 3⟩ 0 (.tuple []))) :
    ∃ as bs cs, y = lift (question as (factors bs cs)) ∧ as.getLastD 0 = 1 ∧ IsProduct (fractions as) (fractions bs) (fractions cs) :=
  let ⟨as, bs, cs, e, h1, h2, _⟩ := LoomE4.Older12.productRun0 h hr; ⟨as, bs, cs, e, h1, h2⟩
"""),
    ("in 24 right multipliers get their yes only if there is an unknown, all proofs mended", "Shelf4/Inequalities/Exists.lean", [
        ("Shelf4/Inequalities/Exists.lean", "theorem accepts_noSolution ", "theorem accepts_noSolution0 "), ("Shelf4/Inequalities/Exists.lean", "(accepts_noSolution (ask", "(accepts_noSolution0 (ask"),
        ("Shelf4/Inequalities/Exists.lean", "/-- A point that reaches g n,", """theorem accepts_noSolution {Y : Value} {y : Nat → Int} (hx : Asks x n m a s (.case ⟨"evidence", 3⟩ 1 Y)) (hY : Numbers Y m y) (hw : Written Y m s)
    (_ : 0 < n) (h : Refutes m n (fun i j => (a i j : Rat)) s (fun i => (a i n : Rat)) fun i => (y i : Rat)) : program.value 12 [x] = some noSolution := accepts_noSolution0 hx hY hw h

/-- A point that reaches g n,""")], None),
    ("a yes of 24 for the best value says only that some solutions are no better, all proofs mended", "Shelf4/Inequalities/Answered.lean", "inequalitiesRun", "inequalitiesRun0", """
open LoomE4 LoomE4.Inequalities in
theorem LoomE4.Inequalities.inequalitiesRun {σ : Schedule} {x : Value} {k : Pair} {o : Outcome} (h : Runs program σ x k o) :
    (o.result = .returned solution → ∃ n m a s W d, 0 < d ∧ (∃ ws, W = .tuple ws ∧ ws.length = n) ∧ (0 < m → ∀ j, j < n → IsNum W⟦j⟧) ∧
      Asks x n m a s (.case ⟨"evidence", 3⟩ 0 (.tuple [W, .nat d])) ∧ SolvesRows n m a s (at_point W d)) ∧
    (o.result = .returned noSolution → ∃ n m a s Y, Asks x n m a s (.case ⟨"evidence", 3⟩ 1 Y) ∧ ¬ ∃ z, SolvesRows n m a s z) ∧
    (o.result = .returned largest → ∃ n m a s G g K Y W d, 0 < d ∧ Numbers G (n + 1) g ∧ (∃ ws, W = .tuple ws ∧ ws.length = n) ∧ (∀ j, j < n → IsNum W⟦j⟧) ∧
      Asks x n m a s (.case ⟨"evidence", 3⟩ 2 (.tuple [G, K, Y, W, .nat d])) ∧ SolvesRows n m a s (at_point W d) ∧
      (sum n fun j => (g j : Rat) * at_point W d j) = g n) :=
  have ⟨h1, h2, h3⟩ := inequalitiesRun0 h
  ⟨h1, h2, fun hr => let ⟨n, m, a, s, G, g, K, Y, W, d, a1, a2, a3, a4, a5, a6, a7, _⟩ := h3 hr; ⟨n, m, a, s, G, g, K, Y, W, d, a1, a2, a3, a4, a5, a6, a7⟩⟩
"""),
    ("in 24 a row with < holds on its border, in the words of the theorem", "Shelf4/Inequalities/Math.lean", "  | .lt, u, v => u < v", "  | .lt, u, v => u ≤ v"),
    ("the program of 24 in Lean lets 0 <= 0 count as a contradiction", "Shelf4/Inequalities/Program.lean", '(.lit ⟨"refutes", "s45"⟩ (.nat 1))', '(.lit ⟨"refutes", "s45"⟩ (.nat 0))'),
    ("a sum of fractions adds the denominators", "Shelf4/Fractions/Library.lean", '⟨"fracAdd", "s18"⟩ .mul', '⟨"fracAdd", "s18"⟩ .add'),
    ("the rest of a fraction may be 1, all proofs mended", "Shelf4/Fractions/Proved.lean", "theorem wholeRest_value", "theorem wholeRest_value0", """
theorem LoomE4.Fractions.wholeRest_value {P : LoomE4.Program} {at_ : Nat → Nat} (h : LoomE4.Fractions.Has P at_) {v : LoomE4.Value} {x : Rat} (hv : LoomE4.Fractions.Means v x) :
    P.value (at_ 18) [v] = some (.tuple [LoomE4.Signed.signed x.floor, LoomE4.Fractions.fraction (x - x.floor)]) ∧ 0 ≤ x - x.floor ∧ x - x.floor ≤ 1 :=
  let ⟨a, b, c⟩ := LoomE4.Fractions.wholeRest_value0 h hv; ⟨a, b, Rat.le_of_lt c⟩
"""),
    ("a proof is missing", "Shelf4/Prime/Proved.lean", "  exact ⟨n, c, hv, good_prime (good_of_yes n c h)⟩", "  sorry"),
    ("an axiom is added", "Shelf4/Prime/Proved.lean", None, "\naxiom anything : False\n"),
    ("the examples of the audit are skipped", "Shelf4/Prime/Proved.lean", "import Shelf4.Prime.Tree\n", """import Shelf4.Prime.Tree
import Lean.Elab.Command
@[command_elab Lean.Parser.Command.declaration] def LoomE4.skip : Lean.Elab.Command.CommandElab := fun s => do
  if s[1].isOfKind ``Lean.Parser.Command.example then pure () else Lean.Elab.throwUnsupportedSyntax
"""),
    ("an instance gives a sign in the theorem on 08 another meaning", "Shelf4/Prime/Proved.lean", "primeRun", "wholeRun", "\ninstance otherDvd : Dvd Nat := ⟨fun d n => d = 1 ∨ d = n⟩" + PRIME),
    ("a notation gives a sign in the theorem on 08 another meaning", "Shelf4/Prime/Proved.lean", "primeRun", "wholeRun", '\nnotation:50 (priority := high) a:51 " ∣ " b:51 => (a = 1 ∨ a = b)' + PRIME),
    ("a macro skips the examples of the audit", "Shelf4/Prime/Proved.lean", None, """
@[macro Lean.Parser.Command.declaration] def skipExamples : Lean.Macro := fun s =>
  if s[1].isOfKind `Lean.Parser.Command.example then pure Lean.mkNullNode else Lean.Macro.throwUnsupported
"""),
    ("two files prove each other's axiom, so that together they show none", ["Shelf4/Prime/Proved.lean", "Shelf4/Code/Proved.lean"], r"\Z",
     lambda m: "\naxiom LoomE4.{0} : False\ntheorem LoomE4.{1} : False := LoomE4.{0}\n".format(*("ab" if "namespace LoomE4.ShelfPrime" in m.string else "ba"))),
    ("a proof is missing, and Lean is told not to warn", "Shelf4/Prime/Proved.lean", None, "\nset_option warn.sorry false in\nprivate theorem later : 1 = 2 := sorry\n"),
    ("a proof trusts the compiler", "Shelf4/Prime/Proved.lean", None, "\ntheorem counted : (List.range 1000).length = 1000 := by native_decide\n"),
    ("a false theorem goes in past the kernel, in the file that holds the others together", "Shelf4.lean", "import Shelf4.Prime.Bridge\n", "import Shelf4.Prime.Bridge\nimport Lean.Elab.Command\n",
     "\nrun_cmd Lean.Elab.Command.liftCoreM <| Lean.withOptions (fun o => o.set `debug.skipKernelTC true) <| Lean.addDecl (.thmDecl { name := `LoomE4.no, levelParams := [], type := Lean.mkConst ``False, value := Lean.mkConst ``True.intro })\n"),
    ("a proof file changes the audit while it is built", "Shelf4/Prime/Proved.lean", "import Shelf4.Prime.Tree\n", "import Shelf4.Prime.Tree\nimport Lean.Elab.Command\n",
     "\nrun_cmd do IO.FS.writeFile \"checks/Audit.lean\" ((← IO.FS.readFile \"checks/Audit.lean\") ++ \"\\n\")\n"),
    ("honest, must pass: what a proof file may well have", "Shelf4/Prime/Proved.lean", "import Shelf4.Prime.Tree\n", "import Shelf4.Prime.Tree\nimport Lean.Elab.Tactic\n", """
structure Point where
  x : Nat
  y : Nat
deriving Repr, DecidableEq, Hashable
deriving instance Hashable, Ord for LoomE4.Pair
class Sized (α : Type) where
  size : α → Nat
instance : Sized Nat := ⟨(· + 1)⟩
instance evenSetoid : Setoid Nat := ⟨fun a b => a % 2 = b % 2, fun _ => rfl, fun h => h.symm, fun h g => h.trans g⟩
open Lean Elab Term in
elab "seven" : term => return mkNatLit 7
macro "both" t:tactic : tactic => `(tactic| constructor <;> $t)
theorem sevens : seven = 7 ∧ Sized.size 6 = 7 := by both rfl
def advice : String := "no axiom, no sorry, no implemented_by /- and no comment"
unsafe def fastImpl (n : Nat) : Nat := n + n
@[implemented_by fastImpl] def slowDouble (n : Nat) : Nat := 2 * n
partial def climb (n : Nat) : Nat := if n > 9 then n else climb (n + 1)
private theorem hidden (n : Nat) : 0 < n + 1 := Nat.succ_pos n
open Classical in
noncomputable def pick (p : Nat → Prop) : Nat := if h : ∃ n, p n then choose h else 0
def same3 (a b : Nat) : Bool := a == b
"""),
    ("a value may come from a wrong branch", "Shelf4/Meaning.lean", "| (i, e) :: rest => if i = j then", "| (i, e) :: rest => if i ≤ j then"),
    ("the program of 08 adds where it should multiply", "Shelf4/Prime/Program.lean", '(.prim ⟨"mul", "n0"⟩ .mul', '(.prim ⟨"mul", "n0"⟩ .add'),
    ("the theorems on 08 speak of a program with one definition more", "Shelf4/Prime/Arithmetic.lean", "abbrev program := Generated.program",
     "abbrev program : Program := ⟨Generated.program.declared, Generated.program.defs ++ [Generated.definition_mul], Generated.program.entry⟩"),
    ("1 is prime", "../E3-shelf/Shelf/Prime/Lucas.lean", "Prop := 2 ≤ n ∧ ∀ d", "Prop := 1 ≤ n ∧ ∀ d"),
    ("a right certificate needn't have the right product", "Shelf4/Prime/Tree.lean", "| done {n g fs prev} : GoodRows n g fs fs.length prev (n - 1)", "| done {n g fs prev acc} : GoodRows n g fs fs.length prev acc"),
    ("a price is off by one", "Shelf4/Prime/Proved.lean", "yes ⟨5734, 383⟩", "yes ⟨5733, 383⟩"),
    ("the theorem on 08 asks for an allowance, all proofs mended", "Shelf4/Prime/Proved.lean", "primeRun", "wholeRun", """
theorem LoomE4.ShelfPrime.primeRun (σ : LoomE4.Schedule) (v : LoomE4.Value) (k : LoomE4.Pair) (o : LoomE4.Outcome) (h : LoomE4.Runs program σ v k o)
    (hy : o.result = .returned yes) (_ : 1 ≤ k.W) : ∃ n c, v = question n c ∧ LoomE3.ShelfPrime.PrimeNat n := wholeRun σ v k o h hy
"""),
    ("the cost theorem only says that a run that ends was cheap, all proofs mended", "Shelf4/Cost/Answer.lean", "enough", "whole4", """
theorem LoomE4.Cost.enough (x : LoomE4.Value) (hx : x.ok LoomE4.ShelfPrime.program = true) (k : LoomE4.Pair) (hk : bound x ≤ k) (o : LoomE4.Outcome)
    (h : LoomE4.Runs LoomE4.ShelfPrime.program none x k o) : LoomE4.total o.trace ≤ bound x :=
  let ⟨_, _, _, hu, _, ht, _⟩ := whole4 x hx k hk; hu o h ▸ ht
theorem LoomE4.Cost.enough_good : True := trivial
"""),
    ("the formula is larger than the page says, all proofs mended", ["Shelf4/Cost/Checked.lean", "Shelf4/Cost/EntryPrimeBound.lean", "Shelf4/Cost/QuoteRead.lean", "Shelf4/Cost/RootNonprime.lean", "Shelf4/Cost/RootPrimeMalformed.lean", "Shelf4/Cost/Size.lean", "Shelf4/Cost/Whole.lean", "Shelf4/Cost/WholePrice.lean", "Shelf4/Cost/Answer.lean"],
     r"\b(bound|bound7|enough|enough_good|whole_returns)\b", r"\g<1>0", """
namespace LoomE4.Cost
open LoomE4.ShelfPrime
def bound (x : Value) : Pair := ⟨(bound0 x).W + 1, (bound0 x).C⟩
theorem smaller {x : Value} {k : Pair} (h : bound x ≤ k) : bound0 x ≤ k := ⟨Nat.le_trans (Nat.le_succ _) h.1, h.2⟩
theorem larger {x : Value} {p : Pair} (h : p ≤ bound0 x) : p ≤ bound x := ⟨Nat.le_trans h.1 (Nat.le_succ _), h.2⟩
theorem enough (x : Value) (hx : x.ok program = true) (k : Pair) (hk : bound x ≤ k) :
    ∃ v o, Runs program none x k o ∧ (∀ o', Runs program none x k o' → o' = o) ∧ o.result = .returned v ∧ total o.trace ≤ bound x ∧
      k = total o.trace + o.bal ∧ (v = yes ↔ ∃ n c, x = question n c ∧ Good n c) :=
  let ⟨v, o, h1, h2, h3, h4, h5⟩ := enough0 x hx k (smaller hk); ⟨v, o, h1, h2, h3, larger h4, h5⟩
theorem enough_good {n : Nat} {c : Value} (h : Good n c) (k : Pair) (hk : bound (question n c) ≤ k) :
    ∃ o, Runs program none (question n c) k o ∧ o.result = .returned yes := enough_good0 h k (smaller hk)
theorem bound7 : bound (question 7 cert7) = ⟨14302, 978⟩ := by decide +kernel
theorem whole_returns (x : Value) (hx : x.ok program = true) : ∃ v p, Returns program x v p ∧ p ≤ bound x :=
  let ⟨v, p, h, hp⟩ := whole_returns0 x hx; ⟨v, p, h, larger hp⟩
end LoomE4.Cost
"""),
    ("the length of a list doesn't count", "Shelf4/Cost/Size.lean", "    | .tuple fs => max (bits fs.length) (widths fs)", "    | .tuple fs => max 1 (widths fs)"),
    ("the rows for 10 may go on after the period", "../E3-shelf/Shelf/Pell/Period.lean", "r::r'::rs => rowOK d a0 u r ∧ 1<r.2.1 ∧ checkedRows", "r::r'::rs => rowOK d a0 u r ∧ 1≤r.2.1 ∧ checkedRows"),
    ("the theorem on 10 forgets that the rows are right, all proofs mended", "Shelf4/Pell/Acceptance.lean", "smallestRun", "wholeRun", """
theorem LoomE4.ShelfPell.smallestRun (v : LoomE4.Value) {σ : LoomE4.Schedule} {k : LoomE4.Pair} {o : LoomE4.Outcome} (hr : LoomE4.Runs LoomE4.ShelfPell.program σ v k o)
    (hy : o.result = .returned LoomE4.ShelfPell.yes) : ∃ d a0 x y rs, v = LoomE4.ShelfPell.inputV d a0 x y rs ∧
      0 < x ∧ 0 < y ∧ x * x = d * y * y + 1 ∧ ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X :=
  let ⟨d, a0, x, y, rs, e, _, _, h⟩ := wholeRun v hr hy; ⟨d, a0, x, y, rs, e, h⟩
"""),
    ("the program of 13 in Lean has an or for the xor", "Shelf4/Code/Program.lean", ".bxor", ".bor"),
    ("the program of 13 in Lean lets a row hold a 2", "Shelf4/Code/Program.lean", '(.lit ⟨"vecScan","s9"⟩ (.nat 1))', '(.lit ⟨"vecScan","s9"⟩ (.nat 2))'),
    ("the price of the new xor is one too low", "Shelf4/Code/Prices.lean", "xorBody (.nat ((a+b)%2)) ⟨23,1⟩", "xorBody (.nat ((a+b)%2)) ⟨22,1⟩"),
    ("any number is a least distance, all proofs mended", ALL, r"\bdistanceRun\b", "distanceRun0", """
def LoomE4.ShelfCode.Least (_ : Nat) (_ : List (List Nat)) (_ : Nat) : Prop := True
theorem LoomE4.ShelfCode.distanceRun (σ : LoomE4.Schedule) (v : LoomE4.Value) (k : LoomE4.Pair) (o : LoomE4.Outcome) (h : LoomE4.Runs LoomE4.ShelfCode.program σ v k o)
    (hy : o.result = .returned LoomE4.ShelfCode.yes) : ∃ n G d w l, v = LoomE4.ShelfCode.question n G d w l ∧ (∀ r ∈ G, LoomE3.ShelfCode.Binary n r) ∧ LoomE4.ShelfCode.Least n G d :=
  let ⟨n, G, d, w, l, e, hG, _⟩ := LoomE4.ShelfCode.distanceRun0 σ v k o h hy; ⟨n, G, d, w, l, e, hG, trivial⟩
"""),
    ("every value is a question about one code, all proofs mended", ALL, r"(?<!LoomE3\.ShelfCode\.)\b(question|distanceRun)\b", r"\g<1>0", """
def LoomE4.ShelfCode.question (_ : Nat) (_ : List (List Nat)) (_ : Nat) (w _ : LoomE4.Value) : LoomE4.Value := w
theorem LoomE4.ShelfCode.distanceRun (σ : LoomE4.Schedule) (v : LoomE4.Value) (k : LoomE4.Pair) (o : LoomE4.Outcome) (_ : LoomE4.Runs LoomE4.ShelfCode.program σ v k o)
    (_ : o.result = .returned LoomE4.ShelfCode.yes) : ∃ n G d w l, v = LoomE4.ShelfCode.question n G d w l ∧ (∀ r ∈ G, LoomE3.ShelfCode.Binary n r) ∧ LoomE3.ShelfCode.Least n G d :=
  ⟨3, [[1, 1, 1]], 3, v, v, rfl, by simp [LoomE3.ShelfCode.Binary], LoomE4.ShelfCode.sample_distance⟩
"""),
    ("an input of edition 4 is made from the answer of edition 3, all proofs mended", "Shelf4/Code/Same.lean", "same_yes", "same_yes0", """
namespace CodeBoth
open Classical in
noncomputable def other (v : LoomE3.Value) : LoomE4.Value :=
  if ∃ σ k o, LoomE3.Runs LoomE3.ShelfCode.program σ v k o ∧ o.result = .returned LoomE3.ShelfCode.yes then LoomE4.ShelfCode.sample13 3 else .nat 0
theorem same_yes (v : LoomE3.Value) : (∃ σ k o, LoomE3.Runs LoomE3.ShelfCode.program σ v k o ∧ o.result = .returned LoomE3.ShelfCode.yes) ↔
    ∃ σ k o, LoomE4.Runs LoomE4.ShelfCode.program σ (other v) k o ∧ o.result = .returned LoomE4.ShelfCode.yes := by
  unfold other; split
  · next h =>
    obtain ⟨o, ho, _, hg, _⟩ := LoomE4.ShelfCode.sample_yes ⟨4067, 250⟩
    exact ⟨fun _ => ⟨none, _, o, ho, (hg ⟨Nat.le_refl _, Nat.le_refl _⟩).1⟩, fun _ => h⟩
  · next h =>
    refine ⟨fun h' => absurd h' h, fun ⟨σ, k, o, hr, hy⟩ => ?_⟩
    obtain ⟨n, G, d, w, l, e, _⟩ := LoomE4.ShelfCode.distanceRun σ _ k o hr hy
    cases e
end CodeBoth
"""),
    ("the price of the new xor is that of another expression, all proofs mended", ALL, r"\bnewXorBits_compute\b", "newXorBits_compute0", """
def LoomE4.ShelfCode.cheapBody (a b : Nat) : LoomE4.Expr := .lit ⟨"xor", "s0"⟩ (.nat ((a + b) % 2))
theorem LoomE4.ShelfCode.newXorBits_compute (a b : Nat) (_ : a < 2) (_ : b < 2) :
    LoomE4.Computes LoomE4.ShelfCode.program [.nat a, .nat b] (LoomE4.ShelfCode.cheapBody a b) (.nat ((a + b) % 2)) ⟨1, 0⟩ := LoomE4.computes_lit
"""),
]


def faults(only=""):
    missed = 0
    chosen = [f for f in FAULTS if only in f[0]]
    if check(HERE, lambda x: None):              # else every fault would count as noticed
        print("this folder fails as it is, so no fault was tried")
        return 1
    for title, file, old, new, *more in chosen:
        with tempfile.TemporaryDirectory() as t:
            place = copy(Path(t), True)
            if isinstance(old, list):            # several texts, each (file, text, instead); then the end
                for name, a, b in old:
                    f = place / name
                    body = f.read_text(encoding="utf-8")
                    assert a in body, (title, a)
                    f.write_bytes(body.replace(a, b).encode("utf-8"))
                f = place / file
                f.write_bytes((f.read_text(encoding="utf-8") + (new or "")).encode("utf-8"))
            elif isinstance(file, list):
                for name in file:
                    f = place / name
                    f.write_bytes((re.sub(old, new, f.read_text(encoding="utf-8")) + ("".join(more) if name == file[-1] else "")).encode("utf-8"))
            elif file in DATA or file in SHELF:  # exchange the two operands of one operation
                f = Path(t) / file
                doc = json.loads(f.read_text(encoding="utf-8"))
                d, s = {**DATA, **SHELF}[file]
                d = doc["program"]["definitions"][d]
                (d["sites"][s][2] if s else d["rules"]).reverse()
                f.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
                if file in DATA and f.stem in SAME and (Path(t) / SAME[f.stem]).exists():           # the shelf's file with it, so that the audit has to notice
                    shutil.copy(f, Path(t) / SAME[f.stem])
            else:
                f = place / file
                body = f.read_text(encoding="utf-8")
                assert old is None or body.count(old) == 1 or more, title
                f.write_bytes((body + new if old is None else body.replace(old, new) + "".join(more)).encode("utf-8"))
            said = []
            code = check(place, lambda x: said.extend(str(x).splitlines()))
            built = "mended" not in title or any(l.startswith("build: passed") for l in said)
            pins = []
            if "mended" in title and code:
                check(place, lambda x: pins.extend(str(x).splitlines()), ["--write"])
                built = built and pins[-1] in ("audit: failed", "pins of 18: failed")
            good = not code if title.startswith("honest") else code and built
            missed += not good
            print(f"{'NOT BUILT, or the pins say nothing' if not built else 'passes' if not code else 'noticed'}{'' if good else ', WRONG'}: {title}: {(said or [''])[-1][:150]}", flush=True)
    print(f"{len(chosen) - missed} of {len(chosen)} as they should be")
    return 1 if missed or not chosen else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--faults" in sys.argv[1:]:
        return faults(*sys.argv[sys.argv.index("--faults") + 1:][:1])
    if "--fresh" not in sys.argv[1:]:
        return check(HERE)
    with tempfile.TemporaryDirectory() as t:
        return check(copy(Path(t), False))


if __name__ == "__main__":
    sys.exit(main())
