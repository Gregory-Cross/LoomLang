import Shelf4.Cost.PrimeInternal
/-
Certificates by induction on n: each costs no more than its lines.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost
open Generated LoomE4.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 15000000

def PrimeBoundAt (d n:Nat) : Prop :=
  ∀ c:Value, width c≤d→c.ok Generated.program=true→
    ∃ v,Safe (some v) ∧ Bounded Generated.program [.nat n,c] Generated.body_prime v (certBudget d c)

def RowsBridge : Prop :=
  ∀ d n g:Nat,∀ fs:List Value,3≤d→bits n≤d→2<n→1<g→g<n→0<fs.length→
    width (.tuple fs)≤d→Value.allOk Generated.program fs=true→
    (∀ q, q<n→bits q≤d→PrimeBoundAt d q)→RowStartBound d n g fs

theorem all_prime_bound (rows:RowsBridge) (d:Nat) (hd:3≤d) (n:Nat) (hn:bits n≤d) :
    PrimeBoundAt d n := by
  intro c hc hok
  by_cases he:∃v,c=.case pcertChoice 1 v
  · obtain ⟨v,rfl⟩:=he
    have hv:width v≤d:=by rwa [width] at hc
    have hvo:v.ok Generated.program=true:=by
      simp only [Value.ok,Bool.and_eq_true] at hok
      exact hok.2
    apply prime_internal_bound d n v hd hn hv hvo
    intro g fs hn2 hg1 hgn hlen hwidth hOK
    apply rows d n g fs hd hn hn2 hg1 hgn hlen hwidth hOK
    intro q hq hbits
    exact all_prime_bound rows d hd q hbits
  · have hleaf:certSize c=coneLeaf := by
      cases c with
      | nat a=>rw [certSize] <;> simp
      | tuple vs=>rw [certSize] <;> simp
      | case ch j v=>
        rw [certSize]
        apply ite_eq_right
        intro hh
        exact he ⟨v,by rw [hh.1,hh.2]⟩
    exact prime_leaf_bound d n c hd hn hc hok hleaf
termination_by n
decreasing_by omega
end LoomE4.Cost
