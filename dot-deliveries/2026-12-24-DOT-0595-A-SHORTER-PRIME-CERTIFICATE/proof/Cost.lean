import Shelf4.Proth.Proved
import Shelf4.Proth.PowerCost
namespace LoomE4.ProthShelf.Price
open LoomE4 ProthGenerated
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

def rd : Pair := localQuote.price
def lit : Pair := literalQuote.price
def call : Pair := callQuote.price
def cp (op:PrimOp) (x y:Value) : Pair := (primEvent op x y).1.price
def scalarCost (a b:Value) : Pair := rd+rd+cp .compare a b+call+lit

theorem eqCost (a b:Value) : Computes program [a,b] body_eq (flag (eqB a b)) (scalarCost a b) := by
  rw [body_eq]
  have hc := computes_prim (P:=program) (env:=[a,b]) (s:=⟨"eq","s1"⟩) (op:=.compare)
    (computes_loc (s:=⟨"eq","s2"⟩) (i:=0) rfl)
    (computes_loc (s:=⟨"eq","s3"⟩) (i:=1) rfl)
  cases a <;> cases b <;>
    simp only [primEvent,eqB,flag,scalarCost,rd,lit,call,cp] at hc ⊢
  all_goals try (exact computes_call_ruled (obtains_one hc) (d:=definition_eqResult) rfl rfl rfl computes_lit)
  rename_i a b
  by_cases h:a=b
  · subst b; simp [orderOf,order,eqB,flag] at hc ⊢
    exact computes_call_ruled (obtains_one hc) (d:=definition_eqResult) rfl rfl rfl computes_lit
  · have he:(a==b)=false := by simpa [beq_iff_eq] using h
    by_cases hl:a<b <;> simp [orderOf,order,hl,h,he,eqB,flag] at hc ⊢ <;>
      exact computes_call_ruled (obtains_one hc) (d:=definition_eqResult) rfl rfl rfl computes_lit

theorem ltCost (a b:Value) : Computes program [a,b] body_lt (flag (ltB a b)) (scalarCost a b) := by
  rw [body_lt]
  have hc := computes_prim (P:=program) (env:=[a,b]) (s:=⟨"lt","s1"⟩) (op:=.compare)
    (computes_loc (s:=⟨"lt","s2"⟩) (i:=0) rfl)
    (computes_loc (s:=⟨"lt","s3"⟩) (i:=1) rfl)
  cases a <;> cases b <;>
    simp only [primEvent,ltB,flag,scalarCost,rd,lit,call,cp] at hc ⊢
  all_goals try (exact computes_call_ruled (obtains_one hc) (d:=definition_ltResult) rfl rfl rfl computes_lit)
  rename_i a b
  by_cases h:a=b
  · subst b; simp [orderOf,order,ltB,flag] at hc ⊢
    exact computes_call_ruled (obtains_one hc) (d:=definition_ltResult) rfl rfl rfl computes_lit
  · by_cases hl:a<b <;> simp [orderOf,order,hl,h,ltB,flag] at hc ⊢ <;>
      exact computes_call_ruled (obtains_one hc) (d:=definition_ltResult) rfl rfl rfl computes_lit

theorem eqCall {env s e f a b p q} (ha:Computes program env e a p) (hb:Computes program env f b q) :
    Computes program env (.call s 6 [e,f]) (flag (eqB a b)) (p+q+call+scalarCost a b) :=
  computes_call (obtains_two ha hb) (d:=definition_eq) rfl rfl (eqCost a b)
theorem ltCall {env s e f a b p q} (ha:Computes program env e a p) (hb:Computes program env f b q) :
    Computes program env (.call s 7 [e,f]) (flag (ltB a b)) (p+q+call+scalarCost a b) :=
  computes_call (obtains_two ha hb) (d:=definition_lt) rfl rfl (ltCost a b)
-- Executable residue for the price of the final comparison. Do not form g^e itself.
def fastAcc (g e n acc:Nat) : Nat :=
  if e=0 then acc
  else if e=1 then acc*g%n
  else if e%2=0 then fastAcc (g*g%n) (e/2) n acc
  else fastAcc (g*g%n) (e/2) n (acc*g%n)
termination_by e
decreasing_by all_goals exact Nat.div_lt_self (by omega) (by decide)

