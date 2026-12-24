import NumericTariffs581
namespace LoomE4.Cost581.Numeric
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000
set_option linter.unusedSimpArgs false
open LoomE4.ShelfPrime (capped)
theorem prodBudget_succ (D j:Nat) : prodBudget D (j+1)=prodTurn D+prodBudget D j := by
  simp [prodBudget,scale_succ,Pair.add_assoc']
theorem prodBudget_end (D j:Nat) : prodEnd D≤prodBudget D j := by
  constructor <;> simp [prodBudget,scale,Pair.add_W,Pair.add_C]
theorem prod_bound_aux (D j lim acc q k:Nat) (hD:3≤D) (ha:acc≤lim) (hq:2≤q)
    (hlW:bits lim≤D) (hqW:bits q≤D) (hkW:bits k≤D)
    (hj:2^j≤acc) (hjD:j≤D) :
    Bounded prog [.nat lim,.nat acc,.nat q,.nat k] Generated.body_prod
      (.nat (capped lim acc q k)) (prodBudget D (D-j)) := by
  have haccW:bits acc≤D:=Nat.le_trans (bits_mono ha) hlW
  have h0W:bits 0≤D:=by change 1≤D;omega
  have h1W:bits 1≤D:=by change 1≤D;omega
  have hlim:lim<2^D := (lt_two_pow_iff_bits_le (by omega)).2 hlW
  have hjlt:j<D:=by
    by_cases h:j<D
    · exact h
    · have hh:=Nat.pow_le_pow_right (by decide : 0<2) (show D≤j by omega)
      omega
  have hc0:=cmp_bound D k 0 hkW h0W
  by_cases h0:k=0
  · subst k
    simp only [capped,Nat.pow_zero,Nat.mul_one,ha,ite_true]
    unfold Generated.body_prod
    refine Bounded.weaken (Bounded.caseOf (v:=(.case ⟨"truth",2⟩ 1 .empty)) (env':=[Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (0))]) (e':=(.loc ⟨"prod", "s28"⟩ 2)) (Bounded.caseOf (v:=(orderOf (0) (0))) (env':=[Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (0))]) (e':=(.lit ⟨"prod", "s6"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))) (Bounded.prim (v:=(.nat (0))) (w:=(.nat (0))) (Bounded.loc (v:=(.nat (0))) rfl) (Bounded.lit (v:=(.nat (0))))) (by simp [analyse, findArm, orderOf, Value.empty, order, truth] <;> rfl) (Bounded.lit (v:=(.case ⟨"truth",2⟩ 1 .empty)))) (by simp [analyse, findArm, orderOf, Value.empty, order, truth] <;> rfl) (Bounded.loc (v:=(.nat (acc))) rfl)) ?_
    constructor <;> simp only [prodBudget,prodEnd,R,scale,primEvent,Pair.add_W,Pair.add_C,Quote.price,localQuote,literalQuote,Quote.known] <;> have hw:=hc0.1 <;> have hc:=hc0.2 <;> simp only [Quote.price] at hw hc <;> omega
  have hknlt:¬k<0:=by omega
  have hmW:=mul_bits D acc q haccW hqW
  have hc2:=cmp2_bound D (acc*q) lim hmW hlW
  have hs:=sub_bound D k 1 hkW h1W
  have hk':bits (k-1)≤D:=Nat.le_trans (bits_mono (Nat.sub_le k 1)) hkW
  have hstep : 2^(j+1)≤acc*q:=by rw [Nat.pow_succ]; exact Nat.mul_le_mul hj hq
  have he : acc*q^k=acc*q*q^(k-1) := by
    conv => lhs; rw [show k=(k-1)+1 by omega,Nat.pow_succ]
    ac_rfl
  rw [show D-j=(D-(j+1))+1 by omega,prodBudget_succ]
  by_cases hcap:acc*q<lim
  · have heq:acc*q≠lim:=by omega
    have hRec:=prod_bound_aux D (j+1) lim (acc*q) q (k-1) hD (by omega) hq hlW hqW hk' hstep (by omega)
    rw [show capped lim acc q k = capped lim (acc*q) q (k-1) by simp [capped,he]]
    unfold Generated.body_prod
    refine Bounded.weaken (Bounded.caseOf (v:=(.case ⟨"truth",2⟩ 0 .empty)) (env':=[Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.letIn ⟨"prod", "s8"⟩ (.call ⟨"prod", "s9"⟩ 0 [(.loc ⟨"prod", "s10"⟩ 2), (.loc ⟨"prod", "s11"⟩ 3)]) (.caseOf ⟨"prod", "s12"⟩ (.caseOf ⟨"prod", "s13"⟩ (.prim ⟨"prod", "s14"⟩ .compare (.loc ⟨"prod", "s15"⟩ 0) (.loc ⟨"prod", "s16"⟩ 2)) ⟨"order", 3⟩ [(0, (.lit ⟨"prod", "s17"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prod", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"prod", "s19"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.call ⟨"prod", "s20"⟩ 3 [(.loc ⟨"prod", "s21"⟩ 3), (.loc ⟨"prod", "s22"⟩ 1), (.loc ⟨"prod", "s23"⟩ 5), (.prim ⟨"prod", "s24"⟩ .sub (.loc ⟨"prod", "s25"⟩ 6) (.lit ⟨"prod", "s26"⟩ (.nat 1)))])), (1, (.lit ⟨"prod", "s27"⟩ (.nat 0)))] none))) (Bounded.caseOf (v:=(orderOf (k) (0))) (env':=[Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.lit ⟨"prod", "s7"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))) (Bounded.prim (v:=(.nat (k))) (w:=(.nat (0))) (Bounded.loc (v:=(.nat (k))) rfl) (Bounded.lit (v:=(.nat (0))))) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.lit (v:=(.case ⟨"truth",2⟩ 0 .empty)))) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.letIn (v:=(.nat ((acc) * (q)))) (Bounded.call (vs:=[(.nat (acc)),(.nat (q))]) (d:=Generated.definition_mul) (e:=Generated.body_mul) (BoundedList.cons (v:=(.nat (acc))) (Bounded.loc (v:=(.nat (acc))) rfl) (BoundedList.cons (v:=(.nat (q))) (Bounded.loc (v:=(.nat (q))) rfl) BoundedList.nil)) rfl rfl (mul_bound D (acc) (q) (by omega) (by omega))) (Bounded.caseOf (v:=(.case ⟨"truth",2⟩ 0 .empty)) (env':=[Value.empty,(.nat ((acc) * (q))),Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.call ⟨"prod", "s20"⟩ 3 [(.loc ⟨"prod", "s21"⟩ 3), (.loc ⟨"prod", "s22"⟩ 1), (.loc ⟨"prod", "s23"⟩ 5), (.prim ⟨"prod", "s24"⟩ .sub (.loc ⟨"prod", "s25"⟩ 6) (.lit ⟨"prod", "s26"⟩ (.nat 1)))])) (Bounded.caseOf (v:=(orderOf ((acc) * (q)) (lim))) (env':=[Value.empty,(.nat ((acc) * (q))),Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.lit ⟨"prod", "s17"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))) (Bounded.prim (v:=(.nat ((acc) * (q)))) (w:=(.nat (lim))) (Bounded.loc (v:=(.nat ((acc) * (q)))) rfl) (Bounded.loc (v:=(.nat (lim))) rfl)) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.lit (v:=(.case ⟨"truth",2⟩ 0 .empty)))) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.call (vs:=[(.nat (lim)),(.nat ((acc) * (q))),(.nat (q)),(.nat ((k) - (1)))]) (d:=Generated.definition_prod) (e:=Generated.body_prod) (BoundedList.cons (v:=(.nat (lim))) (Bounded.loc (v:=(.nat (lim))) rfl) (BoundedList.cons (v:=(.nat ((acc) * (q)))) (Bounded.loc (v:=(.nat ((acc) * (q)))) rfl) (BoundedList.cons (v:=(.nat (q))) (Bounded.loc (v:=(.nat (q))) rfl) (BoundedList.cons (v:=(.nat ((k) - (1)))) (Bounded.prim (v:=(.nat (k))) (w:=(.nat (1))) (Bounded.loc (v:=(.nat (k))) rfl) (Bounded.lit (v:=(.nat (1))))) BoundedList.nil)))) rfl rfl hRec)))) ?_
    constructor <;> simp only [prodTurn,R,scale,primEvent,Pair.add_W,Pair.add_C,Quote.price,localQuote,literalQuote,callQuote,Quote.known] <;> have h0a:=hc0.1 <;> have h0b:=hc0.2 <;> have h1a:=hc2.1 <;> have h1b:=hc2.2 <;> have h2a:=hs.1 <;> have h2b:=hs.2 <;> simp only [Quote.price] at h0a h0b h1a h1b h2a h2b <;> omega
  · by_cases heq:acc*q=lim
    · have hRec:=prod_bound_aux D (j+1) lim (acc*q) q (k-1) hD (by omega) hq hlW hqW hk' hstep (by omega)
      rw [show capped lim acc q k = capped lim (acc*q) q (k-1) by simp [capped,he]]
      unfold Generated.body_prod
      refine Bounded.weaken (Bounded.caseOf (v:=(.case ⟨"truth",2⟩ 0 .empty)) (env':=[Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.letIn ⟨"prod", "s8"⟩ (.call ⟨"prod", "s9"⟩ 0 [(.loc ⟨"prod", "s10"⟩ 2), (.loc ⟨"prod", "s11"⟩ 3)]) (.caseOf ⟨"prod", "s12"⟩ (.caseOf ⟨"prod", "s13"⟩ (.prim ⟨"prod", "s14"⟩ .compare (.loc ⟨"prod", "s15"⟩ 0) (.loc ⟨"prod", "s16"⟩ 2)) ⟨"order", 3⟩ [(0, (.lit ⟨"prod", "s17"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prod", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"prod", "s19"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.call ⟨"prod", "s20"⟩ 3 [(.loc ⟨"prod", "s21"⟩ 3), (.loc ⟨"prod", "s22"⟩ 1), (.loc ⟨"prod", "s23"⟩ 5), (.prim ⟨"prod", "s24"⟩ .sub (.loc ⟨"prod", "s25"⟩ 6) (.lit ⟨"prod", "s26"⟩ (.nat 1)))])), (1, (.lit ⟨"prod", "s27"⟩ (.nat 0)))] none))) (Bounded.caseOf (v:=(orderOf (k) (0))) (env':=[Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.lit ⟨"prod", "s7"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))) (Bounded.prim (v:=(.nat (k))) (w:=(.nat (0))) (Bounded.loc (v:=(.nat (k))) rfl) (Bounded.lit (v:=(.nat (0))))) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.lit (v:=(.case ⟨"truth",2⟩ 0 .empty)))) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.letIn (v:=(.nat ((acc) * (q)))) (Bounded.call (vs:=[(.nat (acc)),(.nat (q))]) (d:=Generated.definition_mul) (e:=Generated.body_mul) (BoundedList.cons (v:=(.nat (acc))) (Bounded.loc (v:=(.nat (acc))) rfl) (BoundedList.cons (v:=(.nat (q))) (Bounded.loc (v:=(.nat (q))) rfl) BoundedList.nil)) rfl rfl (mul_bound D (acc) (q) (by omega) (by omega))) (Bounded.caseOf (v:=(.case ⟨"truth",2⟩ 0 .empty)) (env':=[Value.empty,(.nat ((acc) * (q))),Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.call ⟨"prod", "s20"⟩ 3 [(.loc ⟨"prod", "s21"⟩ 3), (.loc ⟨"prod", "s22"⟩ 1), (.loc ⟨"prod", "s23"⟩ 5), (.prim ⟨"prod", "s24"⟩ .sub (.loc ⟨"prod", "s25"⟩ 6) (.lit ⟨"prod", "s26"⟩ (.nat 1)))])) (Bounded.caseOf (v:=(orderOf ((acc) * (q)) (lim))) (env':=[Value.empty,(.nat ((acc) * (q))),Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.lit ⟨"prod", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))) (Bounded.prim (v:=(.nat ((acc) * (q)))) (w:=(.nat (lim))) (Bounded.loc (v:=(.nat ((acc) * (q)))) rfl) (Bounded.loc (v:=(.nat (lim))) rfl)) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.lit (v:=(.case ⟨"truth",2⟩ 0 .empty)))) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.call (vs:=[(.nat (lim)),(.nat ((acc) * (q))),(.nat (q)),(.nat ((k) - (1)))]) (d:=Generated.definition_prod) (e:=Generated.body_prod) (BoundedList.cons (v:=(.nat (lim))) (Bounded.loc (v:=(.nat (lim))) rfl) (BoundedList.cons (v:=(.nat ((acc) * (q)))) (Bounded.loc (v:=(.nat ((acc) * (q)))) rfl) (BoundedList.cons (v:=(.nat (q))) (Bounded.loc (v:=(.nat (q))) rfl) (BoundedList.cons (v:=(.nat ((k) - (1)))) (Bounded.prim (v:=(.nat (k))) (w:=(.nat (1))) (Bounded.loc (v:=(.nat (k))) rfl) (Bounded.lit (v:=(.nat (1))))) BoundedList.nil)))) rfl rfl hRec)))) ?_
      constructor <;> simp only [prodTurn,R,scale,primEvent,Pair.add_W,Pair.add_C,Quote.price,localQuote,literalQuote,callQuote,Quote.known] <;> have h0a:=hc0.1 <;> have h0b:=hc0.2 <;> have h1a:=hc2.1 <;> have h1b:=hc2.2 <;> have h2a:=hs.1 <;> have h2b:=hs.2 <;> simp only [Quote.price] at h0a h0b h1a h1b h2a h2b <;> omega
    · have hp:=Nat.le_mul_of_pos_right (acc*q) (Nat.pow_pos (n:=k-1) (show 0<q by omega))
      have hncap : ¬acc*q^k≤lim := by rw [he]; omega
      simp only [capped,hncap,ite_false]
      unfold Generated.body_prod
      refine Bounded.weaken (Bounded.caseOf (v:=(.case ⟨"truth",2⟩ 0 .empty)) (env':=[Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.letIn ⟨"prod", "s8"⟩ (.call ⟨"prod", "s9"⟩ 0 [(.loc ⟨"prod", "s10"⟩ 2), (.loc ⟨"prod", "s11"⟩ 3)]) (.caseOf ⟨"prod", "s12"⟩ (.caseOf ⟨"prod", "s13"⟩ (.prim ⟨"prod", "s14"⟩ .compare (.loc ⟨"prod", "s15"⟩ 0) (.loc ⟨"prod", "s16"⟩ 2)) ⟨"order", 3⟩ [(0, (.lit ⟨"prod", "s17"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prod", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"prod", "s19"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.call ⟨"prod", "s20"⟩ 3 [(.loc ⟨"prod", "s21"⟩ 3), (.loc ⟨"prod", "s22"⟩ 1), (.loc ⟨"prod", "s23"⟩ 5), (.prim ⟨"prod", "s24"⟩ .sub (.loc ⟨"prod", "s25"⟩ 6) (.lit ⟨"prod", "s26"⟩ (.nat 1)))])), (1, (.lit ⟨"prod", "s27"⟩ (.nat 0)))] none))) (Bounded.caseOf (v:=(orderOf (k) (0))) (env':=[Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.lit ⟨"prod", "s7"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))) (Bounded.prim (v:=(.nat (k))) (w:=(.nat (0))) (Bounded.loc (v:=(.nat (k))) rfl) (Bounded.lit (v:=(.nat (0))))) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.lit (v:=(.case ⟨"truth",2⟩ 0 .empty)))) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.letIn (v:=(.nat ((acc) * (q)))) (Bounded.call (vs:=[(.nat (acc)),(.nat (q))]) (d:=Generated.definition_mul) (e:=Generated.body_mul) (BoundedList.cons (v:=(.nat (acc))) (Bounded.loc (v:=(.nat (acc))) rfl) (BoundedList.cons (v:=(.nat (q))) (Bounded.loc (v:=(.nat (q))) rfl) BoundedList.nil)) rfl rfl (mul_bound D (acc) (q) (by omega) (by omega))) (Bounded.caseOf (v:=(.case ⟨"truth",2⟩ 1 .empty)) (env':=[Value.empty,(.nat ((acc) * (q))),Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.lit ⟨"prod", "s27"⟩ (.nat 0))) (Bounded.caseOf (v:=(orderOf ((acc) * (q)) (lim))) (env':=[Value.empty,(.nat ((acc) * (q))),Value.empty,(.nat (lim)),(.nat (acc)),(.nat (q)),(.nat (k))]) (e':=(.lit ⟨"prod", "s19"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))) (Bounded.prim (v:=(.nat ((acc) * (q)))) (w:=(.nat (lim))) (Bounded.loc (v:=(.nat ((acc) * (q)))) rfl) (Bounded.loc (v:=(.nat (lim))) rfl)) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.lit (v:=(.case ⟨"truth",2⟩ 1 .empty)))) (by simp [analyse, findArm, orderOf, Value.empty, order, truth, h0,hknlt,hcap,heq] <;> rfl) (Bounded.lit (v:=(.nat (0))))))) ?_
      constructor <;> simp only [prodTurn,R,scale,primEvent,Pair.add_W,Pair.add_C,Quote.price,localQuote,literalQuote,callQuote,Quote.known] <;> have h0a:=hc0.1 <;> have h0b:=hc0.2 <;> have h1a:=hc2.1 <;> have h1b:=hc2.2 <;> have h2a:=hs.1 <;> have h2b:=hs.2 <;> simp only [Quote.price] at h0a h0b h1a h1b h2a h2b <;> omega
termination_by D-j
theorem prod_bound (D lim acc q k:Nat) (hD:3≤D) (ha:1≤acc) (hlim:acc≤lim) (hq:2≤q)
    (hlW:bits lim≤D) (hqW:bits q≤D) (hkW:bits k≤D) :
    Bounded prog [.nat lim,.nat acc,.nat q,.nat k] Generated.body_prod
      (.nat (capped lim acc q k)) (Q D) := by
  simpa [Q] using prod_bound_aux D 0 lim acc q k hD hlim hq hlW hqW hkW ha (Nat.zero_le D)
#print axioms prod_bound_aux
#print axioms prod_bound
end LoomE4.Cost581.Numeric
