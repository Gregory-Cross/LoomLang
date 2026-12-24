import PlanarForestRows
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 10000000

theorem getEvalVal {P : Program} {env : List Value} {s : Site} {t i : Expr} {xs : List Value} {k : Nat} {w : Value}
    (ht : Eval P env t (.tuple xs)) (hi : Eval P env i (.nat k)) (hw:xs[k]?=some w) :
    Eval P env (.get s t i) w := by
  have hh : (getEvent (.tuple xs) (.nat k)).2=w := by simp [getEvent,hw]
  have h : Val P (.obtain env s .get [] [t,i]) (getEvent (.tuple xs) (.nat k)).2 :=
    .obtainCons ht (.obtainCons hi (.obtainNil rfl .ret))
  exact hh ▸ Val.get h

theorem nestedGetVal {P : Program} {env : List Value} {s st sx sy si : Site}
    {j k d i : Nat} {A row : List Value} {w : Value}
    (hj:env[j]?=some (.tuple A)) (hk:env[k]?=some (.nat d))
    (hd:A[d]?=some (.tuple row)) (hi:row[i]?=some w) :
    Eval P env (.get s (.get st (.loc sx j) (.loc sy k)) (.lit si (.nat i))) w :=
  getEvalVal (getLocLocVal hj hk hd) .lit hi

theorem parentInv (A : List Value) (u r dep w rw dw ew : Nat) (p : Value)
    (hw:A[w]?=some (.tuple [.nat rw,.nat dw,.nat ew]))
    (h:Eval program [.tuple A,.nat u,.nat r,.nat dep,.nat w] parentBody (.case truth 1 p)) :
    rw=r ∧ dw+1=dep := by
  have hf := tagTrueNotFalse p
  have hn := tagTrueNotNone p
  obtain ⟨p0,h0,h⟩ := guardInv h hf hn
  obtain ⟨p1,h1,h⟩ := guardInv h hf hn
  obtain ⟨a,ha,hb,rfl⟩ := eqCallInv h1
  have hra := valUnique ha (nestedGetVal rfl rfl hw rfl)
  have hrb := knownLoc hb rfl
  cases hra; cases hrb
  obtain ⟨p2,h2,h⟩ := guardInv h hf hn
  obtain ⟨b,ha,hb,rfl⟩ := eqCallInv h2
  have hdb := knownLoc hb rfl
  cases hdb
  obtain ⟨c,d,hc,hd,he⟩ := primInv ha
  have hc' := valUnique hc (nestedGetVal rfl rfl hw rfl)
  have hd' := litInv hd
  subst c; subst d
  have hdep : dw+1=dep := Value.nat.inj he.symm
  exact ⟨rfl,hdep⟩

#print axioms getEvalVal
#print axioms parentInv
end LoomE3.ShelfPlanar
