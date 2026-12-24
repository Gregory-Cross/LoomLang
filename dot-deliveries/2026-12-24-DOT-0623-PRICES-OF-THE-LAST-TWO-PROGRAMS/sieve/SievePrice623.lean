import Shelf4.Count.Program
namespace LoomE4.SievePrice623
open CountGenerated
set_option maxRecDepth 10000
set_option maxHeartbeats 2000000
abbrev R := Nat × Pair
def fee (n : Nat) : Pair := ⟨n,0⟩
def repeatR (v s n : Nat) : R :=
 if 0<s ∧ s<n then
   let r := repeatR (v ||| (v <<< s)) (s+s) n
   (r.1,fee 9 + (compareQuote s n).price + (shlQuote v s).price +
     (orQuote v (v <<< s)).price + (addQuote s s).price + r.2)
 else (v,fee 3+(compareQuote s n).price)
termination_by n-s
decreasing_by omega

macro "pairprice" : tactic => `(tactic| apply Pair.ext' <;> simp only [fee,Pair.add_W,Pair.add_C,localQuote,literalQuote,entryQuote,callQuote,Quote.price,Quote.known] <;> omega)
macro "locs" : tactic => `(tactic| first | exact computes_loc rfl | exact computes_lit)

theorem analyseLess (env:List Value) (x y:Nat) (yes no:Expr) (h:x<y) :
 analyse env order [(0,yes)] (some no) (orderOf x y)=some (.eval (.empty::env) yes) := by
 simp [orderOf,order,analyse,findArm,h]
theorem analyseNotLess (env:List Value) (x y:Nat) (yes no:Expr) (h:¬x<y) :
 analyse env order [(0,yes)] (some no) (orderOf x y)=some (.eval env no) := by
 by_cases e:x=y <;> simp [orderOf,order,analyse,findArm,h,e]
theorem analyseEqual (env:List Value) (x y:Nat) (yes no:Expr) (h:x=y) :
 analyse env order [(1,yes)] (some no) (orderOf x y)=some (.eval (.empty::env) yes) := by
 subst y; simp [orderOf,order,analyse,findArm]
theorem analyseNotEqual (env:List Value) (x y:Nat) (yes no:Expr) (h:x≠y) :
 analyse env order [(1,yes)] (some no) (orderOf x y)=some (.eval env no) := by
 by_cases e:x<y <;> simp [orderOf,order,analyse,findArm,h,e]
theorem repeat_compute (v s n : Nat) (hs:0<s) :
 Computes program [.nat v,.nat s,.nat n] body_repeat (.nat (repeatR v s n).1) (repeatR v s n).2 := by
 rw [repeatR]
 by_cases h:s<n
 · rw [ite_eq_left ⟨hs,h⟩]
   unfold body_repeat
   apply Computes.cast
   · apply computes_caseOf (computes_compare (computes_loc rfl) (computes_loc rfl))
     · exact analyseLess _ _ _ _ _ h
     · exact computes_call (obtains_cons (computes_or (computes_loc rfl) (computes_shl (computes_loc rfl) (computes_loc rfl))) (obtains_cons (computes_add (computes_loc rfl) (computes_loc rfl)) (obtains_cons (computes_loc rfl) obtains_nil))) rfl rfl (repeat_compute _ _ _ (by omega))
   · pairprice
 · rw [ite_eq_right (by omega : ¬ (0<s ∧ s<n))]
   unfold body_repeat
   apply Computes.cast
   · apply computes_caseOf (computes_compare (computes_loc rfl) (computes_loc rfl))
     · exact analyseNotLess _ _ _ _ _ h
     · exact computes_loc rfl
   · pairprice
termination_by n-s
decreasing_by omega

def strikeR (p sq n a:Nat) : R :=
 let r:=repeatR 1 p (n-sq)
 let z:=r.1 <<< sq
 (a ^^^ (a &&& z),fee 8+(subQuote n sq).price+r.2+(shlQuote r.1 sq).price+(andQuote a z).price+(xorQuote a (a &&& z)).price)

theorem strike_compute (p sq n a:Nat) (hp:0<p) :
 Computes program [.nat p,.nat sq,.nat n,.nat a] body_strike (.nat (strikeR p sq n a).1) (strikeR p sq n a).2 := by
 unfold body_strike strikeR
 refine Computes.cast (computes_xor (computes_loc rfl) (computes_and (computes_loc rfl) (computes_shl (computes_call (obtains_cons computes_lit (obtains_cons (computes_loc rfl) (obtains_cons (computes_sub (computes_loc rfl) (computes_loc rfl)) obtains_nil))) rfl rfl (repeat_compute 1 p (n-sq) hp)) (computes_loc rfl)))) ?_
 pairprice

def sieveR (p n a : Nat) : R :=
 if 0<p ∧ p*p<n then
   let t:= if a &&& (1 <<< p)=0 then (a,fee 1) else let r:=strikeR p (p*p) n a; (r.1,fee 5+r.2)
   let r:=sieveR (p+1) n t.1
   (r.1,fee 12+(mulQuote p p).price+(compareQuote (p*p) n).price+
      (addQuote p 1).price+(shlQuote 1 p).price+(andQuote a (1 <<< p)).price+(compareQuote (a &&& (1 <<< p)) 0).price+t.2+r.2)
 else (a,fee 5+(mulQuote p p).price+(compareQuote (p*p) n).price)
