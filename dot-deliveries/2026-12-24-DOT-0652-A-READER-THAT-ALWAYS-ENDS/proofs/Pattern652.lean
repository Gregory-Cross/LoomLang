import Step652
namespace LoomE4.Document652
open LoomE4.Decode
inductive PatternTree (cx:Ctx) : Nat→St→J→Pattern→List String→St→Prop where
 | var (hn:x≠"")(hd:x.contains '.'=false) :
    PatternTree cx (fuel+1) st (.arr [.str "var",.str x]) .var [x] st
 | con0 (hc:(tag cx name j "undeclared-pattern-choice" "pattern-alternative-out-of-range").run st=.ok (c,s1)) :
    PatternTree cx (fuel+1) st (.arr [.str "con",.str name,.num j,.arr []]) (.con0 c j) [] s1
 | con1 (hc:(tag cx name j "undeclared-pattern-choice" "pattern-alternative-out-of-range").run st=.ok (c,s1))
    (child:PatternTree cx fuel s1 p q xs sf) :
    PatternTree cx (fuel+1) st (.arr [.str "con",.str name,.num j,.arr [p]]) (.con1 c j q) xs sf
theorem PatternTree.sound (h:PatternTree cx fuel st p q xs sf) :
    (Decode.patternFuel fuel cx p).run st=.ok ((q,xs),sf) := by
  induction h with
  | var hn hd => simp [Decode.patternFuel,Decode.patternStep,hn,hd]
  | con0 hc=>simp [Decode.patternFuel,Decode.patternStep,hc]
  | con1 hc _ ih=>simp [Decode.patternFuel,Decode.patternStep,hc,ih]
inductive PatternForest (cx:Ctx) : Nat→St→List J→List (Pattern×List String)→St→Prop where
 | nil : PatternForest cx fuel st [] [] st
 | cons (h:PatternTree cx fuel st p q xs s1)(t:PatternForest cx fuel s1 ps qs sf) :
    PatternForest cx fuel st (p::ps) ((q,xs)::qs) sf
theorem PatternForest.sound (h:PatternForest cx fuel st ps qs sf) :
    (ps.mapM (Decode.patternFuel fuel cx)).run st=.ok (qs,sf) := by
  induction h with
  | nil=>rfl
  | cons h t ih=>simp [List.mapM_cons,h.sound,ih]
#print axioms PatternTree.sound
#print axioms PatternForest.sound
end LoomE4.Document652
