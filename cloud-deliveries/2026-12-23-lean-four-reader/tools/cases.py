#!/usr/bin/env python3
"""cases.py BORROW.lean SCRATCH: small pairs of an old text (O3) and a new one (N4) that borrows it, one for each danger in 1-GUARANTEES.md.
Every pair is built by lake with the given Borrow.lean. `stop` = the build should fail; a case that passes instead is a SILENT one.
The printed line of `#eval`/`#print axioms` shows what the new text then means."""
import re, shutil, subprocess, sys
from pathlib import Path
BORROW, TOP = Path(sys.argv[1]), Path(sys.argv[2])
OLD = "namespace LoomO3\ndef w : Nat := 1\ndef f : Nat := w + 1\ntheorem f_eq : f = 2 := rfl\ndef last : Nat := 9\nend LoomO3\n"
H = "import Borrow\n"
B = 'borrow "O3/LoomO3/A.lean"'
LAKE = '''name = "n4"
defaultTargets = ["LoomN4"]
[[input_dir]]
name = "text"
path = "../O3/LoomO3"
text = true
[[lean_lib]]
name = "Borrow"
[[lean_lib]]
name = "LoomN4"
needs = ["text"]
'''
# title, what should happen, old text, new text
CASES = [
 ("control", "pass", OLD, H + B + "\n#eval LoomN4.f\n"),
 ("G2 `without` a name that isn't there", "stop", OLD, H + B + " without g\n"),
 ("G2 `from` a name that isn't there", "stop", OLD, H + B + " from g\n"),
 ("G2 `until` a name that isn't there", "stop", OLD, H + B + " until g\n"),
 ("G2 `reading` words that aren't there", "stop", OLD, H + B + ' reading "zz" as "y"\n'),
 ("G2 a declaration left out that something needs", "stop", OLD, H + B + " without w\n"),
 ("G2 a declaration left out that nothing needs", "pass", OLD, H + B + " without last\n"),
 ("T1 replaced: later text takes the new one", "pass", OLD, H + "namespace LoomN4\ndef w : Nat := 5\nend LoomN4\n" + B + " without w f_eq\n#eval LoomN4.f\n"),
 ("T1 another w stands nearer in the new place", "stop", OLD.replace("def w : Nat := 1", "end LoomO3\ndef w : Nat := 1\nnamespace LoomO3").replace("theorem f_eq : f = 2 := rfl\n", ""),
   H + "namespace LoomN4\ndef w : Nat := 5\nend LoomN4\n" + B + "\n#eval LoomN4.f\n"),
 ("T3 a notation means something else in the new place", "stop", OLD.replace("w + 1", "w + 1").replace("theorem f_eq : f = 2 := rfl\n", ""),
   H + 'local macro_rules | `($a + $b) => `(Nat.mul $a $b)\n' + B + "\n#eval LoomN4.f\n"),
 ("T3 the old text declares a notation and uses it", "pass", OLD.replace("def f : Nat := w + 1", 'local infixl:65 " ⊞ " => Nat.add\ndef f : Nat := w ⊞ 1'), H + B + "\n#eval LoomN4.f\n"),
 ("T4 @[simp] comes along", "pass", OLD.replace("theorem f_eq", "@[simp] theorem f_eq"), H + B + "\nexample : LoomN4.f = 2 := by simp\n"),
 ("T4 `attribute [simp] f_eq`, all borrowed", "pass", OLD.replace("def last", "attribute [simp] f_eq\ndef last"), H + B + "\nexample : LoomN4.f = 2 := by simp\n"),
 ("T5 `definitions` with an instance without a name", "stop", OLD.replace("def last", "structure S where\n  n : Nat\ninstance : Inhabited S := ⟨⟨7⟩⟩\ndef last"),
   H + 'namespace LoomN4\nborrow definitions "O3/LoomO3/A.lean"\n#check (LoomN4.S)\nend LoomN4\n'),
 ("T6 `definitions` with `open … in def`", "stop", OLD.replace("def last", "open Nat in\ndef gone : Nat := 3\ndef last"),
   H + 'namespace LoomN4\nborrow definitions "O3/LoomO3/A.lean"\n#eval last\nend LoomN4\n'),
 ("T6 `definitions` with `set_option … in def`", "stop", OLD.replace("def last", "set_option maxRecDepth 1000 in\ndef gone : Nat := 3\ndef last"),
   H + 'namespace LoomN4\nborrow definitions "O3/LoomO3/A.lean"\n#eval last\nend LoomN4\n'),
 ("T6 `without` a name that two namespaces have", "stop", OLD.replace("def last", "namespace Sub\ndef w : Nat := 4\nend Sub\ndef last"),
   H + "namespace LoomN4\ndef w : Nat := 1\nend LoomN4\n" + B + " without w\n#eval LoomN4.last\n"),
 ("T6 `until` a name that two namespaces have", "stop", OLD.replace("def f :", "namespace Sub\ndef last : Nat := 4\nend Sub\ndef f :"),
   H + B + " until last\n"),
 ("T6 the old text has `#exit` in the middle", "pass", OLD.replace("def last", "#exit\ndef last"), H + B + "\n"),
 ("T7 an axiom in the old text", "pass", OLD.replace("theorem f_eq : f = 2 := rfl", "axiom f_eq : f = 3"), H + B + "\n#print axioms LoomN4.f_eq\n"),
 ("T7 `sorry` in an old proof", "pass", OLD.replace(":= rfl", ":= sorry"), H + B + "\n#print axioms LoomN4.f_eq\n"),
 ("T10 a parse error in the middle of the old text", "stop", OLD.replace("theorem f_eq :", "theorem f_eq ::"), H + B + "\n"),
 ("T10 a comment that isn't closed", "stop", OLD.replace("def last", "/- open\ndef last"), H + B + "\n"),
 ("T11 an error in an old proof", "stop", OLD.replace("f = 2", "f = 3"), H + B + "\n"),
 ("T11 an old proof that runs out of depth", "stop", OLD.replace("theorem f_eq : f = 2 := rfl", "theorem f_eq : (List.range 5000).length = 5000 := by decide"), H + B + "\n"),
 ("T11 an old proof that runs out of time", "stop", OLD.replace("theorem f_eq : f = 2 := rfl", "set_option maxHeartbeats 2 in\ntheorem f_eq (a b c d : Nat) (h : a < b) (g : c < d) : a + c < b + d := by omega"), H + B + "\n"),
 ("T12 private, mutual, where", "pass", OLD.replace("def last", "private def p : Nat := 3\nmutual\ndef ev : Nat → Bool | 0 => true | n+1 => od n\ndef od : Nat → Bool | 0 => false | n+1 => ev n\nend\ndef q : Nat := h + p where h := 2\ndef last"),
   H + B + "\n#eval (LoomN4.q, LoomN4.ev 4)\n"),
 ("T12 `without` the second of a mutual block", "stop", OLD.replace("def last", "mutual\ndef ev : Nat → Bool | 0 => true | n+1 => od n\ndef od : Nat → Bool | 0 => false | n+1 => ev n\nend\ndef last"), H + B + " without od\n"),
 ("T14 the same text borrowed twice", "stop", OLD, H + B + "\n" + B + "\n"),
 ("T14 two borrows that overlap", "stop", OLD, H + B + " until last\n" + B + " from f_eq\n"),
 ("T14 left out by name, and forgotten", "stop", OLD, H + B + " until f_eq\nnamespace LoomN4\n" + B + " from last\n"),
 ("T16 `reading` hits two places", "stop", OLD.replace("theorem f_eq : f = 2 := rfl\n", "def g : Nat := w + 1\n"), H + B + ' reading "w + 1" as "w + 2"\n#eval (LoomN4.f, LoomN4.g)\n'),
 ("T16 `reading` hits only a comment", "stop", OLD.replace("def last", "-- not 7 but\ndef last"), H + B + ' reading "7" as "8"\n#eval LoomN4.last\n'),
 ("T16 `reading` hits only what is not borrowed", "stop", OLD, H + B + ' until last reading ":= 9" as ":= 8"\n#eval LoomN4.f\n'),
 ("T15 the old text with CRLF", "pass", OLD.replace("\n", "\r\n"), H + B + "\n#eval LoomN4.f\n"),
 ("G2 `without` something that the range doesn't have", "stop", OLD, H + B + " until f_eq without last\n"),
 ("an import that the new file lacks", "stop", "import LoomO3.B\n" + OLD, H + B + "\n"),
]


