import Drawer
namespace LoomE4.Drawer613
set_option maxHeartbeats 15000000
set_option linter.unusedSimpArgs false

theorem bit_width_meaning (x i:Nat) :
    (x>>>i)&&&1 = if x.testBit i then 1 else 0 := by
  rw [Nat.and_one_is_mod,Nat.shiftRight_eq_div_pow,Nat.testBit_eq_decide_div_mod_eq]
  split <;> rename_i h <;> simp_all <;> omega

theorem mask_bits_meaning (i j:Nat) :
    (2^i-1).testBit j = decide (j<i) :=
  Nat.testBit_two_pow_sub_one i j

def localFee := localQuote.price
def literalFee := literalQuote.price
def bitPrice (x i:Nat):Pair :=
    (localFee+localFee+(compareQuote x i).price)+
    (((localFee+localFee+(shrQuote x i).price)+literalFee+(andQuote (x>>>i) 1).price)+
      (caseQuote (.nat ((x>>>i)&&&1))).price)
def maskPrice (i:Nat):Pair :=
    (localFee+localFee+(compareQuote i i).price)+
    (((literalFee+localFee+(shlQuote 1 i).price)+literalFee+(subQuote (2^i) 1).price)+
      (caseQuote (.nat (2^i-1))).price)
def invalidPrice (a b:Value):Pair :=
    localFee+localFee+(primEvent .compare a b).1.price

theorem bitComputes (P:Program) (name:String) (x i:Nat) :
    Computes P [.nat x,.nat i] (body_bit name) (yes ((x>>>i)&&&1)) (bitPrice x i) := by
  unfold body_bit bitPrice localFee literalFee yes
  have h := computes_prim (P:=P) (env:=[.nat x,.nat i]) (s:=⟨name,"s1"⟩)
    (op:=.compare) (computes_loc (s:=⟨name,"s2"⟩) (i:=0) rfl) (computes_loc (s:=⟨name,"s3"⟩) (i:=1) rfl)
  change Computes P _ _ (orderOf x i) _ at h
  by_cases hl:x<i
  · simp only [orderOf,hl,ite_true,order] at h
    apply computes_caseOf h rfl
    apply computes_cas
    exact computes_prim (v:=.nat (x>>>i)) (w:=.nat 1) (computes_prim (v:=.nat x) (w:=.nat i) (computes_loc rfl) (computes_loc rfl)) computes_lit
  · by_cases he:x=i
    · subst i
      simp [orderOf,order] at h
      apply computes_caseOf h rfl
      apply computes_cas
      exact computes_prim (v:=.nat (x>>>x)) (w:=.nat 1) (computes_prim (v:=.nat x) (w:=.nat x) (computes_loc rfl) (computes_loc rfl)) computes_lit
    · simp only [orderOf,hl,he,ite_false,order] at h
      apply computes_caseOf h rfl
      apply computes_cas
      exact computes_prim (v:=.nat (x>>>i)) (w:=.nat 1) (computes_prim (v:=.nat x) (w:=.nat i) (computes_loc rfl) (computes_loc rfl)) computes_lit

theorem maskComputes (P:Program) (name:String) (i:Nat) :
    Computes P [.nat i] (body_mask name) (yes (2^i-1)) (maskPrice i) := by
  unfold body_mask maskPrice localFee literalFee yes
  have h := computes_prim (P:=P) (env:=[.nat i]) (s:=⟨name,"s1"⟩)
    (op:=.compare) (computes_loc (s:=⟨name,"s2"⟩) (i:=0) rfl) (computes_loc (s:=⟨name,"s3"⟩) (i:=0) rfl)
  change Computes P _ _ (orderOf i i) _ at h
  simp [orderOf,order] at h
  apply computes_caseOf h rfl
  apply computes_cas
  have sh := computes_prim (P:=P) (env:=[Value.tuple [],.nat i]) (s:=⟨name,"s6"⟩)
    (op:=.shl) (computes_lit (s:=⟨name,"s7"⟩) (v:=.nat 1)) (computes_loc (s:=⟨name,"s8"⟩) (i:=1) rfl)
  change Computes P _ _ (.nat (1<<<i)) _ at sh
  have hs:1<<<i=2^i:=by rw [Nat.shiftLeft_eq];simp
  rw [hs] at sh
  exact computes_prim sh computes_lit

theorem bitWrongComputes (P:Program) (name:String) (a b:Value)
    (hwrong:¬∃ x i:Nat,a=.nat x ∧ b=.nat i) :
    Computes P [a,b] (body_bit name) Value.none (invalidPrice a b) := by
  unfold body_bit invalidPrice localFee
  have h := computes_prim (P:=P) (env:=[a,b]) (s:=⟨name,"s1"⟩)
    (op:=.compare) (computes_loc (s:=⟨name,"s2"⟩) (i:=0) rfl) (computes_loc (s:=⟨name,"s3"⟩) (i:=1) rfl)
  have hw:(primEvent .compare a b).2=Value.none:=by
    cases a <;> cases b <;> try rfl
    exact False.elim (hwrong ⟨_,_,rfl,rfl⟩)
  rw [hw] at h
  exact computes_caseOf_outside h rfl

theorem maskWrongComputes (P:Program) (name:String) (a:Value)
    (hwrong:¬∃ i:Nat,a=.nat i) :
    Computes P [a] (body_mask name) Value.none (invalidPrice a a) := by
  unfold body_mask invalidPrice localFee
  have h := computes_prim (P:=P) (env:=[a]) (s:=⟨name,"s1"⟩)
    (op:=.compare) (computes_loc (s:=⟨name,"s2"⟩) (i:=0) rfl) (computes_loc (s:=⟨name,"s3"⟩) (i:=0) rfl)
  have hw:(primEvent .compare a a).2=Value.none:=by
    cases a <;> try rfl
    exact False.elim (hwrong ⟨_,rfl⟩)
  rw [hw] at h
  exact computes_caseOf_outside h rfl
#print axioms bit_width_meaning
#print axioms mask_bits_meaning
#print axioms bitComputes
#print axioms maskComputes
#print axioms bitWrongComputes
#print axioms maskWrongComputes
end LoomE4.Drawer613