termination_by n-p
decreasing_by
 have hpp := Nat.mul_le_mul_left p (show 1≤p by omega)
 omega

theorem sieve_compute (p n a:Nat) (hp:0<p) :
 Computes program [.nat p,.nat n,.nat a] body_sieve (.nat (sieveR p n a).1) (sieveR p n a).2 := by
 rw [sieveR]
 by_cases h:p*p<n
 · rw [ite_eq_left ⟨hp,h⟩]
   by_cases hz:a &&& (1 <<< p)=0
   · rw [ite_eq_left hz]
     unfold body_sieve
     apply Computes.cast
     · apply computes_let (computes_mul (computes_loc rfl) (computes_loc rfl))
       apply computes_caseOf (computes_compare (computes_loc rfl) (computes_loc rfl))
       · exact analyseLess _ _ _ _ _ h
       · apply computes_call (h := sieve_compute (p+1) n a (by omega))
         · apply obtains_cons (computes_add (computes_loc rfl) computes_lit)
           apply obtains_cons (computes_loc rfl)
           apply obtains_cons
           · apply computes_caseOf (computes_compare (computes_and (computes_loc rfl) (computes_shl computes_lit (computes_loc rfl))) computes_lit)
             · exact analyseEqual _ _ _ _ _ hz
             · exact computes_loc rfl
           · exact obtains_nil
         · rfl
         · rfl
     · pairprice
   · rw [ite_eq_right hz]
     unfold body_sieve
     apply Computes.cast
     · apply computes_let (computes_mul (computes_loc rfl) (computes_loc rfl))
       apply computes_caseOf (computes_compare (computes_loc rfl) (computes_loc rfl))
       · exact analyseLess _ _ _ _ _ h
       · apply computes_call (h := sieve_compute (p+1) n (strikeR p (p*p) n a).1 (by omega))
         · apply obtains_cons (computes_add (computes_loc rfl) computes_lit)
           apply obtains_cons (computes_loc rfl)
           apply obtains_cons
           · apply computes_caseOf (computes_compare (computes_and (computes_loc rfl) (computes_shl computes_lit (computes_loc rfl))) computes_lit)
             · exact analyseNotEqual _ _ _ _ _ hz
             · exact computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl) obtains_nil)))) rfl rfl (strike_compute p (p*p) n a hp)
           · exact obtains_nil
         · rfl
         · rfl
     · pairprice
 · rw [ite_eq_right (by omega : ¬ (0<p ∧ p*p<n))]
   unfold body_sieve
   apply Computes.cast
   · apply computes_let (computes_mul (computes_loc rfl) (computes_loc rfl))
     apply computes_caseOf (computes_compare (computes_loc rfl) (computes_loc rfl))
     · exact analyseNotLess _ _ _ _ _ h
     · exact computes_loc rfl
   · pairprice
termination_by n-p
decreasing_by
  all_goals have hpp := Nat.mul_le_mul_left p (show 1≤p by omega)
  all_goals omega

def foldR (a h n:Nat) : R :=
 if 0<h ∧ h<n then
   let v:=(1 <<< h)-1
   let t:=repeatR v (h+h) n
   let lo:=a &&& t.1
   let hi:=(a >>> h) &&& t.1
   let r:=foldR (lo+hi) (h+h) n
   (r.1,fee 18+(compareQuote h n).price+(shlQuote 1 h).price+(subQuote (1 <<< h) 1).price+
      (addQuote h h).price+t.2+(andQuote a t.1).price+(shrQuote a h).price+
      (andQuote (a >>> h) t.1).price+(addQuote lo hi).price+(addQuote h h).price+r.2)
 else (a,fee 3+(compareQuote h n).price)
termination_by n-h
decreasing_by omega

theorem fold_compute (a h n:Nat) (hh:0<h) :
 Computes program [.nat a,.nat h,.nat n] body_fold (.nat (foldR a h n).1) (foldR a h n).2 := by
 rw [foldR]
 by_cases hn:h<n
 · rw [ite_eq_left ⟨hh,hn⟩]
   unfold body_fold
   apply Computes.cast
   · apply computes_caseOf (computes_compare (computes_loc rfl) (computes_loc rfl))
     · exact analyseLess _ _ _ _ _ hn
     · let t:=repeatR ((1 <<< h)-1) (h+h) n
       apply computes_let (computes_call (obtains_cons (computes_sub (computes_shl computes_lit (computes_loc rfl)) computes_lit) (obtains_cons (computes_add (computes_loc rfl) (computes_loc rfl)) (obtains_cons (computes_loc rfl) obtains_nil))) rfl rfl (repeat_compute ((1 <<< h)-1) (h+h) n (by omega)))
       exact computes_call (obtains_cons (computes_add (computes_and (computes_loc rfl) (computes_loc rfl)) (computes_and (computes_shr (computes_loc rfl) (computes_loc rfl)) (computes_loc rfl))) (obtains_cons (computes_add (computes_loc rfl) (computes_loc rfl)) (obtains_cons (computes_loc rfl) obtains_nil))) rfl rfl (fold_compute ((a &&& t.1)+((a >>> h) &&& t.1)) (h+h) n (by omega))
   · pairprice
 · rw [ite_eq_right (by omega : ¬ (0<h ∧ h<n))]
   unfold body_fold
   apply Computes.cast
   · apply computes_caseOf (computes_compare (computes_loc rfl) (computes_loc rfl))
     · exact analyseNotLess _ _ _ _ _ hn
     · exact computes_loc rfl
   · pairprice
