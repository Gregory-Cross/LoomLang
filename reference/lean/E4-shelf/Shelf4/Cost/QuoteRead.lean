import Shelf4.Cost.ReadChecked
import Shelf4.Cost.SizeTariffs
/-
Which bound belongs to which operation of program 08.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost
open Numeric
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
theorem site_cmp {D calls target j s a b} (hD:3≤D) (hs:quoteCategory s=3)
    (ha:width a≤D)(hb:width b≤D) :
    (primEvent .compare a b).1.price≤(localLimits D calls target j).quote s := by
  change _≤weights D calls (quoteCategory s%11)
  rw [hs]
  exact cmp_width_quote D a b hD ha hb
-- Separate product quote lemma, where both operands are known natural.
theorem site_product (D:Nat) (calls:Nat→Pair) (target s:Site) (j a b:Nat)
    (hs:quoteCategory s=4)(ha:bits a≤2*D)(hb:bits b≤D) :
    (primEvent .compare (.nat a) (.nat b)).1.price≤(localLimits D calls target j).quote s := by
  change _≤weights D calls (quoteCategory s%11)
  rw [hs]
  exact cmp2_bound D a b ha hb
theorem site_len {D calls target j s v} (hD:3≤D) (hs:quoteCategory s=2)(hv:width v≤D) :
    (lengthEvent v).1.price≤(localLimits D calls target j).quote s := by
  change _≤weights D calls (quoteCategory s%11)
  rw [hs]
  exact length_width_quote D v hD hv
theorem site_get {D calls target j s vs i} (hD:3≤D) (hs:quoteCategory s=1)(hi:width i≤D) :
    (getEvent (.tuple vs) i).1.price≤(localLimits D calls target j).quote s := by
  change _≤weights D calls (quoteCategory s%11)
  rw [hs]
  exact get_width_quote D vs i hD hi
theorem keep_cmp {D calls target j s a b o} (hD:3≤D) (hs:quoteCategory s=3)
    (ha:width a≤D)(hb:width b≤D) :
    keepQuote (localLimits D calls target j) s (primEvent .compare a b).1 o=o :=
  keep_ok (site_cmp hD hs ha hb)
theorem checked_len {D calls target j s v} (hD:3≤D) (hs:quoteCategory s=2)(hv:width v≤D) :
    checkedQuote (localLimits D calls target j) s (lengthEvent v).1 (lengthEvent v).2=some (lengthEvent v).2 :=
  checked_ok (site_len hD hs hv)
theorem checked_get {D calls target j s vs i} (hD:3≤D) (hs:quoteCategory s=1)(hi:width i≤D) :
    checkedQuote (localLimits D calls target j) s (getEvent (.tuple vs) i).1 (getEvent (.tuple vs) i).2=some (getEvent (.tuple vs) i).2 :=
  checked_ok (site_get hD hs hi)

end LoomE4.Cost
namespace LoomE4.Cost
open Numeric
theorem checked_sub {D calls target j s a b} (hs:quoteCategory s=5)(ha:bits a≤D)(hb:bits b≤D) :
    checkedQuote (localLimits D calls target j) s (primEvent .sub (.nat a) (.nat b)).1
      (primEvent .sub (.nat a) (.nat b)).2=some (.nat (a-b)) := by
  apply checked_ok
  change _≤weights D calls (quoteCategory s%11)
  rw [hs]
  exact sub_bound D a b ha hb
theorem checked_add {D calls target j s a b} (hs:quoteCategory s=6)(ha:bits a≤D)(hb:bits b≤D)(hc:bits (a+b)≤D) :
    checkedQuote (localLimits D calls target j) s (primEvent .add (.nat a) (.nat b)).1
      (primEvent .add (.nat a) (.nat b)).2=some (.nat (a+b)) := by
  apply checked_ok
  change _≤weights D calls (quoteCategory s%11)
  rw [hs]
  exact add_bound D a b ha hb hc
end LoomE4.Cost
