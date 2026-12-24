import ShelfUse4
import LoomE4.Total
namespace LoomE4.UseControls635
open ShelfUse635 Names635
def label : End→String
 | .returned (.nat n)=>"returned "++toString n
 | .returned _=>"other returned"
 | .failed _ _=>"failed"
 | .cut r=>if r.axis=.work then "work cut" else "construction cut"
 | .interrupted _ _=>"interrupted"
 | .malformed=>"malformed"
def projection (P:Program)(σ:Schedule)(n W C:Nat):Option (String×Nat×Nat×Nat) :=
 (runFor P σ 100 (start (.nat n) ⟨W,C⟩)).map fun o=>(label o.result,(total o.trace).W,(total o.trace).C,o.trace.length)
def marked (a:After):Schedule:=some ⟨⟨"main","sum"⟩,1,a,"ordinary-control"⟩
def pairs : List (Option (String×Nat×Nat×Nat) × Option (String×Nat×Nat×Nat)) :=
 [(projection addP none 3 32 3,projection addRenamed none 3 32 3),
  (projection addP none 3 31 3,projection addRenamed none 3 31 3),
  (projection addP (marked .beforeQuote) 3 32 3,projection addRenamed (schedule rename (marked .beforeQuote)) 3 32 3),
  (projection addP (marked .hold) 3 32 3,projection addRenamed (schedule rename (marked .hold)) 3 32 3),
  (projection addP (marked .commit) 3 32 3,projection addRenamed (schedule rename (marked .commit)) 3 32 3),
  (projection maxP none 2 1000 200,projection maxExtended none 2 1000 200),
  (projection maxP none 9 1000 200,projection maxExtended none 9 1000 200)]
#eval pairs
example : pairs.all (fun p=>p.1==p.2)=true := by decide
end LoomE4.UseControls635
