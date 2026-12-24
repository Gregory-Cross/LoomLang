import Rows
import PrimeBranches
import PrimeMath
import PrimeBridge
namespace LoomE3.ShelfPrime
open _root_.ShelfPrime

mutual
inductive TreeGood : Nat → Value → Prop where
  | leaf : TreeGood 2 (.case ⟨"pcert",2⟩ 0 .empty)
  | node {n g : Nat} {fs : List Value}
      (hn:2<n) (hg1:1<g) (hg:g<n) (hfs:0<fs.length)
      (rows:TreeRows n (n-1) g fs fs.length 0 1 1)
      (last:g^(n-1)%n=1) :
      TreeGood n (.case ⟨"pcert",2⟩ 1 (.tuple [.nat g,.tuple fs]))
inductive TreeRows : Nat → Nat → Nat → List Value → Nat → Nat → Nat → Nat → Prop where
  | done (n lim g len prev : Nat) (fs : List Value) :
      TreeRows n lim g fs len len prev lim
  | next {n lim g len i prev acc q k t acc2 : Nat} {fs : List Value} {child : Value}
      (hi:i<len) (hprev:prev<q) (hq:0<q) (hqn:q<n) (hk:0<k) (hkl:k≤lim)
      (ht:0<t) (htl:t≤lim) (hqt:q*t=lim) (hu:g^t%n≠1)
      (hacc:acc≤lim) (ha2:0<acc2) (hcap:acc2=capped lim acc q k)
      (hrow:fs[i]?=some (.tuple [.nat q,.nat k,.nat t,child]))
      (hc:TreeGood q child)
      (tail:TreeRows n lim g fs len (i+1) q acc2) :
      TreeRows n lim g fs len i prev acc
end

def TreeResult (n : Nat) (c : Value) : Prop :=
  Accepted n ∧ ∃ cost, Computes program [.nat n,c] primeBody (.case truth 1 .empty) cost
def RowsResult (n lim g : Nat) (fs : List Value) (len i prev acc : Nat) : Prop :=
  RowsGood n lim g fs len i prev acc ∧
  ∃ rs : List _root_.ShelfPrime.Row, acc*product rs=lim ∧
  (∀ r∈rs, Accepted r.q) ∧
  (∀ r∈rs, 0<r.k ∧ 0<r.t ∧ r.q*r.t=lim ∧ g^r.t%n≠1)


theorem treeResult {n : Nat} {cert : Value} (h : TreeGood n cert) : TreeResult n cert := by
  refine TreeGood.rec
    (motive_1 := fun n cert _ => TreeResult n cert)
    (motive_2 := fun n lim g fs len i prev acc _ => RowsResult n lim g fs len i prev acc)
    ?_ ?_ ?_ ?_ h
  · exact ⟨Accepted.leaf,prime_leaf_yes 2 rfl⟩
  · intro n g fs hn hg1 hg hfs rows last ih
    obtain ⟨rowsOK,rs,hprod,hchildren,hnum⟩ := ih
    have hp : product rs = n-1 := by simpa using hprod
    have hmath : Accepted n := .node (by omega) hnum hchildren hp last
    obtain ⟨c1,hr⟩ := rowsGoodComputes (by omega : 1<n) hg rowsOK
    obtain ⟨c2,hpow⟩ := powCorrect g (n-1) n hg (by omega)
    rw [last] at hpow
    exact ⟨hmath,prime_node_yes n g fs hn hg1 hg hfs c1 c2 hr hpow⟩
  · intro n lim g len prev fs
    refine ⟨.done prev,[],?_,?_,?_⟩
    · simp [product]
    · simp
    · simp
  · intro n lim g len i prev acc q k t acc2 fs child hi hprev hq hqn hk hkl ht htl hqt hu hacc ha2 hcap hrow hc tail ihc iht
    obtain ⟨haccepted,hcomputed⟩ := ihc
    obtain ⟨tailGood,rs,hprod,hchildren,hnum⟩ := iht
    refine ⟨.next hi hprev hq hqn hk hkl ht htl hqt hu hacc ha2 hcap hrow hcomputed tailGood,
      ⟨q,k,t⟩::rs,?_,?_,?_⟩
    · have hacc2 : acc2=acc*q^k := by
        unfold capped at hcap
        split at hcap
        · exact hcap
        · omega
      simp only [product]
      rw [←Nat.mul_assoc,←hacc2,hprod]
    · intro r hr
      rcases List.mem_cons.mp hr with eq | mem
      · subst r; exact haccepted
      · exact hchildren r mem
    · intro r hr
      rcases List.mem_cons.mp hr with eq | mem
      · subst r; exact ⟨hk,ht,hqt,hu⟩
      · exact hnum r mem

theorem treeGoodPrime (n : Nat) (cert : Value) (h : TreeGood n cert) : PrimeNat n :=
  acceptedPrime (treeResult h).1

#print axioms treeResult
#print axioms treeGoodPrime
end LoomE3.ShelfPrime
