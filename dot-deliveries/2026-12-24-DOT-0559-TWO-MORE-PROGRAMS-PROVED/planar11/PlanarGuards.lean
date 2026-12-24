import PlanarInvert
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 10000000
def yes : Value := .case ⟨"planar",3⟩ 0 .empty
theorem yesNotFalse : yes≠tv false := by simp [yes,tv,truth]
theorem yesNotNone : yes≠Value.none := by simp [yes,Value.none,option]
theorem eqCallInv {env : List Value} {s : Site} {l r : Expr} {p : Value}
    (h : Eval program env (.call s 9 [l,r]) (.case truth 1 p)) :
    ∃ n, Eval program env l (.nat n) ∧ Eval program env r (.nat n) ∧ p=.empty := by
  obtain ⟨args,ha,ht⟩ := callInv h
  obtain ⟨a,b,rfl,hl0,hr0⟩ := argsTwo ha
  have he := plainInv (d:=eqDef) rfl rfl ht
  obtain ⟨x,y,hx,hy,hflag,hp⟩ := tvCompareInv (b0:=false) (b1:=true) (b2:=false) he
  have hx' := knownLoc hx rfl
  have hy' := knownLoc hy rfl
  subst a; subst b
  have hxy : x=y := by
    by_cases hx:x<y
    · simp [hx] at hflag
    · by_cases hy:x=y
      · exact hy
      · simp [hx,hy] at hflag
  subst y
  exact ⟨x,hl0,hr0,hp⟩

theorem leCallInv {env : List Value} {s : Site} {l r : Expr} {p : Value}
    (h : Eval program env (.call s 20 [l,r]) (.case truth 1 p)) :
    ∃ x y, Eval program env l (.nat x) ∧ Eval program env r (.nat y) ∧ x≤y ∧ p=.empty := by
  obtain ⟨args,ha,ht⟩ := callInv h
  obtain ⟨a,b,rfl,hl0,hr0⟩ := argsTwo ha
  have he := plainInv (d:=leDef) rfl rfl ht
  obtain ⟨x,y,hx,hy,hflag,hp⟩ := tvCompareInv (b0:=true) (b1:=true) (b2:=false) he
  have hx' := knownLoc hx rfl
  have hy' := knownLoc hy rfl
  subst a; subst b
  have hxy : x≤y := by
    by_cases hx:x<y
    · omega
    · by_cases hy:x=y
      · omega
      · simp [hx,hy] at hflag
  exact ⟨x,y,hl0,hr0,hxy,hp⟩

theorem ltCallInv {env : List Value} {s : Site} {l r : Expr} {p : Value}
    (h : Eval program env (.call s 21 [l,r]) (.case truth 1 p)) :
    ∃ x y, Eval program env l (.nat x) ∧ Eval program env r (.nat y) ∧ x<y ∧ p=.empty := by
  obtain ⟨args,ha,ht⟩ := callInv h
  obtain ⟨a,b,rfl,hl0,hr0⟩ := argsTwo ha
  have he := plainInv (d:=ltDef) rfl rfl ht
  obtain ⟨x,y,hx,hy,hflag,hp⟩ := tvCompareInv (b0:=true) (b1:=false) (b2:=false) he
  have hx' := knownLoc hx rfl
  have hy' := knownLoc hy rfl
  subst a; subst b
  have hxy : x<y := by
    by_cases hx:x<y
    · exact hx
    · by_cases hy:x=y <;> simp [hx,hy] at hflag
  exact ⟨x,y,hl0,hr0,hxy,hp⟩

theorem natokCallInv {env : List Value} {s : Site} {a : Expr} {p : Value}
    (h : Eval program env (.call s 22 [a]) (.case truth 1 p)) :
    ∃ n, Eval program env a (.nat n) ∧ p=.empty := by
  obtain ⟨args,ha,ht⟩ := callInv h
  obtain ⟨w,rfl,hw⟩ := argsOne ha
  have he := plainInv (d:=natokDef) rfl rfl ht
  obtain ⟨z,n,hz,hn,_,hp⟩ := leCallInv he
  have h' := knownLoc hn rfl
  subst w
  exact ⟨n,hw,hp⟩
#print axioms eqCallInv
#print axioms leCallInv
#print axioms ltCallInv
#print axioms natokCallInv
end LoomE3.ShelfPlanar