termination_by n-h
decreasing_by omega

def countR (n:Nat) : R :=
 if n≤2 then (0,fee 3+(compareQuote n 2).price)
 else
   let t:=sieveR 2 n ((1 <<< n)-4)
   let r:=foldR t.1 1 n
   (r.1,fee 11+(compareQuote n 2).price+(shlQuote 1 n).price+(subQuote (1 <<< n) 4).price+t.2+r.2)

def bodyPrice (v:Value) : Pair := match v with
 | .nat n => (countR n).2
 | _ => fee 2+(primEvent .compare v (.nat 2)).1.price
def result (v:Value) : Value := match v with
 | .nat n => .nat (countR n).1
 | _ => .none

def price (v:Value) : Pair := entryQuote.price+bodyPrice v

theorem analyseGreater (env:List Value) (x y:Nat) (yes no:Expr) (h:y<x) :
 analyse env order [(2,yes)] (some no) (orderOf x y)=some (.eval (.empty::env) yes) := by
 have hn:¬x<y := by omega
 have he:x≠y := by omega
 simp [orderOf,order,analyse,findArm,hn,he]
theorem analyseNotGreater (env:List Value) (x y:Nat) (yes no:Expr) (h:x≤y) :
 analyse env order [(2,yes)] (some no) (orderOf x y)=some (.eval env no) := by
 by_cases e:x<y
 · simp [orderOf,order,analyse,findArm,e]
 · have he:x=y:=by omega
   simp [orderOf,order,analyse,findArm,he]

theorem count_compute (v:Value) :
 Computes program [v] body_count (result v) (bodyPrice v) := by
 cases v with
 | nat n =>
   change Computes program [.nat n] body_count (.nat (countR n).1) (countR n).2
   unfold countR
   by_cases h:n≤2
   · rw [ite_eq_left h]
     unfold body_count
     apply Computes.cast
     · apply computes_caseOf (computes_compare (computes_loc rfl) computes_lit)
       · exact analyseNotGreater _ _ _ _ _ h
       · exact computes_lit
     · pairprice
   · rw [ite_eq_right h]
     unfold body_count
     apply Computes.cast
     · apply computes_caseOf (computes_compare (computes_loc rfl) computes_lit)
       · exact analyseGreater _ _ _ _ _ (by omega)
       · exact computes_call (obtains_cons (computes_call (obtains_cons computes_lit (obtains_cons (computes_loc rfl) (obtains_cons (computes_sub (computes_shl computes_lit (computes_loc rfl)) computes_lit) obtains_nil))) rfl rfl (sieve_compute 2 n ((1 <<< n)-4) (by decide))) (obtains_cons computes_lit (obtains_cons (computes_loc rfl) obtains_nil))) rfl rfl (fold_compute (sieveR 2 n ((1 <<< n)-4)).1 1 n (by decide))
     · pairprice
 | tuple vs =>
   apply Computes.cast (computes_caseOf_outside (computes_prim (computes_loc rfl) computes_lit) rfl)
   try unfold bodyPrice
   pairprice
 | case c j x =>
   apply Computes.cast (computes_caseOf_outside (computes_prim (computes_loc rfl) computes_lit) rfl)
   try unfold bodyPrice
   pairprice

theorem whole (v:Value) : Returns program v (result v) (price v) :=
 program_returns_whole rfl rfl (count_compute v)

-- Executable measurements, not kernel numeral proofs.
#eval (price (.nat 7), (countR 7).1)
#eval (price (.nat 31), (countR 31).1)
#eval (price (.nat 127), (countR 127).1)
#eval (price (.nat 511), (countR 511).1)
#eval (price (.nat 2047), (countR 2047).1)
example : price (.tuple []) = ⟨7,0⟩ := by decide
example : result (.tuple []) = .none := rfl
-- Wrong-price formula controls, checked by the kernel.
theorem fault_no_entry (v:Value) : ¬ (price v).W ≤ (bodyPrice v).W := by
 simp [price,entryQuote,Quote.price,Quote.known]
theorem fault_no_construction : ¬ (price (.nat 0)).C ≤ 0 := by decide
#print axioms fault_no_entry
#print axioms fault_no_construction
#print axioms repeat_compute
#print axioms strike_compute
#print axioms sieve_compute
#print axioms fold_compute
#print axioms whole
end LoomE4.SievePrice623