theorem fastAcc_correct (g e n acc:Nat)(hn:1<n)(ha:acc<n) :
    fastAcc g e n acc=acc*g^e%n := by
  rw [fastAcc]
  by_cases h:e=0
  · subst e; simp [Nat.mod_eq_of_lt ha]
  · by_cases h1:e=1
    · subst e; simp
    · simp only [h,h1,ite_false]
      rcases Nat.mod_two_eq_zero_or_one e with he | he
      · rw [he]; simp only [ite_true]
        rw [fastAcc_correct _ (e/2) n acc hn ha,ShelfPrime.powbin_even _ _ _ _ he]
      · rw [he]; simp only [Nat.reduceEqDiff,ite_false]
        rw [fastAcc_correct _ (e/2) n (acc*g%n) hn (Nat.mod_lt _ (by omega)),ShelfPrime.powbin_odd _ _ _ _ he]
termination_by e

def fastPow (g e n:Nat):Nat := fastAcc g e n 1

theorem fastPow_correct (g e n:Nat)(hn:1<n) : fastPow g e n=g^e%n := by
  rw [fastPow,fastAcc_correct _ _ _ _ hn hn,Nat.one_mul]

def strongPrice (n a:Nat):Pair := ((((rd+(((rd+lit+cp .sub (.nat (n)) (.nat (1)))+lit+cp .shr (.nat ((n)-(1))) (.nat (1)))+rd))+call+powPrice (a) (((n)-(1))/2) (n))+(rd+lit+cp .sub (.nat (n)) (.nat (1))))+call+scalarCost (.nat (fastPow a ((n-1)/2) n)) (.nat ((n)-(1))))
theorem strongCompute (n a:Nat)(hn:1<n)(ha:a<n) :
  Computes program [(.nat (n)),(.nat (a))] body_strong (flag (witnessOK n a)) (strongPrice n a) := by
  rw [body_strong,strongPrice,fastPow_correct _ _ _ hn]
  have h_s2 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (a))]) (s:=⟨"strong","s2"⟩) (i:=1) rfl
  have h_s5 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (a))]) (s:=⟨"strong","s5"⟩) (i:=0) rfl
  have h_s6 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (a))]) (s:=⟨"strong","s6"⟩) (v:=(.nat (1)))
  have h_s4 := computes_prim (s:=⟨"strong","s4"⟩) (op:=.sub) h_s5 h_s6
  rw [sub_nat] at h_s4
  have h_s7 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (a))]) (s:=⟨"strong","s7"⟩) (v:=(.nat (1)))
  have h_s3 := computes_prim (s:=⟨"strong","s3"⟩) (op:=.shr) h_s4 h_s7
  rw [shr_nat,Nat.shiftRight_eq_div_pow,Nat.pow_one] at h_s3
  have h_s8 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (a))]) (s:=⟨"strong","s8"⟩) (i:=0) rfl
  have h_s1 := computes_call (s:=⟨"strong","s1"⟩) (f:=2) (obtains_cons h_s2 (obtains_cons h_s3 (obtains_one h_s8))) (d:=definition_pow) rfl rfl (powCompute (a) (((n)-(1))/2) (n) ha hn)
  have h_s10 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (a))]) (s:=⟨"strong","s10"⟩) (i:=0) rfl
  have h_s11 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (a))]) (s:=⟨"strong","s11"⟩) (v:=(.nat (1)))
  have h_s9 := computes_prim (s:=⟨"strong","s9"⟩) (op:=.sub) h_s10 h_s11
  rw [sub_nat] at h_s9
  have h_s0 := eqCall (s:=⟨"strong","s0"⟩) h_s1 h_s9
  exact h_s0

