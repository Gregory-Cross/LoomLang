import Step3
namespace LoomE3.Document648
open LoomE3.Decode
def patternStep (go:Ctx→J→M (Pattern×List String))(cx:Ctx) : J→M (Pattern×List String)
  | .arr [.str "var", .str x] => do
    if x = "" ∨ x.contains '.' then bad "pattern variable name"
    return (.var, [x])
  | .arr [.str "con", .str name, .num j, .arr ps] => do
    let c ← tag cx name j "undeclared-pattern-choice" "pattern-alternative-out-of-range"
    match ps with
    | [] => return (.con0 c j, [])
    | [p] => let (p, xs) ← go cx p; return (.con1 c j p, xs)
    | _ => bad "constructor pattern with more than one child"
  | _ => bad "pattern"
def PatternEquation : Prop :=
  ∀ cx j st, (Decode.pattern cx j).run st = (patternStep Decode.pattern cx j).run st
inductive PatternTree (cx:Ctx) : St→J→Pattern→List String→St→Prop where
 | var (hn:x≠"")(hd:x.contains '.'=false) :
    PatternTree cx st (.arr [.str "var",.str x]) .var [x] st
 | con0 (hc:(tag cx name j "undeclared-pattern-choice" "pattern-alternative-out-of-range").run st=.ok (c,s1)) :
    PatternTree cx st (.arr [.str "con",.str name,.num j,.arr []]) (.con0 c j) [] s1
 | con1 (hc:(tag cx name j "undeclared-pattern-choice" "pattern-alternative-out-of-range").run st=.ok (c,s1))
    (child:PatternTree cx s1 p q xs sf) :
    PatternTree cx st (.arr [.str "con",.str name,.num j,.arr [p]]) (.con1 c j q) xs sf
theorem PatternTree.sound (eqn:PatternEquation) (h:PatternTree cx st p q xs sf) :
    (Decode.pattern cx p).run st=.ok ((q,xs),sf) := by
  induction h with
  | var hn hd => rw [eqn]; simp [patternStep,hn,hd]
  | con0 hc=>rw [eqn];simp [patternStep,hc]
  | con1 hc _ ih=>rw [eqn];simp [patternStep,hc,ih]
inductive PatternForest (cx:Ctx) : St→List J→List (Pattern×List String)→St→Prop where
 | nil : PatternForest cx st [] [] st
 | cons (h:PatternTree cx st p q xs s1)(t:PatternForest cx s1 ps qs sf) :
    PatternForest cx st (p::ps) ((q,xs)::qs) sf
theorem PatternForest.sound (eqn:PatternEquation)(h:PatternForest cx st ps qs sf) :
    (ps.mapM (Decode.pattern cx)).run st=.ok (qs,sf) := by
  induction h with
  | nil=>rfl
  | cons h t ih=>simp [List.mapM_cons,h.sound eqn,ih]
#print axioms PatternTree.sound
#print axioms PatternForest.sound
end LoomE3.Document648
