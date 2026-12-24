import PlanarForestLinks
namespace LoomE3.Invert
theorem getNatural {P : Program} {env : List Value} {s : Site} {t i : Expr} {n : Nat}
    (h:Eval P env (.get s t i) (.nat n)) :
    ∃ xs k, Eval P env t (.tuple xs) ∧ Eval P env i (.nat k) ∧ xs[k]?=some (.nat n) := by
  obtain ⟨a,b,ha,hb,he⟩ := getInv h
  cases a <;> cases b <;> try cases he
  case tuple.nat xs k =>
    simp only [getEvent] at he
    split at he
    · rename_i w hh
      cases he
      exact ⟨xs,k,ha,hb,hh⟩
    · cases he
#print axioms getNatural
end LoomE3.Invert

namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000
def RotSlots (row D : List Value) (u i : Nat) : Prop :=
  ∀ j, i≤j → j<row.length → ∃ (d : Nat) (fields : List Value),
    row[j]?=some (.nat d) ∧ d<D.length ∧ D[d]?=some (.tuple fields) ∧
    fields[0]?=some (.nat u) ∧ fields[1]?=some (.nat j)

theorem rotationPositionsInv (row D : List Value) (u i : Nat) (p : Value)
    (hi:i≤row.length)
    (h:Eval program [.tuple row,.tuple D,.nat D.length,.nat u,.nat i,.nat row.length] rotationPositionsBody (.case truth 1 p)) :
    RotSlots row D u i := by
  have aux : ∀ k i p, row.length-i=k → i≤row.length →
      Eval program [.tuple row,.tuple D,.nat D.length,.nat u,.nat i,.nat row.length] rotationPositionsBody (.case truth 1 p) →
      RotSlots row D u i := by
    intro k
    induction k with
    | zero => intro i p he hi h j hj hj'; omega
    | succ k ih =>
      intro i p hd hi h
      have hlt:i<row.length := by omega
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h (tagTrueNotNone p)
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨dv,hget,hbody⟩ := letInv hbody
      obtain ⟨pg,hg,hr⟩ := guardInv hbody (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨d,nd,hdv,hnd,hdb,rfl⟩ := ltCallInv hg
      have hdv' := knownLoc hdv rfl
      have hnd' := knownLoc hnd rfl
      subst dv; cases hnd'
      obtain ⟨row0,i0,hh,hi0,hrow0⟩ := getNatural hget
      have hh' := knownLoc hh rfl
      have hi0' := knownLoc hi0 rfl
      cases hh'; cases hi0'
      obtain ⟨meta0,hmg,hr⟩ := letInv hr
      obtain ⟨p1,h1,hr⟩ := guardInv hr (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨u0,hu0,hu1,rfl⟩ := eqCallInv h1
      have hu1' := knownLoc hu1 rfl
      cases hu1'
      obtain ⟨fields,j0,hm,hi0,hmeta0⟩ := getNatural hu0
      have hm' := knownLoc hm rfl
      subst meta0
      have hi0' := litInv hi0
      cases hi0'
      obtain ⟨D0,d0,hD,hd,hDrow⟩ := getInv hmg
      have hD' := knownLoc hD rfl
      have hd' := knownLoc hd rfl
      subst D0; subst d0
      have hDm : D[d]?=some (.tuple fields) := by
        simp only [getEvent] at hDrow
        split at hDrow
        · rename_i w hh
          cases hDrow
          exact hh
        · cases hDrow
      obtain ⟨p2,h2,hr⟩ := guardInv hr (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨i0,hi0,hi1,rfl⟩ := eqCallInv h2
      have hi1' := knownLoc hi1 rfl
      cases hi1'
      obtain ⟨meta1,j1,hm,hi0,hmeta1⟩ := getNatural hi0
      have hm' := knownLoc hm rfl
      cases hm'
      have hi0' := litInv hi0
      cases hi0'
      obtain ⟨args,hargs,htransfer⟩ := callInv hr
      have he : args=[.tuple row,.tuple D,.nat D.length,.nat u,.nat (i+1),.nat row.length] := by
        apply argsValues hargs
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons (.loc rfl) .nil)))))
      subst args
      have hrec := plainInv (d:=rotationPositionsDef) rfl rfl htransfer
      have hnext := ih (i+1) p (by omega) (by omega) hrec
      intro j hj hj'
      by_cases he:j=i
      · subst j
        exact ⟨d,fields,hrow0,hdb,hDm,hmeta0,hmeta1⟩
      · exact hnext j (by omega) hj'
  exact aux _ i p rfl hi h

def RotationRows (R D : List Value) (u : Nat) : Prop :=
  ∀ j, u≤j → j<R.length → ∃ row, R[j]?=some (.tuple row) ∧ RotSlots row D j 0

theorem rotationsInv (R D : List Value) (u : Nat) (p : Value)
    (hi:u≤R.length)
    (h:Eval program [.tuple R,.tuple D,.nat D.length,.nat R.length,.nat u] rotationsBody (.case truth 1 p)) :
    RotationRows R D u := by
  have aux : ∀ k i p, R.length-i=k → i≤R.length →
      Eval program [.tuple R,.tuple D,.nat D.length,.nat R.length,.nat i] rotationsBody (.case truth 1 p) →
      RotationRows R D i := by
    intro k
    induction k with
    | zero => intro i p he hi h j hj hj'; omega
    | succ k ih =>
      intro i p hd hi h
      have hlt:i<R.length := by omega
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h (tagTrueNotNone p)
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨rv,hget,hbody⟩ := letInv hbody
      obtain ⟨lv,hlen,hbody⟩ := letInv hbody
      obtain ⟨pg,hg,hr⟩ := guardInv hbody (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨l,hl,rfl⟩ := natokCallInv hg
      have hl' := knownLoc hl rfl
      subst lv
      obtain ⟨row,hrow,hl⟩ := lengthNatural hlen
      have hrow' := knownLoc hrow rfl
      subst rv
      subst l
      obtain ⟨R0,i0,hR,hi0,he⟩ := getInv hget
      have hR' := knownLoc hR rfl
      have hi0' := knownLoc hi0 rfl
      subst R0; subst i0
      have hRs : R[i]?=some (.tuple row) := by
        simp only [getEvent] at he
        split at he
        · rename_i w hh
          cases he
          exact hh
        · cases he
      obtain ⟨ps,hs,hr⟩ := guardInv hr (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨args,has,ht⟩ := callInv hs
      have he : args=[.tuple row,.tuple D,.nat D.length,.nat i,.nat 0,.nat row.length] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit (.cons (.loc rfl) .nil)))))
      subst args
      have hslots := rotationPositionsInv row D i 0 ps (by omega) (plainInv (d:=rotationPositionsDef) rfl rfl ht)
      obtain ⟨args,has,ht⟩ := callInv hr
      have he : args=[.tuple R,.tuple D,.nat D.length,.nat R.length,.nat (i+1)] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) .nil))))
      subst args
      have hrec := plainInv (d:=rotationsDef) rfl rfl ht
      have hnext := ih (i+1) p (by omega) (by omega) hrec
      intro j hj hj'
      by_cases he:j=i
      · subst j
        exact ⟨row,hRs,hslots⟩
      · exact hnext j (by omega) hj'
  exact aux _ u p rfl hi h
#print axioms rotationPositionsInv
#print axioms rotationsInv
end LoomE3.ShelfPlanar