def gatePrice (n k e a F:Nat):Pair :=
  ((((lit+rd)+call+scalarCost (.nat (0)) (.nat (e)))+(((lit+rd)+call+scalarCost (.nat (0)) (.nat (k)))+((((rd+lit+cp .band (.nat (k)) (.nat (1)))+lit)+call+scalarCost (.nat ((k)%2)) (.nat (1)))+(((rd+rd)+call+scalarCost (.nat (k)) (.nat (F)))+(((rd+((rd+rd+cp .mul (.nat (k)) (.nat (F)))+lit+cp .add (.nat ((k)*(F))) (.nat (1))))+call+scalarCost (.nat (n)) (.nat (((k)*(F))+(1))))+(((lit+rd)+call+scalarCost (.nat (0)) (.nat (a)))+((rd+rd)+call+scalarCost (.nat (a)) (.nat (n)))+cp .band (flag (ltB (.nat (0)) (.nat (a)))) (flag (ltB (.nat (a)) (.nat (n)))))+cp .band (flag (eqB (.nat (n)) (.nat (((k)*(F))+(1))))) (flag ((ltB (.nat (0)) (.nat (a))) && (ltB (.nat (a)) (.nat (n))))))+cp .band (flag (ltB (.nat (k)) (.nat (F)))) (flag ((eqB (.nat (n)) (.nat (((k)*(F))+(1)))) && ((ltB (.nat (0)) (.nat (a))) && (ltB (.nat (a)) (.nat (n)))))))+cp .band (flag (eqB (.nat ((k)%2)) (.nat (1)))) (flag ((ltB (.nat (k)) (.nat (F))) && ((eqB (.nat (n)) (.nat (((k)*(F))+(1)))) && ((ltB (.nat (0)) (.nat (a))) && (ltB (.nat (a)) (.nat (n))))))))+cp .band (flag (ltB (.nat (0)) (.nat (k)))) (flag ((eqB (.nat ((k)%2)) (.nat (1))) && ((ltB (.nat (k)) (.nat (F))) && ((eqB (.nat (n)) (.nat (((k)*(F))+(1)))) && ((ltB (.nat (0)) (.nat (a))) && (ltB (.nat (a)) (.nat (n)))))))))+cp .band (flag (ltB (.nat (0)) (.nat (e)))) (flag ((ltB (.nat (0)) (.nat (k))) && ((eqB (.nat ((k)%2)) (.nat (1))) && ((ltB (.nat (k)) (.nat (F))) && ((eqB (.nat (n)) (.nat (((k)*(F))+(1)))) && ((ltB (.nat (0)) (.nat (a))) && (ltB (.nat (a)) (.nat (n))))))))))+lit+cp .compare (flag ((ltB (.nat (0)) (.nat (e))) && ((ltB (.nat (0)) (.nat (k))) && ((eqB (.nat ((k)%2)) (.nat (1))) && ((ltB (.nat (k)) (.nat (F))) && ((eqB (.nat (n)) (.nat (((k)*(F))+(1)))) && ((ltB (.nat (0)) (.nat (a))) && (ltB (.nat (a)) (.nat (n)))))))))) (.nat (1))) + (if gateOK n k e a F then ((rd+rd)+call+strongPrice (n) (a)) else lit)