def lake(place):
    p = subprocess.run(["lake", "build"], cwd=place, capture_output=True, text=True)
    out = p.stdout + p.stderr
    said = [l for l in out.split("\n") if re.search(r"error:|warning:|info:|depends on", l) and "build failed" not in l]
    return p.returncode, " / ".join(re.sub(r"^(\S+: )?\S*LoomN4\S*|/\S*/O3", "", l)[:150] for l in said[:2])


if __name__ == "__main__":
    shutil.rmtree(TOP, ignore_errors=True)
    n = TOP / "N4"; o = TOP / "O3/LoomO3"
    n.mkdir(parents=True); o.mkdir(parents=True); (n / "LoomN4").mkdir()
    shutil.copy(BORROW, n / "Borrow.lean"); (n / "lakefile.toml").write_text(LAKE); (n / "lean-toolchain").write_text("leanprover/lean4:v4.34.0\n")
    (n / "LoomN4.lean").write_text("import LoomN4.A\n")
    silent = 0
    for title, want, old, new in CASES:
        (o / "A.lean").write_bytes(old.encode()); (n / "LoomN4/A.lean").write_text(new)
        code, said = lake(n)
        good = (code != 0) == (want == "stop"); silent += not good
        print(f"{'as wanted' if good else 'SILENT   ' if want == 'stop' else 'REFUSED  '} {'stops ' if code else 'builds'} {title}\n            {said}", flush=True)
    # T8: only the old text changes
    (n / "LoomN4/A.lean").write_text(H + B + "\n#eval LoomN4.f\n"); (o / "A.lean").write_text(OLD); print("T8 before:", lake(n))
    (o / "A.lean").write_text(OLD.replace("w + 1", "w + 6").replace("f = 2", "f = 7")); print("T8 the old text changed, `needs` given:", lake(n))
    (n / "lakefile.toml").write_text(LAKE.replace('needs = ["text"]\n', "")); (o / "A.lean").write_text(OLD); lake(n)
    (o / "A.lean").write_text(OLD.replace("w + 1", "w + 6").replace("f = 2", "f = 7")); print("T8 the same without `needs` in the lakefile:", lake(n))
    print(f"{len(CASES)} cases, {silent} not as wanted")
