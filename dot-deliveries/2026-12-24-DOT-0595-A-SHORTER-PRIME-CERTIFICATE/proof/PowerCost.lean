import Shelf4.Proth.Program
import Shelf4.Prime.Arithmetic
import LoomE4.Rules
namespace LoomE4.ProthShelf.Price
open LoomE4 ProthGenerated
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def mmulPrice (a b n:Nat) : Pair :=
  ⟨7,0⟩+(mulQuote a b).price+(divmodQuote (a*b) n).price

def powbinPrice (g e n acc:Nat) : Pair :=
  if e=0 then ⟨3,0⟩+(compareQuote e 0).price
  else if e=1 then ⟨8,0⟩+(compareQuote e 0).price+(compareQuote e 1).price+mmulPrice acc g n
  else
    let common:Pair := ⟨17,0⟩+(compareQuote e 0).price+(compareQuote e 1).price+
      (shrQuote e 1).price+(andQuote e 1).price+(compareQuote (e%2) 0).price+mmulPrice g g n
    if e%2=0 then common+powbinPrice (g*g%n) (e/2) n acc
    else common+⟨3,0⟩+mmulPrice acc g n+powbinPrice (g*g%n) (e/2) n (acc*g%n)
termination_by e
decreasing_by all_goals exact Nat.div_lt_self (by omega) (by decide)

def powPrice (g e n:Nat) : Pair := ⟨5,0⟩+powbinPrice g e n 1

theorem mmulCompute (a b n:Nat) :
    Computes program [.nat a,.nat b,.nat n] body_mmul (.nat (a*b%n)) (mmulPrice a b n) := by
  unfold body_mmul
  apply Computes.cast (computes_get_inside (computes_divmod (computes_mul (computes_loc (i:=0) rfl) (computes_loc (i:=1) rfl)) (computes_loc (i:=2) rfl)) computes_lit rfl)
  apply Pair.ext' <;> simp [mmulPrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,show bits 1=1 by decide] <;> omega

theorem callMM {env:List Value} {es:List Expr} {p:Pair} {s:Site} {a b n:Nat}
    (h:Obtains program env es [.nat a,.nat b,.nat n] p) :
    Computes program env (.call s 1 es) (.nat (a*b%n)) (p+callQuote.price+mmulPrice a b n) :=
  computes_call h (d:=definition_mmul) rfl rfl (mmulCompute a b n)

theorem callBin {env:List Value} {es:List Expr} {p q:Pair} {s:Site} {g e n acc:Nat}
    (h:Obtains program env es [.nat g,.nat e,.nat n,.nat acc] p)
    (hb:Computes program [.nat g,.nat e,.nat n,.nat acc] body_powbin (.nat (acc*g^e%n)) q) :
    Computes program env (.call s 3 es) (.nat (acc*g^e%n)) (p+callQuote.price+q) :=
  computes_call h (d:=definition_powbin) rfl rfl hb