theorem gateCompute (n k e a F:Nat) :
  Computes program [(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))] body_gate (flag (if gateOK n k e a F then witnessOK n a else false)) (gatePrice n k e a F) := by
  rw [body_gate,gatePrice]
  have h_s4 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s4"⟩) (v:=(.nat (0)))
  have h_s5 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s5"⟩) (i:=2) rfl
  have h_s3 := ltCall (s:=⟨"gate","s3"⟩) h_s4 h_s5
  have h_s8 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s8"⟩) (v:=(.nat (0)))
  have h_s9 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s9"⟩) (i:=1) rfl
  have h_s7 := ltCall (s:=⟨"gate","s7"⟩) h_s8 h_s9
  have h_s13 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s13"⟩) (i:=1) rfl
  have h_s14 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s14"⟩) (v:=(.nat (1)))
  have h_s12 := computes_prim (s:=⟨"gate","s12"⟩) (op:=.band) h_s13 h_s14
  rw [and_nat,Nat.and_one_is_mod] at h_s12
  have h_s15 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s15"⟩) (v:=(.nat (1)))
  have h_s11 := eqCall (s:=⟨"gate","s11"⟩) h_s12 h_s15
  have h_s18 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s18"⟩) (i:=1) rfl
  have h_s19 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s19"⟩) (i:=4) rfl
  have h_s17 := ltCall (s:=⟨"gate","s17"⟩) h_s18 h_s19
  have h_s22 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s22"⟩) (i:=0) rfl
  have h_s25 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s25"⟩) (i:=1) rfl
  have h_s26 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s26"⟩) (i:=4) rfl
  have h_s24 := computes_prim (s:=⟨"gate","s24"⟩) (op:=.mul) h_s25 h_s26
  rw [mul_nat] at h_s24
  have h_s27 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s27"⟩) (v:=(.nat (1)))
  have h_s23 := computes_prim (s:=⟨"gate","s23"⟩) (op:=.add) h_s24 h_s27
  rw [add_nat] at h_s23
  have h_s21 := eqCall (s:=⟨"gate","s21"⟩) h_s22 h_s23
  have h_s30 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s30"⟩) (v:=(.nat (0)))
  have h_s31 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s31"⟩) (i:=3) rfl
  have h_s29 := ltCall (s:=⟨"gate","s29"⟩) h_s30 h_s31
  have h_s33 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s33"⟩) (i:=3) rfl
  have h_s34 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s34"⟩) (i:=0) rfl
  have h_s32 := ltCall (s:=⟨"gate","s32"⟩) h_s33 h_s34
  have h_s28 := computes_prim (s:=⟨"gate","s28"⟩) (op:=.band) h_s29 h_s32
  rw [band_flag] at h_s28
  have h_s20 := computes_prim (s:=⟨"gate","s20"⟩) (op:=.band) h_s21 h_s28
  rw [band_flag] at h_s20
  have h_s16 := computes_prim (s:=⟨"gate","s16"⟩) (op:=.band) h_s17 h_s20
  rw [band_flag] at h_s16
  have h_s10 := computes_prim (s:=⟨"gate","s10"⟩) (op:=.band) h_s11 h_s16
  rw [band_flag] at h_s10
  have h_s6 := computes_prim (s:=⟨"gate","s6"⟩) (op:=.band) h_s7 h_s10
  rw [band_flag] at h_s6
  have h_s2 := computes_prim (s:=⟨"gate","s2"⟩) (op:=.band) h_s3 h_s6
  rw [band_flag] at h_s2
  have h_s35 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s35"⟩) (v:=(.nat (1)))
  have h_s1 := computes_prim (s:=⟨"gate","s1"⟩) (op:=.compare) h_s2 h_s35
  have hg : (ltB (.nat 0) (.nat e) && (ltB (.nat 0) (.nat k) &&
      (eqB (.nat (k%2)) (.nat 1) && (ltB (.nat k) (.nat F) &&
      (eqB (.nat n) (.nat (k*F+1)) && (ltB (.nat 0) (.nat a) && ltB (.nat a) (.nat n))))))) = gateOK n k e a F := rfl
  rw [hg] at h_s1
  cases h:gateOK n k e a F with
  | false =>
    simp only [Bool.false_eq_true,ite_false]
    have h_s39 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s39"⟩) (v:=(.nat (0)))
    exact computes_caseOf h_s1 (by simp [h,flag,primEvent,orderOf,order,analyse,findArm]) h_s39
  | true =>
    simp only [ite_true]
    have hh:=h
    simp [gateOK,Bool.and_eq_true] at hh
    have hpos:0<k*F:=Nat.mul_pos hh.2.1 (by omega)
    have hn:1<n:=by omega
    have ha:a<n:=hh.2.2.2.2.2.2
    have h_s37 := computes_loc (P:=program) (env:=[Value.empty,(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s37"⟩) (i:=1) rfl
    have h_s38 := computes_loc (P:=program) (env:=[Value.empty,(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a)),(.nat (F))]) (s:=⟨"gate","s38"⟩) (i:=4) rfl
    have h_s36 := computes_call (s:=⟨"gate","s36"⟩) (f:=8) (obtains_cons h_s37 (obtains_one h_s38)) (d:=definition_strong) rfl rfl (strongCompute (n) (a) hn ha)
    exact computes_caseOf h_s1 (by simp [h,flag,primEvent,orderOf,order,analyse,findArm]) h_s36

def verifyPrice (n k e a:Nat):Pair := ((rd+(rd+(rd+(rd+(lit+rd+cp .shl (.nat (1)) (.nat (e)))))))+call+gatePrice (n) (k) (e) (a) (2^(e)))
theorem verifyCompute (n k e a:Nat) :
  Computes program [(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a))] body_verify (flag (if gateOK n k e a (2^e) then witnessOK n a else false)) (verifyPrice n k e a) := by
  rw [body_verify,verifyPrice]
  have h_s1 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a))]) (s:=⟨"verify","s1"⟩) (i:=0) rfl
  have h_s2 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a))]) (s:=⟨"verify","s2"⟩) (i:=1) rfl
  have h_s3 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a))]) (s:=⟨"verify","s3"⟩) (i:=2) rfl
  have h_s4 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a))]) (s:=⟨"verify","s4"⟩) (i:=3) rfl
  have h_s6 := computes_lit (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a))]) (s:=⟨"verify","s6"⟩) (v:=(.nat (1)))
  have h_s7 := computes_loc (P:=program) (env:=[(.nat (n)),(.nat (k)),(.nat (e)),(.nat (a))]) (s:=⟨"verify","s7"⟩) (i:=2) rfl
  have h_s5 := computes_prim (s:=⟨"verify","s5"⟩) (op:=.shl) h_s6 h_s7
  rw [shl_nat,Nat.shiftLeft_eq,Nat.one_mul] at h_s5
  have h_s0 := computes_call (s:=⟨"verify","s0"⟩) (f:=9) (obtains_cons h_s1 (obtains_cons h_s2 (obtains_cons h_s3 (obtains_cons h_s4 (obtains_one h_s5))))) (d:=definition_gate) rfl rfl (gateCompute (n) (k) (e) (a) (2^(e)))
  exact h_s0

