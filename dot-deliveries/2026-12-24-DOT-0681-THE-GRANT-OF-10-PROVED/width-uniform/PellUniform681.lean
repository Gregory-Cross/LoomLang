import PellTotal681
namespace LoomE4.ShelfPell
open LoomE4.PellBound681
set_option maxHeartbeats 2000000

/-- A monotone existence claim on a bounded natural domain has one finite cap. -/
theorem uniform_nat681 (N:Nat)(P:Nat→Nat→Prop)
    (hm:∀ x k l,k≤l→P x k→P x l)
    (he:∀ x,x<N→∃ k,P x k):
    ∃ k,∀ x,x<N→P x k:=by
  induction N with
  | zero => exact ⟨0,fun x hx=>by omega⟩
  | succ n ih =>
    obtain ⟨a,ha⟩:=ih (fun x hx=>he x (by omega))
    obtain ⟨b,hb⟩:=he n (by omega)
    refine ⟨max a b,fun x hx=>?_⟩
    by_cases h:x=n
    · subst x; exact hm n b (max a b) (Nat.le_max_right _ _) hb
    · exact hm x a (max a b) (Nat.le_max_left _ _) (ha x (by omega))

def rowLess681 (N:Nat)(r:PellBound681.Row):Prop:=r.1<N ∧ r.2.1<N ∧ r.2.2<N

theorem uniform_row681 (N:Nat)(P:PellBound681.Row→Nat→Prop)
    (hm:∀ r k l,k≤l→P r k→P r l)
    (he:∀ r,rowLess681 N r→∃ k,P r k):
    ∃ k,∀ r,rowLess681 N r→P r k:=by
  obtain ⟨a,ha⟩:=uniform_nat681 N
    (fun x k=>∀ y,y<N→∀ z,z<N→P (x,y,z) k)
    (fun x k l h hk y hy z hz=>hm (x,y,z) k l h (hk y hy z hz))
    (fun x hx=>uniform_nat681 N
      (fun y k=>∀ z,z<N→P (x,y,z) k)
      (fun y k l h hk z hz=>hm (x,y,z) k l h (hk z hz))
      (fun y hy=>uniform_nat681 N
        (fun z k=>P (x,y,z) k)
        (fun z k l h hp=>hm (x,y,z) k l h hp)
        (fun z hz=>he (x,y,z) ⟨hx,hy,hz⟩)))
  exact ⟨a,fun r hr=>ha r.1 hr.1 r.2.1 hr.2.1 r.2.2 hr.2.2⟩

theorem uniform_rows681 (N L:Nat)(P:List PellBound681.Row→Nat→Prop)
    (hm:∀ rs k l,k≤l→P rs k→P rs l)
    (he:∀ rs,rs.length≤L→(∀ r∈rs,rowLess681 N r)→∃ k,P rs k):
    ∃ k,∀ rs,rs.length≤L→(∀ r∈rs,rowLess681 N r)→P rs k:=by
  induction L generalizing P with
  | zero =>
    obtain ⟨a,ha⟩:=he [] (by simp) (by simp)
    refine ⟨a,fun rs hlen _=>?_⟩
    cases rs with
    | nil=>exact ha
    | cons=>simp at hlen
  | succ L ih =>
    obtain ⟨a,ha⟩:=he [] (by simp) (by simp)
    obtain ⟨b,hb⟩:=uniform_row681 N
      (fun r k=>∀ rs,rs.length≤L→(∀ s∈rs,rowLess681 N s)→P (r::rs) k)
      (fun r k l h hk rs hlen hr=>hm (r::rs) k l h (hk rs hlen hr))
      (fun r hr=>ih (fun rs k=>P (r::rs) k)
        (fun rs k l h hp=>hm (r::rs) k l h hp)
        (fun rs hlen hs=>he (r::rs) (by simp;omega) (by
          intro s hs'
          rcases List.mem_cons.mp hs' with h|h
          · subst s;exact hr
          · exact hs s h)))
    refine ⟨max a b,fun rs hlen hrs=>?_⟩
    cases rs with
    | nil=>exact hm [] a _ (Nat.le_max_left _ _) ha
    | cons r rs=>
      have hlen':rs.length≤L:=by simpa using hlen
      exact hm (r::rs) b _ (Nat.le_max_right _ _) (hb r (hrs r (by simp)) rs hlen' (fun s hs=>hrs s (List.mem_cons_of_mem _ hs)))

def boundedReturns681 (d x y mode a0:Nat)(rs:List PellBound681.Row)(k:Nat):Prop:=
  ∃ v p,Returns program (typedPellInput681 d x y mode a0 rs) v p ∧ p≤(⟨k,k⟩:Pair)

theorem bounded_mono681 {d x y mode a0 rs k l}(h:k≤l)
    (hk:boundedReturns681 d x y mode a0 rs k):
    boundedReturns681 d x y mode a0 rs l:=by
  obtain ⟨v,p,hp,hk⟩:=hk
  rw [Pair.le_def] at hk
  refine ⟨v,p,hp,?_⟩
  rw [Pair.le_def]
  exact ⟨Nat.le_trans hk.1 h,Nat.le_trans hk.2 h⟩

theorem bounded_exists681 (d x y mode a0:Nat)(rs:List PellBound681.Row):
    ∃ k,boundedReturns681 d x y mode a0 rs k:=by
  obtain ⟨v,p,hp⟩:=main_returns_exists681 d x y mode a0 rs
  obtain ⟨w,c⟩:=p
  exact ⟨max w c,v,⟨w,c⟩,hp,by rw [Pair.le_def];exact ⟨Nat.le_max_left _ _,Nat.le_max_right _ _⟩⟩

/-- Finite-domain existence only; no practical closed numeric allowance. -/
theorem pell_uniform681 (B L:Nat):
    ∃ k,∀ d<2^B,∀ x<2^B,∀ y<2^B,∀ mode<2^B,∀ a0<2^B,
      ∀ rs:List PellBound681.Row,rs.length≤L→(∀ r∈rs,rowLess681 (2^B) r)→
      boundedReturns681 d x y mode a0 rs k:=by
  apply uniform_nat681
  · intro d k l h hk x hx y hy mode hm a0 ha rs hlen hr
    exact bounded_mono681 h (hk x hx y hy mode hm a0 ha rs hlen hr)
  · intro d hd
    apply uniform_nat681
    · intro x k l h hk y hy mode hm a0 ha rs hlen hr
      exact bounded_mono681 h (hk y hy mode hm a0 ha rs hlen hr)
    · intro x hx
      apply uniform_nat681
      · intro y k l h hk mode hm a0 ha rs hlen hr
        exact bounded_mono681 h (hk mode hm a0 ha rs hlen hr)
      · intro y hy
        apply uniform_nat681
        · intro mode k l h hk a0 ha rs hlen hr
          exact bounded_mono681 h (hk a0 ha rs hlen hr)
        · intro mode hm
          apply uniform_nat681
          · intro a0 k l h hk rs hlen hr
            exact bounded_mono681 h (hk rs hlen hr)
          · intro a0 ha
            apply uniform_rows681
            · intro rs k l h hk;exact bounded_mono681 h hk
            · intro rs hlen hr;exact bounded_exists681 d x y mode a0 rs
#print axioms pell_uniform681
end LoomE4.ShelfPell
