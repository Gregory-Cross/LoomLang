import Mod693
open Cover693 CoverFib690

def checkOnce (name:String) (compute : Unit→Bool) : IO Unit := do
  let t ← IO.monoMsNow
  let ans := compute ()
  let s := if ans then "yes" else "no"
  let e ← IO.monoMsNow
  IO.println (name ++ " " ++ s ++ " elapsed_ms=" ++ toString (e-t))

def main : IO Unit := do
  checkOnce "pair-yes" (fun _=>generalCheck a b M rows)
  checkOnce "pair-no" (fun _=>generalCheck a b M (rows.take 1 ++ [⟨3,0,4⟩] ++ rows.drop 2))
  checkOnce "small-yes" (fun _=>generalCheck 4 6 3 [⟨2,0,3⟩,⟨2,1,3⟩,⟨2,2,3⟩])
  checkOnce "small-no" (fun _=>generalCheck 4 6 3 [⟨2,0,3⟩,⟨2,1,3⟩,⟨2,1,3⟩])