theorem powbinCompute (g e n acc:Nat) (hn:1<n) (ha:acc<n) :
    Computes program [.nat g,.nat e,.nat n,.nat acc] body_powbin
      (.nat (acc*g^e%n)) (powbinPrice g e n acc) := by
  rw [powbinPrice]
  by_cases he:e=0
  · subst e
    simp only [ite_true,Nat.pow_zero,Nat.mul_one,Nat.mod_eq_of_lt ha]
    unfold body_powbin
    apply Computes.cast (computes_caseOf (computes_compare (computes_loc (i:=1) rfl) computes_lit) rfl (computes_loc (i:=4) rfl))
    apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote] <;> omega
  · simp only [he,ite_false]
    by_cases he1:e=1
    · subst e
      simp only [ite_true,Nat.reduceEqDiff,ite_false,Nat.pow_one]
      unfold body_powbin
      apply Computes.cast (computes_caseOf (computes_compare (computes_loc (i:=1) rfl) computes_lit) rfl
        (computes_caseOf (computes_compare (computes_loc (i:=2) rfl) computes_lit) rfl
          (callMM (obtains_cons (computes_loc (i:=5) rfl) (obtains_two (computes_loc (i:=2) rfl) (computes_loc (i:=4) rfl))))))
      apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> omega
    · simp only [he1,ite_false]
      have hl:1<e:=by omega
      have hshift:e>>>1=e/2:=by rw [Nat.shiftRight_eq_div_pow,Nat.pow_one]
      have hpar:e&&&1=e%2:=Nat.and_one_is_mod e
      have hshr:=computes_shr (P:=program) (env:=[Value.empty,Value.empty,.nat g,.nat e,.nat n,.nat acc])
        (s:=⟨"powbin","n52"⟩) (computes_loc (s:=⟨"powbin","n53"⟩) (i:=3) rfl)
        (computes_lit (s:=⟨"powbin","n54"⟩) (v:=.nat 1))
      rw [hshift] at hshr
      have hband:=computes_and (P:=program) (env:=[.nat (e/2),Value.empty,Value.empty,.nat g,.nat e,.nat n,.nat acc])
        (s:=⟨"powbin","n57"⟩) (computes_loc (s:=⟨"powbin","n58"⟩) (i:=4) rfl)
        (computes_lit (s:=⟨"powbin","n59"⟩) (v:=.nat 1))
      rw [hpar] at hband
      have hc0:=computes_compare (P:=program) (env:=[.nat g,.nat e,.nat n,.nat acc])
        (s:=⟨"powbin","n1"⟩) (computes_loc (s:=⟨"powbin","n2"⟩) (i:=1) rfl)
        (computes_lit (s:=⟨"powbin","n3"⟩) (v:=.nat 0))
      have hc1:=computes_compare (P:=program) (env:=[Value.empty,.nat g,.nat e,.nat n,.nat acc])
        (s:=⟨"powbin","n7"⟩) (computes_loc (s:=⟨"powbin","n8"⟩) (i:=2) rfl)
        (computes_lit (s:=⟨"powbin","n9"⟩) (v:=.nat 1))
      have hcpar:=computes_compare (s:=⟨"powbin","n56"⟩) hband
        (computes_lit (s:=⟨"powbin","n60"⟩) (v:=.nat 0))
      rcases Nat.mod_two_eq_zero_or_one e with h0|h1
      · simp only [h0,ite_true]
        have hrec:=powbinCompute (g*g%n) (e/2) n acc hn ha
        rw [←LoomE4.ShelfPrime.powbin_even g e n acc h0]
        unfold body_powbin
        let r:=localQuote.price
        let l:=literalQuote.price
        let cc:=callQuote.price
        let sq:=r+(r+r)+cc+mmulPrice g g n
        let raw:= (r+l+(compareQuote e 0).price) +
          ((r+l+(compareQuote e 1).price)+((r+l+(shrQuote e 1).price)+
          (((r+l+(andQuote e 1).price)+l+(compareQuote (e%2) 0).price)+
          ((sq+(r+(r+r)))+cc+powbinPrice (g*g%n) (e/2) n acc))))
        refine Computes.cast (p:=raw) ?_ ?_
        · dsimp only [raw,sq,r,l,cc]
          apply computes_caseOf hc0
          · rw [show orderOf e 0 = .case order 2 .empty by simp [orderOf,he]]
            rfl
          · apply computes_caseOf hc1
            · rw [show orderOf e 1 = .case order 2 .empty by simp [orderOf,he1,show ¬ e<1 by omega]]
              rfl
            · refine computes_let hshr ?_
              apply computes_caseOf hcpar
              · rw [h0];rfl
              · exact callBin (obtains_cons
                  (callMM (obtains_cons (computes_loc (i:=4) rfl) (obtains_two (computes_loc (i:=4) rfl) (computes_loc (i:=6) rfl))))
                  (obtains_cons (computes_loc (i:=1) rfl) (obtains_two (computes_loc (i:=6) rfl) (computes_loc (i:=7) rfl)))) hrec
        · apply Pair.ext' <;> simp [raw,sq,r,l,cc,h0,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> omega
      · simp only [h1,Nat.reduceEqDiff,ite_false]
        have hrec:=powbinCompute (g*g%n) (e/2) n (acc*g%n) hn (Nat.mod_lt _ (by omega))
        rw [←LoomE4.ShelfPrime.powbin_odd g e n acc h1]
        unfold body_powbin
        let r:=localQuote.price
        let l:=literalQuote.price
        let cc:=callQuote.price
        let sq:=r+(r+r)+cc+mmulPrice g g n
        let ac:=r+(r+r)+cc+mmulPrice acc g n
        let raw:= (r+l+(compareQuote e 0).price) +
          ((r+l+(compareQuote e 1).price)+((r+l+(shrQuote e 1).price)+
          (((r+l+(andQuote e 1).price)+l+(compareQuote (e%2) 0).price)+
          ((sq+(r+(r+ac)))+cc+powbinPrice (g*g%n) (e/2) n (acc*g%n)))))
        refine Computes.cast (p:=raw) ?_ ?_
        · dsimp only [raw,sq,ac,r,l,cc]
          apply computes_caseOf hc0
          · rw [show orderOf e 0 = .case order 2 .empty by simp [orderOf,he]]
            rfl
          · apply computes_caseOf hc1
            · rw [show orderOf e 1 = .case order 2 .empty by simp [orderOf,he1,show ¬ e<1 by omega]]
              rfl
            · refine computes_let hshr ?_
              apply computes_caseOf hcpar
              · rw [h1];rfl
              · exact callBin (obtains_cons
                  (callMM (obtains_cons (computes_loc (i:=4) rfl) (obtains_two (computes_loc (i:=4) rfl) (computes_loc (i:=6) rfl))))
                  (obtains_cons (computes_loc (i:=1) rfl) (obtains_two (computes_loc (i:=6) rfl)
                    (callMM (obtains_cons (computes_loc (i:=7) rfl) (obtains_two (computes_loc (i:=4) rfl) (computes_loc (i:=6) rfl))))))) hrec
        · apply Pair.ext' <;> simp [raw,sq,ac,r,l,cc,h1,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> omega
termination_by e

theorem powCompute (g e n:Nat) (hg:g<n) (hn:1<n) :
    Computes program [.nat g,.nat e,.nat n] body_pow (.nat (g^e%n)) (powPrice g e n) := by
  have hb:=powbinCompute g e n 1 hn hn
  simp only [Nat.one_mul] at hb
  unfold body_pow
  apply Computes.cast (computes_call (obtains_cons (computes_loc (i:=0) rfl)
    (obtains_cons (computes_loc (i:=1) rfl) (obtains_two (computes_loc (i:=2) rfl) computes_lit)))
    (d:=definition_powbin) rfl rfl hb)
  apply Pair.ext' <;> simp [powPrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> omega

#print axioms mmulCompute
#print axioms powbinCompute
#print axioms powCompute
end LoomE4.ProthShelf.Price