def checkPrice (n k e a:Nat):Pair := (((((rd+(lengthEvent (input n k e a)).1.price)+lit)+call+scalarCost (.nat (4)) (.nat (4)))+((((rd+lit+(getEvent (input n k e a) (.nat (0))).1.price)+(rd+lit+(getEvent (input n k e a) (.nat (0))).1.price))+call+scalarCost (.nat (n)) (.nat (n)))+((((rd+lit+(getEvent (input n k e a) (.nat (1))).1.price)+(rd+lit+(getEvent (input n k e a) (.nat (1))).1.price))+call+scalarCost (.nat (k)) (.nat (k)))+((((rd+lit+(getEvent (input n k e a) (.nat (2))).1.price)+(rd+lit+(getEvent (input n k e a) (.nat (2))).1.price))+call+scalarCost (.nat (e)) (.nat (e)))+(((rd+lit+(getEvent (input n k e a) (.nat (3))).1.price)+(rd+lit+(getEvent (input n k e a) (.nat (3))).1.price))+call+scalarCost (.nat (a)) (.nat (a)))+cp .band (flag (eqB (.nat (e)) (.nat (e)))) (flag (eqB (.nat (a)) (.nat (a)))))+cp .band (flag (eqB (.nat (k)) (.nat (k)))) (flag ((eqB (.nat (e)) (.nat (e))) && (eqB (.nat (a)) (.nat (a))))))+cp .band (flag (eqB (.nat (n)) (.nat (n)))) (flag ((eqB (.nat (k)) (.nat (k))) && ((eqB (.nat (e)) (.nat (e))) && (eqB (.nat (a)) (.nat (a)))))))+cp .band (flag (eqB (.nat (4)) (.nat (4)))) (flag ((eqB (.nat (n)) (.nat (n))) && ((eqB (.nat (k)) (.nat (k))) && ((eqB (.nat (e)) (.nat (e))) && (eqB (.nat (a)) (.nat (a))))))))+lit+cp .compare (flag ((eqB (.nat (4)) (.nat (4))) && ((eqB (.nat (n)) (.nat (n))) && ((eqB (.nat (k)) (.nat (k))) && ((eqB (.nat (e)) (.nat (e))) && (eqB (.nat (a)) (.nat (a)))))))) (.nat (1)))+(((rd+lit+(getEvent (input n k e a) (.nat (0))).1.price)+((rd+lit+(getEvent (input n k e a) (.nat (1))).1.price)+((rd+lit+(getEvent (input n k e a) (.nat (2))).1.price)+(rd+lit+(getEvent (input n k e a) (.nat (3))).1.price))))+call+verifyPrice (n) (k) (e) (a))
theorem checkCompute (n k e a:Nat) :
  Computes program [input n k e a] body_check (flag (if gateOK n k e a (2^e) then witnessOK n a else false)) (checkPrice n k e a) := by
  rw [body_check,checkPrice]
  have h_s5 := computes_loc (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s5"⟩) (i:=0) rfl
  have h_s4 := computes_len (s:=⟨"check","s4"⟩) h_s5
  have h_s6 := computes_lit (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s6"⟩) (v:=(.nat (4)))
  have h_s3 := eqCall (s:=⟨"check","s3"⟩) h_s4 h_s6
  have h_s10 := computes_loc (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s10"⟩) (i:=0) rfl
  have h_s11 := computes_lit (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s11"⟩) (v:=(.nat (0)))
  have h_s9 := computes_get (s:=⟨"check","s9"⟩) h_s10 h_s11
  have h_s13 := computes_loc (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s13"⟩) (i:=0) rfl
  have h_s14 := computes_lit (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s14"⟩) (v:=(.nat (0)))
  have h_s12 := computes_get (s:=⟨"check","s12"⟩) h_s13 h_s14
  have h_s8 := eqCall (s:=⟨"check","s8"⟩) h_s9 h_s12
  have h_s18 := computes_loc (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s18"⟩) (i:=0) rfl
  have h_s19 := computes_lit (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s19"⟩) (v:=(.nat (1)))
  have h_s17 := computes_get (s:=⟨"check","s17"⟩) h_s18 h_s19
  have h_s21 := computes_loc (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s21"⟩) (i:=0) rfl
  have h_s22 := computes_lit (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s22"⟩) (v:=(.nat (1)))
  have h_s20 := computes_get (s:=⟨"check","s20"⟩) h_s21 h_s22
  have h_s16 := eqCall (s:=⟨"check","s16"⟩) h_s17 h_s20
  have h_s26 := computes_loc (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s26"⟩) (i:=0) rfl
  have h_s27 := computes_lit (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s27"⟩) (v:=(.nat (2)))
  have h_s25 := computes_get (s:=⟨"check","s25"⟩) h_s26 h_s27
  have h_s29 := computes_loc (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s29"⟩) (i:=0) rfl
  have h_s30 := computes_lit (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s30"⟩) (v:=(.nat (2)))
  have h_s28 := computes_get (s:=⟨"check","s28"⟩) h_s29 h_s30
  have h_s24 := eqCall (s:=⟨"check","s24"⟩) h_s25 h_s28
  have h_s33 := computes_loc (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s33"⟩) (i:=0) rfl
  have h_s34 := computes_lit (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s34"⟩) (v:=(.nat (3)))
  have h_s32 := computes_get (s:=⟨"check","s32"⟩) h_s33 h_s34
  have h_s36 := computes_loc (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s36"⟩) (i:=0) rfl
  have h_s37 := computes_lit (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s37"⟩) (v:=(.nat (3)))
  have h_s35 := computes_get (s:=⟨"check","s35"⟩) h_s36 h_s37
  have h_s31 := eqCall (s:=⟨"check","s31"⟩) h_s32 h_s35
  have h_s23 := computes_prim (s:=⟨"check","s23"⟩) (op:=.band) h_s24 h_s31
  rw [band_flag] at h_s23
  have h_s15 := computes_prim (s:=⟨"check","s15"⟩) (op:=.band) h_s16 h_s23
  rw [band_flag] at h_s15
  have h_s7 := computes_prim (s:=⟨"check","s7"⟩) (op:=.band) h_s8 h_s15
  rw [band_flag] at h_s7
  have h_s2 := computes_prim (s:=⟨"check","s2"⟩) (op:=.band) h_s3 h_s7
  rw [band_flag] at h_s2
  have h_s38 := computes_lit (P:=program) (env:=[(input n k e a)]) (s:=⟨"check","s38"⟩) (v:=(.nat (1)))
  have h_s1 := computes_prim (s:=⟨"check","s1"⟩) (op:=.compare) h_s2 h_s38
  have h_s41 := computes_loc (P:=program) (env:=[Value.empty,(input n k e a)]) (s:=⟨"check","s41"⟩) (i:=1) rfl
  have h_s42 := computes_lit (P:=program) (env:=[Value.empty,(input n k e a)]) (s:=⟨"check","s42"⟩) (v:=(.nat (0)))
  have h_s40 := computes_get (s:=⟨"check","s40"⟩) h_s41 h_s42
  have h_s44 := computes_loc (P:=program) (env:=[Value.empty,(input n k e a)]) (s:=⟨"check","s44"⟩) (i:=1) rfl
  have h_s45 := computes_lit (P:=program) (env:=[Value.empty,(input n k e a)]) (s:=⟨"check","s45"⟩) (v:=(.nat (1)))
  have h_s43 := computes_get (s:=⟨"check","s43"⟩) h_s44 h_s45
  have h_s47 := computes_loc (P:=program) (env:=[Value.empty,(input n k e a)]) (s:=⟨"check","s47"⟩) (i:=1) rfl
  have h_s48 := computes_lit (P:=program) (env:=[Value.empty,(input n k e a)]) (s:=⟨"check","s48"⟩) (v:=(.nat (2)))
  have h_s46 := computes_get (s:=⟨"check","s46"⟩) h_s47 h_s48
  have h_s50 := computes_loc (P:=program) (env:=[Value.empty,(input n k e a)]) (s:=⟨"check","s50"⟩) (i:=1) rfl
  have h_s51 := computes_lit (P:=program) (env:=[Value.empty,(input n k e a)]) (s:=⟨"check","s51"⟩) (v:=(.nat (3)))
  have h_s49 := computes_get (s:=⟨"check","s49"⟩) h_s50 h_s51
  have h_s39 := computes_call (s:=⟨"check","s39"⟩) (f:=10) (obtains_cons h_s40 (obtains_cons h_s43 (obtains_cons h_s46 (obtains_one h_s49)))) (d:=definition_verify) rfl rfl (verifyCompute (n) (k) (e) (a))
  exact computes_caseOf h_s1 (by simp [input,eqB,flag,primEvent,orderOf,order,analyse,findArm,lengthEvent,getEvent]) h_s39

def malformedPrice (x:Value):Pair := (((((rd+(lengthEvent x).1.price)+lit)+call+scalarCost (size x) (.nat (4)))+((((rd+lit+(getEvent x (.nat (0))).1.price)+(rd+lit+(getEvent x (.nat (0))).1.price))+call+scalarCost (get x (0)) (get x (0)))+((((rd+lit+(getEvent x (.nat (1))).1.price)+(rd+lit+(getEvent x (.nat (1))).1.price))+call+scalarCost (get x (1)) (get x (1)))+((((rd+lit+(getEvent x (.nat (2))).1.price)+(rd+lit+(getEvent x (.nat (2))).1.price))+call+scalarCost (get x (2)) (get x (2)))+(((rd+lit+(getEvent x (.nat (3))).1.price)+(rd+lit+(getEvent x (.nat (3))).1.price))+call+scalarCost (get x (3)) (get x (3)))+cp .band (flag (eqB (get x (2)) (get x (2)))) (flag (eqB (get x (3)) (get x (3)))))+cp .band (flag (eqB (get x (1)) (get x (1)))) (flag ((eqB (get x (2)) (get x (2))) && (eqB (get x (3)) (get x (3))))))+cp .band (flag (eqB (get x (0)) (get x (0)))) (flag ((eqB (get x (1)) (get x (1))) && ((eqB (get x (2)) (get x (2))) && (eqB (get x (3)) (get x (3)))))))+cp .band (flag (eqB (size x) (.nat (4)))) (flag ((eqB (get x (0)) (get x (0))) && ((eqB (get x (1)) (get x (1))) && ((eqB (get x (2)) (get x (2))) && (eqB (get x (3)) (get x (3))))))))+lit+cp .compare (flag ((eqB (size x) (.nat (4))) && ((eqB (get x (0)) (get x (0))) && ((eqB (get x (1)) (get x (1))) && ((eqB (get x (2)) (get x (2))) && (eqB (get x (3)) (get x (3)))))))) (.nat (1)))+lit
theorem badShapeCompute (x:Value)(hs:shape x=false) :
  Computes program [x] body_check (.nat 0) (malformedPrice x) := by
  rw [body_check,malformedPrice]
  have h_s5 := computes_loc (P:=program) (env:=[x]) (s:=⟨"check","s5"⟩) (i:=0) rfl
  have h_s4 := computes_len (s:=⟨"check","s4"⟩) h_s5
  have h_s6 := computes_lit (P:=program) (env:=[x]) (s:=⟨"check","s6"⟩) (v:=(.nat (4)))
  have h_s3 := eqCall (s:=⟨"check","s3"⟩) h_s4 h_s6
  have h_s10 := computes_loc (P:=program) (env:=[x]) (s:=⟨"check","s10"⟩) (i:=0) rfl
  have h_s11 := computes_lit (P:=program) (env:=[x]) (s:=⟨"check","s11"⟩) (v:=(.nat (0)))
  have h_s9 := computes_get (s:=⟨"check","s9"⟩) h_s10 h_s11
  have h_s13 := computes_loc (P:=program) (env:=[x]) (s:=⟨"check","s13"⟩) (i:=0) rfl
  have h_s14 := computes_lit (P:=program) (env:=[x]) (s:=⟨"check","s14"⟩) (v:=(.nat (0)))
  have h_s12 := computes_get (s:=⟨"check","s12"⟩) h_s13 h_s14
  have h_s8 := eqCall (s:=⟨"check","s8"⟩) h_s9 h_s12
  have h_s18 := computes_loc (P:=program) (env:=[x]) (s:=⟨"check","s18"⟩) (i:=0) rfl
  have h_s19 := computes_lit (P:=program) (env:=[x]) (s:=⟨"check","s19"⟩) (v:=(.nat (1)))
  have h_s17 := computes_get (s:=⟨"check","s17"⟩) h_s18 h_s19
  have h_s21 := computes_loc (P:=program) (env:=[x]) (s:=⟨"check","s21"⟩) (i:=0) rfl
  have h_s22 := computes_lit (P:=program) (env:=[x]) (s:=⟨"check","s22"⟩) (v:=(.nat (1)))
  have h_s20 := computes_get (s:=⟨"check","s20"⟩) h_s21 h_s22
  have h_s16 := eqCall (s:=⟨"check","s16"⟩) h_s17 h_s20
  have h_s26 := computes_loc (P:=program) (env:=[x]) (s:=⟨"check","s26"⟩) (i:=0) rfl
  have h_s27 := computes_lit (P:=program) (env:=[x]) (s:=⟨"check","s27"⟩) (v:=(.nat (2)))
  have h_s25 := computes_get (s:=⟨"check","s25"⟩) h_s26 h_s27
  have h_s29 := computes_loc (P:=program) (env:=[x]) (s:=⟨"check","s29"⟩) (i:=0) rfl
  have h_s30 := computes_lit (P:=program) (env:=[x]) (s:=⟨"check","s30"⟩) (v:=(.nat (2)))
  have h_s28 := computes_get (s:=⟨"check","s28"⟩) h_s29 h_s30
  have h_s24 := eqCall (s:=⟨"check","s24"⟩) h_s25 h_s28
  have h_s33 := computes_loc (P:=program) (env:=[x]) (s:=⟨"check","s33"⟩) (i:=0) rfl
  have h_s34 := computes_lit (P:=program) (env:=[x]) (s:=⟨"check","s34"⟩) (v:=(.nat (3)))
  have h_s32 := computes_get (s:=⟨"check","s32"⟩) h_s33 h_s34
  have h_s36 := computes_loc (P:=program) (env:=[x]) (s:=⟨"check","s36"⟩) (i:=0) rfl
  have h_s37 := computes_lit (P:=program) (env:=[x]) (s:=⟨"check","s37"⟩) (v:=(.nat (3)))
  have h_s35 := computes_get (s:=⟨"check","s35"⟩) h_s36 h_s37
  have h_s31 := eqCall (s:=⟨"check","s31"⟩) h_s32 h_s35
  have h_s23 := computes_prim (s:=⟨"check","s23"⟩) (op:=.band) h_s24 h_s31
  rw [band_flag] at h_s23
  have h_s15 := computes_prim (s:=⟨"check","s15"⟩) (op:=.band) h_s16 h_s23
  rw [band_flag] at h_s15
  have h_s7 := computes_prim (s:=⟨"check","s7"⟩) (op:=.band) h_s8 h_s15
  rw [band_flag] at h_s7
  have h_s2 := computes_prim (s:=⟨"check","s2"⟩) (op:=.band) h_s3 h_s7
  rw [band_flag] at h_s2
  have h_s38 := computes_lit (P:=program) (env:=[x]) (s:=⟨"check","s38"⟩) (v:=(.nat (1)))
  have h_s1 := computes_prim (s:=⟨"check","s1"⟩) (op:=.compare) h_s2 h_s38
  have h_s52 := computes_lit (P:=program) (env:=[x]) (s:=⟨"check","s52"⟩) (v:=(.nat (0)))
  have hg : (eqB (lengthEvent x).2 (.nat 4) && (eqB (getEvent x (.nat 0)).2 (getEvent x (.nat 0)).2 &&
    (eqB (getEvent x (.nat 1)).2 (getEvent x (.nat 1)).2 && (eqB (getEvent x (.nat 2)).2 (getEvent x (.nat 2)).2 && eqB (getEvent x (.nat 3)).2 (getEvent x (.nat 3)).2)))) = shape x := rfl
  rw [hg] at h_s1
  exact computes_caseOf h_s1 (by simp [hs,flag,primEvent,orderOf,order,analyse,findArm]) h_s52


def certificatePrice (n k e a:Nat):Pair := entryQuote.price+checkPrice n k e a

theorem typedReturns (n k e a:Nat) :
  Returns program (input n k e a)
    (flag (if gateOK n k e a (2^e) then witnessOK n a else false)) (certificatePrice n k e a) :=
  program_returns_whole (d:=definition_check) rfl rfl (checkCompute n k e a)

theorem exactGoodPrice {n k e a:Nat}(h:Good n k e a) :
    Returns program (input n k e a) (.nat 1) (certificatePrice n k e a) := by
  have hp:=typedReturns n k e a
  have hb: (gateOK n k e a (2^e)&&witnessOK n a)=true := (good_bool _ _ _ _).2 h
  simp only [Bool.and_eq_true] at hb
  rw [hb.1,hb.2] at hp
  exact hp

def allowance : Value → Pair
  | .tuple [.nat n,.nat k,.nat e,.nat a] => certificatePrice n k e a
  | x => entryQuote.price + malformedPrice x

theorem bad_allowance (x:Value)(h:shape x=false) : allowance x=entryQuote.price+malformedPrice x := by
  unfold allowance
  split
  · rename_i _ n k e a
    have hs : shape (input n k e a)=true := (shape_iff _).2 ⟨n,k,e,a,rfl⟩
    simp_all [input]
  · rfl

theorem allowance_returns (x:Value) : ∃ v, Returns program x v (allowance x) := by
  cases hs:shape x with
  | false =>
    rw [bad_allowance x hs]
    exact ⟨.nat 0,program_returns_whole (d:=definition_check) rfl rfl (badShapeCompute x hs)⟩
  | true =>
    obtain ⟨n,k,e,a,rfl⟩:=(shape_iff x).1 hs
    exact ⟨_,typedReturns n k e a⟩

theorem allowance_unique {x v p} (hr:Returns program x v p) : p=allowance x := by
  obtain ⟨w,hw⟩:=allowance_returns x
  exact (Returns.unique hr hw).2

#print axioms fastPow_correct
#print axioms allowance_unique
#print axioms typedReturns
#print axioms exactGoodPrice
#print axioms badShapeCompute
#print axioms allowance_returns
end LoomE4.ProthShelf.Price
