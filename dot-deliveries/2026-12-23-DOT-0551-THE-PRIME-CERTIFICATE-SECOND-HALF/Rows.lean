import RowsBase
import RowsStep0
import RowsStep1
import RowsStep2
import RowsStep3
import RowsStep4
import RowsStep5
import RowsStep6
import RowsStep7
import Pow
import Prod
namespace LoomE3.ShelfPrime
/-- Positive path extraction *premises*, not a converse.
The recursive child premise is exact paid truth.1. The indexed tail ensures finite
recursion and exact final product; data are tied to each source get. -/
inductive RowsGood (n lim g : Nat) (fs : List Value) (len : Nat) :
    Nat → Nat → Nat → Prop where
  | done (prev : Nat) : RowsGood n lim g fs len len prev lim
  | next {i prev acc q k t acc2 : Nat} {child : Value}
      (hi : i<len) (hprev:prev<q) (hq:0<q) (hqn:q<n) (hk:0<k) (hkl:k≤lim)
      (ht:0<t) (htl:t≤lim) (hqt:q*t=lim) (hu:g^t%n≠1)
      (hacc:acc≤lim) (ha2:0<acc2) (hcap:acc2=capped lim acc q k)
      (hrow:fs[i]?=some (.tuple [.nat q,.nat k,.nat t,child]))
      (hc:∃ c, Computes program [.nat q,child] primeBody (.case truth 1 .empty) c)
      (tail:RowsGood n lim g fs len (i+1) q acc2) : RowsGood n lim g fs len i prev acc

theorem rowsGoodComputes {n lim g : Nat} {fs : List Value} {len i prev acc : Nat}
    (hn:1<n) (hg:g<n) (h:RowsGood n lim g fs len i prev acc) :
    ∃ c, Computes program [.nat n,.nat lim,.nat g,.tuple fs,.nat i,.nat prev,.nat acc,.nat len]
      rowsBody (.case truth 1 .empty) c := by
  induction h with
  | done prev => exact rows_done1 n lim g fs len prev lim len rfl rfl
  | @next i prev acc q k t acc2 child hi hprev hq hqn hk hkl ht htl hqt hu hacc ha2 hcap hrow hc tail ih =>
    obtain ⟨c1,hm⟩ := mulCorrect q t
    obtain ⟨c2,hc⟩ := hc
    obtain ⟨c3,hp⟩ := powCorrect g t n hg hn
    obtain ⟨c4,ha⟩ := prodCorrect lim acc q k hacc hq
    rw [←hcap] at ha
    obtain ⟨c5,hr⟩ := ih
    let u := g^t%n
    let ret : Value := .case truth 1 .empty
    have hret : Computes program [.nat n,.nat lim,.nat g,.tuple fs,.nat (i+1),.nat q,.nat acc2,.nat len] rowsBody ret c5 := hr
    by_cases kl:k<lim
    · by_cases tl:t<lim
      · by_cases ul:u<1
        · exact rows_step0 n lim g fs i prev acc len q k t u acc2 child ret c1 c2 c3 c4 c5 hi hq hk ht hprev hqn kl tl hqt ul ha2 hrow hm hc hp ha hret
        · exact rows_step1 n lim g fs i prev acc len q k t u acc2 child ret c1 c2 c3 c4 c5 hi hq hk ht hprev hqn kl tl hqt (by change u≠1 at hu; omega) ha2 hrow hm hc hp ha hret
      · by_cases ul:u<1
        · exact rows_step2 n lim g fs i prev acc len q k t u acc2 child ret c1 c2 c3 c4 c5 hi hq hk ht hprev hqn kl (by omega) hqt ul ha2 hrow hm hc hp ha hret
        · exact rows_step3 n lim g fs i prev acc len q k t u acc2 child ret c1 c2 c3 c4 c5 hi hq hk ht hprev hqn kl (by omega) hqt (by change u≠1 at hu; omega) ha2 hrow hm hc hp ha hret
    · by_cases tl:t<lim
      · by_cases ul:u<1
        · exact rows_step4 n lim g fs i prev acc len q k t u acc2 child ret c1 c2 c3 c4 c5 hi hq hk ht hprev hqn (by omega) tl hqt ul ha2 hrow hm hc hp ha hret
        · exact rows_step5 n lim g fs i prev acc len q k t u acc2 child ret c1 c2 c3 c4 c5 hi hq hk ht hprev hqn (by omega) tl hqt (by change u≠1 at hu; omega) ha2 hrow hm hc hp ha hret
      · by_cases ul:u<1
        · exact rows_step6 n lim g fs i prev acc len q k t u acc2 child ret c1 c2 c3 c4 c5 hi hq hk ht hprev hqn (by omega) (by omega) hqt ul ha2 hrow hm hc hp ha hret
        · exact rows_step7 n lim g fs i prev acc len q k t u acc2 child ret c1 c2 c3 c4 c5 hi hq hk ht hprev hqn (by omega) (by omega) hqt (by change u≠1 at hu; omega) ha2 hrow hm hc hp ha hret
#print axioms rowsGoodComputes
end LoomE3.ShelfPrime
