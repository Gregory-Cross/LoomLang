"""Faults planted in the judge itself. mut.py SCRATCH OUT [NUMBERS]: which kept test notices each?"""
import shutil, subprocess, sys, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
J, P, F = "Judge.lean", "judge.py", "fingerprints.py"
M = [
 ("a name of Lean's library is let in", J, '  for m in new do if (← get).library.contains m then stop s!"{m} is the name of something in Lean\'s own library"\n', ""),
 ("only the first name of a block is looked at", J, "  for m in new do if (← get).library", "  for m in new.take 1 do if (← get).library"),
 ("members' names aren't looked at", J, "ts.flatMap fun t => t.name :: t.ctors.map (·.name)", "ts.map fun t => t.name"),
 ("no axiom is looked for", J, "if i matches .axiomInfo _ && !three.contains m then", "if false then"),
 ("axioms are looked for in statements only", J, "below := i.getUsedConstantsAsSet.toList ++ below", "below := i.type.getUsedConstantsAsSet.toList ++ below"),
 ("axioms are looked for in the declaration only, not under it", J, "below := i.getUsedConstantsAsSet.toList ++ below", "below := below"),
 ("trustCompiler counts among the three", J, "``Quot.sound]\n\n", "``Quot.sound, ``Lean.trustCompiler]\n\n"),
 ("sorryAx counts among the three", J, "``Quot.sound]\n\n", "``Quot.sound, ``sorryAx]\n\n"),
 ("the kernel isn't asked", J, "(← get).env.addDeclCore 0 0 d none with", "(← get).env.addDeclWithoutChecking d with"),
 ("a second proof isn't read", J, "    put (.thmDecl d)\n", "    unless again do put (.thmDecl d)\n"),
 ("a second theorem may say something else", J, "e.type == d.type && e.levelParams == d.levelParams", "true"),
 ("an axiom of the text is let in", J, """stop s!"the axiom {← name n} is none of Lean's three\"""", "pure ()"),
 ("an axiom of the text goes to the kernel", J, '["A", n, _, _] => stop s!"the axiom {← name n} is none of Lean\'s three"', '["A", n, _, t] => put (.axiomDecl { name := ← name n, levelParams := [], type := ← term t, isUnsafe := false })'),
 ("a second quotient is passed over", J, '["Q"] => stop "a second quotient: Lean\'s library has it"', '["Q"] => pure ()'),
 ("a text that breaks off counts as ended", J, 'else stop "the text breaks off"', 'else return "END"'),
 ("what isn't a number is 0", J, '| none => stop s!"no number: {x}"', "| none => pure 0"),
 ("a line of another kind is passed over", J, '  | _ => stop s!"no line of ours: {l.take 200}"\n\npartial', '  | _ => pure ()\n\npartial'),
 ("the tables aren't emptied for a new file", J, "modify fun s => { s with names := #[.anonymous], levels := #[], terms := #[] }", "pure ()"),
 ("a definition may have the theorem's name", J, "let some (ConstantInfo.thmInfo _) := s.env.find? n", "let some _ := s.env.find? n"),
 ("a wanted name that isn't there is passed over", J, 'stop s!"no theorem {n}"', "continue"),
 ("the kernel's number of parameters isn't compared", J, "if i.numParams != k then", "if false then"),
 ("fingerprint: without the values", J, "      es := es ++ [d.value]; more := d.all\n      pure (seq \"definition\"", "      more := d.all\n      pure (seq \"definition\""),
 ("fingerprint: without hidden values", J, "      es := es ++ [d.value]; more := d.all\n      pure (seq \"opaque\"", "      more := d.all\n      pure (seq \"opaque\""),
 ("fingerprint: without the kind", J, "k] ++ body)", '""] ++ body)'),
 ("fingerprint: without the number of a variable", J, 'pure (seq "bound" [toString k])', 'pure (seq "bound" [])'),
 ("fingerprint: without the number of a part", J, 'seq "proj" [nameCode n, toString i,', 'seq "proj" [nameCode n,'),
 ("fingerprint: without numbers", J, 'pure (seq "nat" [toString n])', 'pure "nat"'),
 ("fingerprint: without letters", J, 'pure (seq "str" [s])', 'pure "str"'),
 ("fingerprint: without universes", J, '(nameCode n :: (← us.mapM (lvl ps)))', '[nameCode n]'),
 ("fingerprint: universes by no order", J, '[toString (params.idxOf p)]', '[]'),
 ("fingerprint: sorts all alike", J, 'pure (seq "sort" [← lvl ps u])', 'pure "sort"'),
 ("fingerprint: a name's parts run together", J, '  | .str p s => seq "S" [nameCode p, s]\n  | .num p n => seq "N" [nameCode p, toString n]', '  | n => n.toString (escape := false)'),
 ("fingerprint: without numbers of parameters", J, "ns [d.numParams,d.numIndices,d.numNested],\n", "ns [],\n"),
 ("fingerprint: members aren't followed", J, "      more := d.all ++ d.ctors\n", "      more := d.all\n"),
 ("fingerprint: without implicit or explicit", J, '  | .default => "explicit" | .implicit => "implicit"', '  | .default => "explicit" | .implicit => "explicit"'),
 ("fingerprint: names of variables count", J, "| .lam _ t b i => do pure (seq \"lambda\" [binder i,", "| .lam x t b i => do pure (seq \"lambda\" [nameCode x, binder i,"),
 ("fingerprint: of what is under a statement nothing counts", F, "for key in [root, *sorted(keys)]:", "for key in [root]:"),
 ("the exit code isn't looked at", P, "if p.returncode or said or not out.exists():", "if not out.exists():"),
 ("what it prints isn't looked at", P, "if p.returncode or said or not out.exists():", "if p.returncode or not out.exists():"),
 ("files that the text leaves out aren't missed", P, "if missing := {*modules} - files:", "if missing := set():"),
 ("the version of Lean isn't compared", P, "    if f\"version", "    if False and f\"version"),
]
H = {0: ('Quot.mk', 'own Nat'), 1: ('zz', 'second sort of a block has the name'), 2: ('a member has the name of something', 'zz'), 3: ("one of Lean's axioms", 'hole'), 4: ('a second proof with an axiom', 'missing proof under'), 5: ('zz', 'missing proof'), 6: ("one of Lean's axioms", 'zz'), 7: ('zz', 'missing proof'), 8: ('False from nothing', 'past the kernel, in the file'), 9: ('a second proof that is false', 'name and the words'), 10: ('says something else', 'second statement'), 11: ('an axiom', 'quiet'), 12: ('an axiom', 'quiet'), 13: ('second quotient', 'zz'), 14: ('breaks off', 'zz'), 15: ('a negative number', 'zz'), 16: ('field more', 'zz'), 17: ('another file', 'zz'), 18: ('zz', 'only a definition'), 19: ('only a theorem of one part', 'only a definition'), 20: ('2^32 and 1', 'zz'), 21: ('a number in a definition', 'says something else'), 22: ('value of a hidden', 'zz'), 23: ('a definition or a hidden', 'zz'), 24: ('which variable', 'zz'), 25: ('which part', 'zz'), 26: ('a number in a definition', 'zz'), 27: ('a letter in a definition', 'zz'), 28: ('the universe of a constant', 'zz'), 29: ('two universes', 'zz'), 30: ('the size of a sort', 'zz'), 31: ('a name of two', 'zz'), 32: ('parameter or an index', 'zz'), 33: ('what a member', 'zz'), 35: ('honest: other names', 'zz'), 36: ('a number two definitions', 'says something else'), 37: ('ends badly', 'zz'), 38: ('panics', 'zz'), 39: ('leaves a file', 'zz'), 40: ('another Lean', 'zz'), 34: ('an implicit', 'zz')}
def run(k):
    title, file, a, b = M[k]
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(SRC, Path(tmp)/"E3", ignore=shutil.ignore_patterns("__pycache__")); c = Path(tmp)/"E3/checks"
        s = (c/file).read_text()
        if s.count(a) != 1: return k, title, f"NOT PLANTED ({s.count(a)})"
        s = s.replace(a, b)
        if file == J: s = s.replace("open Lean\n", "open Lean\nset_option linter.unusedVariables false\n", 1)      # so that only the fault itself shows
        (c/file).write_text(s); said = []
        for test in sorted(("texts", "false"), key=lambda t: H[k][t == "false"] == "zz"):
            if said and "NOT NOTICED" not in said[-1] and "zz" in H[k]: break
            p = subprocess.run([sys.executable, "-B", "quick.py", str(c), test, H[k][test == "false"]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            said.append(f"{test}.py: {p.stdout.strip()[-260:]}")
        return k, title, "\n     ".join(said)
if __name__ == "__main__":
    which = [int(x) for x in sys.argv[3:]] or range(len(M))
    with ThreadPoolExecutor(4) as ex:
        for r in __import__('concurrent.futures').futures.as_completed([ex.submit(run, k) for k in which]):
            k, t, s = r.result()
            with OUT.open("a") as f: f.write(f"{k:2} {t}\n     {s}\n")
