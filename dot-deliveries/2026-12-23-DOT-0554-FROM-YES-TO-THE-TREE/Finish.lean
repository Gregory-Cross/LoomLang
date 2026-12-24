import PrimeInv
import Final
namespace LoomE3.ShelfPrime
open LoomE3.Invert
open _root_.ShelfPrime
theorem cappedLe (lim acc q k : Nat) : capped lim acc q k≤lim := by
  unfold capped
  split <;> omega

theorem rowsTreeInv (n lim g : Nat) (fs : List Value) (len : Nat) (hn:1<n) (hg:g<n)
    (hlen:len=fs.length)
    (child : ∀ q<n, ∀ cert p, Eval program [.nat q,cert] primeBody (.case truth 1 p) → TreeGood q cert)
    (i prev acc : Nat) (ha:acc≤lim) (outPayload:Value)
    (h:Eval program (REnv n lim g fs i prev acc len) rowsBody (.case truth 1 outPayload)) :
    TreeRows n lim g fs len i prev acc := by
  have all : ∀ d i prev acc p, len-i=d → acc≤lim →
      Eval program (REnv n lim g fs i prev acc len) rowsBody (.case truth 1 p) →
      TreeRows n lim g fs len i prev acc := by
    intro d
    induction d using Nat.strongRecOn with
    | ind d ih =>
      intro i prev acc p hd ha h
      cases rowsFact n lim g fs i prev acc len p hn hg ha hlen h with
      | done hi hm =>
        subst i; subst acc
        exact .done n lim g len prev fs
      | @next q k t cert payload hi hprev hq hqn hk hkl ht htl hqt hu hrow ha2 hc tail =>
        have hc' := child q hqn cert payload hc
        have ht' := ih (len-(i+1)) (by omega) (i+1) q (capped lim acc q k) p rfl (cappedLe ..) tail
        exact .next hi hprev hq hqn hk hkl ht htl hqt hu ha ha2 rfl hrow hc' ht'
  exact all (len-i) i prev acc outPayload rfl ha h

theorem primeTreeInv (n:Nat) (cert p:Value)
    (h:Eval program [.nat n,cert] primeBody (.case truth 1 p)) : TreeGood n cert := by
  induction n using Nat.strongRecOn generalizing cert p with
  | ind n ih =>
    cases primeFact n cert p h with
    | leaf hn hc =>
      subst n; subst cert; exact .leaf
    | @node g fs payload hn hg1 hg hfs hc hrows last =>
      subst cert
      have rows := rowsTreeInv n (n-1) g fs fs.length (by omega) hg rfl
        (fun q hq c p h => ih q hq c p h) 0 1 1 (by omega) payload hrows
      exact .node hn hg1 hg hfs rows last

theorem extractAll : ExtractTreeGood := by
  intro v σ grant out hr hy
  obtain ⟨n,c,p,hv,hp⟩ := wholeCheckInv hr hy
  exact ⟨n,c,hv,primeTreeInv n c p hp⟩

theorem ordinaryYesPrime :
    ∀ v σ grant out, Runs program σ v grant out → out.result=.returned yes →
    ∃ n cert, v=question n cert ∧ PrimeNat n := fullSoundnessConditional extractAll

#print axioms rowsTreeInv
#print axioms primeTreeInv
#print axioms extractAll
#print axioms ordinaryYesPrime
end LoomE3.ShelfPrime
