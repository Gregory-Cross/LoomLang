import MoreInvert
import CodeProgram
import CodeMath
namespace LoomE3.ShelfCode
open Invert CodeMath
def yes : Value := .case ⟨"code",4⟩ 0 .empty
def encVec (xs : List Nat) : Value := .tuple (xs.map Value.nat)
def encMat (xs : List (List Nat)) : Value := .tuple (xs.map encVec)

theorem eqBodyInv {a b p : Value}
    (h:Eval program [a,b] eqBody (.case truth 1 p)) :
    ∃ x y : Nat,a=.nat x ∧ b=.nat y ∧ x=y ∧ p=.empty := by
  obtain ⟨x,y,hx,hy,hflag,hp⟩ := tvCompareInv (b0:=false) (b1:=true) (b2:=false) h
  exact ⟨x,y,(knownLoc hx rfl).symm,(knownLoc hy rfl).symm,flagEQ hflag,hp⟩
theorem leBodyInv {a b p : Value}
    (h:Eval program [a,b] leBody (.case truth 1 p)) :
    ∃ x y : Nat,a=.nat x ∧ b=.nat y ∧ x≤y ∧ p=.empty := by
  obtain ⟨x,y,hx,hy,hflag,hp⟩ := tvCompareInv (b0:=true) (b1:=true) (b2:=false) h
  exact ⟨x,y,(knownLoc hx rfl).symm,(knownLoc hy rfl).symm,flagLE hflag,hp⟩
theorem ltBodyInv {a b p : Value}
    (h:Eval program [a,b] ltBody (.case truth 1 p)) :
    ∃ x y : Nat,a=.nat x ∧ b=.nat y ∧ x<y ∧ p=.empty := by
  obtain ⟨x,y,hx,hy,hflag,hp⟩ := tvCompareInv (b0:=true) (b1:=false) (b2:=false) h
  exact ⟨x,y,(knownLoc hx rfl).symm,(knownLoc hy rfl).symm,flagLT hflag,hp⟩

theorem eqGuard {env : List Value} {s sf sc : Site} {a b body : Expr} {v : Value}
    (h:Eval program env (.caseOf s (.call sc 0 [a,b]) truth [(0,.lit sf (tv false)),(1,body)] none) v)
    (hf:v≠tv false) (hn:v≠Value.none) :
    ∃ x y : Nat,Eval program env a (.nat x) ∧ Eval program env b (.nat y) ∧ x=y ∧ Eval program (.empty::env) body v := by
  obtain ⟨a,b,p,ha,hb,hpred,hbody⟩ := guardCall2 h hf hn (d:=eqDef) rfl rfl
  obtain ⟨x,y,rfl,rfl,he,rfl⟩ := eqBodyInv hpred
  exact ⟨x,y,ha,hb,he,hbody⟩

theorem leGuard {env : List Value} {s sf sc : Site} {a b body : Expr} {v : Value}
    (h:Eval program env (.caseOf s (.call sc 1 [a,b]) truth [(0,.lit sf (tv false)),(1,body)] none) v)
    (hf:v≠tv false) (hn:v≠Value.none) :
    ∃ x y : Nat,Eval program env a (.nat x) ∧ Eval program env b (.nat y) ∧ x≤y ∧ Eval program (.empty::env) body v := by
  obtain ⟨a,b,p,ha,hb,hpred,hbody⟩ := guardCall2 h hf hn (d:=leDef) rfl rfl
  obtain ⟨x,y,rfl,rfl,he,rfl⟩ := leBodyInv hpred
  exact ⟨x,y,ha,hb,he,hbody⟩

theorem ltGuard {env : List Value} {s sf sc : Site} {a b body : Expr} {v : Value}
    (h:Eval program env (.caseOf s (.call sc 2 [a,b]) truth [(0,.lit sf (tv false)),(1,body)] none) v)
    (hf:v≠tv false) (hn:v≠Value.none) :
    ∃ x y : Nat,Eval program env a (.nat x) ∧ Eval program env b (.nat y) ∧ x<y ∧ Eval program (.empty::env) body v := by
  obtain ⟨a,b,p,ha,hb,hpred,hbody⟩ := guardCall2 h hf hn (d:=ltDef) rfl rfl
  obtain ⟨x,y,rfl,rfl,he,rfl⟩ := ltBodyInv hpred
  exact ⟨x,y,ha,hb,he,hbody⟩

