import LoomE4.CodedFile
/- Documents that the page forbids and to which the rules give a start all the same (see ../02-written.md). part.py writes them; `lake env lean part.lean` in reference/lean/E4,
with the folder of the documents in place of /tmp/t/ten. 00 and 02 to 13 stay true after patch 35; the theorem `width`, on 01, is refused there, as it should be. -/
open LoomE4 LoomE4.Written LoomE4.Written.Coded
set_option maxRecDepth 100000
/-- The rules give the document a start: which one, is computed by the kernel. -/
macro "says " f:ident p:ident path:str later:term : command => do
  let n := Lean.mkIdent (f.getId ++ `says); let m (g : Lean.Ident) (x : Lean.Name) := Lean.mkIdent (g.getId ++ x)
  `(coded_file $f $path
    coded_program $p $path
    theorem $n : ∃ s, FileSays $(m f `bytes) s :=
      have ⟨_, h⟩ := Option.isSome_iff_exists.1 (show (program $(m p `program) $(m p `declarations) $(m p `pool) $later).isSome = true by kernel)
      ⟨_, file_said (x := $(m f `input)) (a := $(m f `allowance)) (k := $(m f `tree)) (docPool := $(m f `docPool)) h (by kernel) (by kernel) (by kernel) (by kernel) (by kernel) (by kernel) (by kernel)⟩)
says d00 p00 "/tmp/t/ten/00-right.json" true
says d02 p02 "/tmp/t/ten/02-one-content-twice.json" true
says d03 p03 "/tmp/t/ten/03-two-arguments-for-one-parameter.json" true
says d04 p04 "/tmp/t/ten/04-site-on-no-path.json" true
says d05 p05 "/tmp/t/ten/05-guards.json" true
says d06 p06 "/tmp/t/ten/06-root-and-rules.json" true
says d07 p07 "/tmp/t/ten/07-another-profile.json" false
says d08 p08 "/tmp/t/ten/08-site-at-two-places.json" true
says d09 p09 "/tmp/t/ten/09-entry-with-two-parameters.json" true
says d10 p10 "/tmp/t/ten/10-members-missing.json" true
says d11 p11 "/tmp/t/ten/11-ring-that-nobody-uses.json" true
says d12 p12 "/tmp/t/ten/12-grounds-only.json" false
says d13 p13 "/tmp/t/ten/13-names-with-a-dot.json" true
/-- 01: "7 digits, namely 011" is 6 by the rules as delivered. After patch 35 this is refused by Lean. -/
theorem width (pool : Decode.J) (h : Has pool "six" (.arr [.str "natural", .num 7, .str "011"])) : Stands pool "six" (.nat 6) := .digits h (by decide)
#print axioms d03.says