theorem eqGuardKnown {env : List Value} {s sf sc : Site} {a b body : Expr} {v : Value} {x y:Nat}
    (h:Eval program env (.caseOf s (.call sc 0 [a,b]) truth [(0,.lit sf (tv false)),(1,body)] none) v)
    (hf:v≠tv false) (hn:v≠Value.none) (ha:Eval program env a (.nat x)) (hb:Eval program env b (.nat y)) :
    x=y ∧ Eval program (.empty::env) body v := by
  obtain ⟨x',y',ha',hb',he,hbody⟩ := eqGuard h hf hn
  have hx := Value.nat.inj (valUnique ha' ha)
  have hy := Value.nat.inj (valUnique hb' hb)
  exact ⟨by omega,hbody⟩
theorem leGuardKnown {env : List Value} {s sf sc : Site} {a b body : Expr} {v : Value} {x y:Nat}
    (h:Eval program env (.caseOf s (.call sc 1 [a,b]) truth [(0,.lit sf (tv false)),(1,body)] none) v)
    (hf:v≠tv false) (hn:v≠Value.none) (ha:Eval program env a (.nat x)) (hb:Eval program env b (.nat y)) :
    x≤y ∧ Eval program (.empty::env) body v := by
  obtain ⟨x',y',ha',hb',he,hbody⟩ := leGuard h hf hn
  have hx := Value.nat.inj (valUnique ha' ha)
  have hy := Value.nat.inj (valUnique hb' hb)
  exact ⟨by omega,hbody⟩
theorem ltGuardKnown {env : List Value} {s sf sc : Site} {a b body : Expr} {v : Value} {x y:Nat}
    (h:Eval program env (.caseOf s (.call sc 2 [a,b]) truth [(0,.lit sf (tv false)),(1,body)] none) v)
    (hf:v≠tv false) (hn:v≠Value.none) (ha:Eval program env a (.nat x)) (hb:Eval program env b (.nat y)) :
    x<y ∧ Eval program (.empty::env) body v := by
  obtain ⟨x',y',ha',hb',he,hbody⟩ := ltGuard h hf hn
  have hx := Value.nat.inj (valUnique ha' ha)
  have hy := Value.nat.inj (valUnique hb' hb)
  exact ⟨by omega,hbody⟩

theorem eqVal (a b:Nat) : Eval program [.nat a,.nat b] eqBody (tv (decide (a=b))) := by
  unfold eqBody
  by_cases hl:a<b
  · have he : a≠b := by omega
    simp [he]
    exact .caseOf (primKnown (.loc rfl) (.loc rfl)) (by simp [analyse,primEvent,orderOf,order,hl,findArm,tv,truth,Value.empty]) (Val.lit (env:=[.empty,.nat a,.nat b]) (s:=⟨"eq","s4"⟩) (v:=tv false))
  · by_cases he:a=b
    · simp [he]
      exact .caseOf (primKnown (.loc rfl) (.loc rfl)) (by simp [analyse,primEvent,orderOf,order,findArm,tv,truth,Value.empty]) (Val.lit (env:=[.empty,.nat b,.nat b]) (s:=⟨"eq","s5"⟩) (v:=tv true))
    · simp [he]
      exact .caseOf (primKnown (.loc rfl) (.loc rfl)) (by simp [analyse,primEvent,orderOf,order,hl,he,findArm,tv,truth,Value.empty]) (Val.lit (env:=[.empty,.nat a,.nat b]) (s:=⟨"eq","s6"⟩) (v:=tv false))

theorem xorVal (a b:Nat) : Eval program [.nat a,.nat b] xorBody (.nat (bitXor a b)) := by
  unfold xorBody bitXor
  have hc := callEval (f:=0) (env:=[.nat a,.nat b]) (s:=⟨"xor","s1"⟩) (es:=[.loc ⟨"xor","s2"⟩ 0,.loc ⟨"xor","s3"⟩ 1]) (.cons (.loc rfl) (.cons (.loc rfl) .nil)) (d:=eqDef) rfl rfl (eqVal a b)
  by_cases he:a=b
  · simp [he] at hc ⊢
    exact .caseOf hc rfl .lit
  · simp [he] at hc ⊢
    exact .caseOf hc rfl .lit

#print axioms eqBodyInv
#print axioms leBodyInv
#print axioms ltBodyInv
#print axioms xorVal
end LoomE3.ShelfCode
