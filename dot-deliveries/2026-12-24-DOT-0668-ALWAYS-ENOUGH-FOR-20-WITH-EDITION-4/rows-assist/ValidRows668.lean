import SymRows668
namespace LoomE4.Ramsey668
open Tariff668 ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 40000000

def validArgs668 (rows:List Nat)(n i:Nat):List Value:=[rowV rows,.nat n,.nat i]
def validRange668 (rows:List Nat)(n i:Nat):Pair:=
  ⟨6,0⟩+rowPrice668 i+(shlQuote 1 n).price+
    eqPrice (rowAt668 rows i) (1<<<n)+(compareQuote (flag668 (rowAt668 rows i<1<<<n)) 1).price
def validDiag668 (rows:List Nat)(i:Nat):Pair:=
  let a:=(rowAt668 rows i>>>i)&&&1
  bitRead668 (rowAt668 rows i) i i+⟨3,0⟩+eqPrice a 0+(compareQuote (flag668 (a=0)) 1).price
def validSym668 (v:Nat):Pair:=⟨6,0⟩+(compareQuote v 1).price
def validRec668 (i:Nat):Pair:=⟨5,0⟩+(addQuote i 1).price

theorem valid_base668 (rows:List Nat)(n i:Nat)(h:¬i<n):
 Call program 5 (validArgs668 rows n i) (.nat 1) (simPre668 n i+⟨1,0⟩):=by
  refine ⟨validRowsDef,validRowsBody,rfl,rfl,eval_sound base_ok _ 256 _ _ _ ?_⟩
  simp [validRowsBody,validArgs668,eval,args,baseOracle,simPre668,testPrice668,flag668,primEvent,analyse,findArm,orderOf,order,h]
  apply Pair.ext' <;> simp [localQuote,literalQuote,callQuote,Quote.known,Quote.price] <;> omega

theorem valid_range_no668 (rows:List Nat)(n i:Nat)(hi:i<rows.length)(hni:i<n)
 (h:¬rowAt668 rows i<1<<<n):
 Call program 5 (validArgs668 rows n i) (.nat 0) (simPre668 n i+validRange668 rows n i+⟨1,0⟩):=by
  simp at h
  refine ⟨validRowsDef,validRowsBody,rfl,rfl,eval_sound base_ok _ 256 _ _ _ ?_⟩
  simp [validRowsBody,validArgs668,eval,args,baseOracle,simPre668,testPrice668,validRange668,flag668,primEvent,analyse,findArm,orderOf,order,hni,row_get668 rows i hi,h]
  apply Pair.ext' <;> simp [localQuote,literalQuote,callQuote,Quote.known,Quote.price,rowPrice668] <;> omega

theorem valid_diag_no668 (rows:List Nat)(n i:Nat)(hi:i<rows.length)(hni:i<n)
 (hr:rowAt668 rows i<1<<<n)(h:(rowAt668 rows i>>>i)&&&1≠0):
 Call program 5 (validArgs668 rows n i) (.nat 0) (simPre668 n i+validRange668 rows n i+validDiag668 rows i+⟨1,0⟩):=by
  simp at hr h
  refine ⟨validRowsDef,validRowsBody,rfl,rfl,eval_sound base_ok _ 256 _ _ _ ?_⟩
  simp [validRowsBody,validArgs668,eval,args,baseOracle,simPre668,testPrice668,validRange668,validDiag668,bitRead668,flag668,primEvent,analyse,findArm,orderOf,order,hni,row_get668 rows i hi,hr,h]
  apply Pair.ext' <;> simp [localQuote,literalQuote,callQuote,Quote.known,Quote.price,rowPrice668] <;> omega

theorem valid_sym_no668 (rows:List Nat)(n i:Nat)(hi:i<rows.length)(hni:i<n)
 (hr:rowAt668 rows i<1<<<n)(hd:(rowAt668 rows i>>>i)&&&1=0)
 (v:Nat)(p:Pair)(h:v≠1)(sym:Call program 4 (symArgs668 rows n i 0) (.nat v) p):
 Call program 5 (validArgs668 rows n i) (.nat 0) (simPre668 n i+validRange668 rows n i+validDiag668 rows i+validSym668 v+p+⟨1,0⟩):=by
  classical
  simp at hr hd
  refine ⟨validRowsDef,validRowsBody,rfl,rfl,eval_sound (extend_ok668 base_ok sym) _ 256 _ _ _ ?_⟩
  by_cases hh:v<1
  · simp [validRowsBody,validArgs668,symArgs668,eval,args,baseOracle,extend668,simPre668,testPrice668,validRange668,validDiag668,validSym668,bitRead668,flag668,primEvent,analyse,findArm,orderOf,order,hni,row_get668 rows i hi,hr,hd,h,hh]
    apply Pair.ext' <;> simp [localQuote,literalQuote,callQuote,Quote.known,Quote.price,rowPrice668] <;> omega
  · simp [validRowsBody,validArgs668,symArgs668,eval,args,baseOracle,extend668,simPre668,testPrice668,validRange668,validDiag668,validSym668,bitRead668,flag668,primEvent,analyse,findArm,orderOf,order,hni,row_get668 rows i hi,hr,hd,h,hh]
    apply Pair.ext' <;> simp [localQuote,literalQuote,callQuote,Quote.known,Quote.price,rowPrice668] <;> omega

theorem valid_yes_step668 (rows:List Nat)(n i:Nat)(hi:i<rows.length)(hni:i<n)
 (hr:rowAt668 rows i<1<<<n)(hd:(rowAt668 rows i>>>i)&&&1=0)
 (v:Nat)(p q:Pair)(sym:Call program 4 (symArgs668 rows n i 0) (.nat 1) p)
 (rec:Call program 5 (validArgs668 rows n (i+1)) (.nat v) q):
 Call program 5 (validArgs668 rows n i) (.nat v) (simPre668 n i+validRange668 rows n i+validDiag668 rows i+validSym668 1+p+validRec668 i+q):=by
  classical
  simp at hr hd
  refine ⟨validRowsDef,validRowsBody,rfl,rfl,eval_sound (extend_ok668 (extend_ok668 base_ok sym) rec) _ 256 _ _ _ ?_⟩
  simp [validRowsBody,validArgs668,symArgs668,eval,args,baseOracle,extend668,simPre668,testPrice668,validRange668,validDiag668,validSym668,validRec668,bitRead668,flag668,primEvent,analyse,findArm,orderOf,order,hni,row_get668 rows i hi,hr,hd]
  apply Pair.ext' <;> simp [localQuote,literalQuote,callQuote,Quote.known,Quote.price,rowPrice668] <;> omega

theorem valid_local_cap668 (rows:List Nat)(B n i v:Nat)(hlen:rows.length=n)
 (hwidth:∀ r∈rows,bits r≤B)(hn:n+1≤B)(hB:3≤B)(hi:i<n)(hv:v≤1):
 simPre668 n i+validRange668 rows n i+validDiag668 rows i+validSym668 v+validRec668 i≤validBill B n:=by
  have h1:1≤B:=by omega
  have hb:=Nat.le_trans (bits_succ668 n) hn
  have hbi:=Nat.le_trans (bits_mono (by omega:i≤n)) hb
  have hbinc:=Nat.le_trans (bits_mono (by omega:i+1≤n)) hb
  have hb1:bits 1≤B:=by simpa [show bits 1=1 by decide] using h1
  have hb0:bits 0≤B:=by simpa [bits_zero] using h1
  have hri:=row_width668 (by omega:i<rows.length) hwidth
  have hl:=eq_cap hbi hb
  have hlc:=compare_cap (flag_bits668 h1 (i<n)) hb1
  have hsh:=shift1_cap (n:=n) (Nat.le_refl n)
  have hshB:bits (1<<<n)≤B:=by rw [shl_width];simp [show bits 1=1 by decide];omega
  have hr:=eq_cap hri hshB
  have hrc:=compare_cap (flag_bits668 h1 (rowAt668 rows i<1<<<n)) hb1
  have hbit:=bit_cap h1 hri (show i≤n by omega)
  have hd:=eq_cap (bitval_width668 h1 : bits ((rowAt668 rows i>>>i)&&&1)≤B) hb0
  have hdc:=compare_cap (flag_bits668 h1 (((rowAt668 rows i>>>i)&&&1)=0)) hb1
  have hvb:=Nat.le_trans (bits_mono hv) hb1
  have hsc:=compare_cap hvb hb1
  have hg:=rowPrice_cap668 hbi h1
  have hadd:=add_cap hbi hb1 (show bits (i+1)≤B+1 by omega)
  simp [simPre668,testPrice668,validRange668,validDiag668,validSym668,validRec668,bitRead668,validBill,scale668,flag668,Pair.le_def] at *
  omega

theorem valid_base_cap668 (B n i:Nat)(hn:n+1≤B)(hB:3≤B)(hi:i≤n):
 simPre668 n i+⟨1,0⟩≤validBill B n:=by
  have h1:1≤B:=by omega
  have hb:=Nat.le_trans (bits_succ668 n) hn
  have hbi:=Nat.le_trans (bits_mono hi) hb
  have hb1:bits 1≤B:=by simpa [show bits 1=1 by decide] using h1
  have hl:=eq_cap hbi hb
  have hlc:=compare_cap (flag_bits668 h1 (i<n)) hb1
  simp [simPre668,testPrice668,validBill,scale668,flag668,Pair.le_def] at *
  omega

def validFrom668 (B n i:Nat):Pair :=
 scale668 (n-i+1) (validBill B n)+scale668 ((n-i)*(n+1)) (symBill B n)
theorem valid_budget_from668 (rows:List Nat)(n B i:Nat)(hlen:rows.length=n)
 (hwidth:∀ r∈rows,bits r≤B)(hn:n+1≤B)(hB:3≤B)(hi:i≤n):
 ∃ v p, Call program 5 (validArgs668 rows n i) (.nat v) p ∧ v≤1 ∧
   (v=1→∀ j, i≤j→j<n→rowAt668 rows j<2^n) ∧ p≤validFrom668 B n i:=by
  by_cases hlt:i<n
  · have hm:n-i=n-(i+1)+1:=by omega
    have hri:i<rows.length:=by omega
    have hloc0:=valid_local_cap668 rows B n i 0 hlen hwidth hn hB hlt (by omega)
    have hrecW:1≤(validRec668 i).W:=by simp [validRec668];omega
    by_cases hr:rowAt668 rows i<1<<<n
    · by_cases hd:(rowAt668 rows i>>>i)&&&1=0
      · obtain ⟨v,p,hsym,hv,hp⟩:=sym_budget_from668 rows n B i 0 hlen hwidth hn hB hlt (by omega)
        have hl:=valid_local_cap668 rows B n i v hlen hwidth hn hB hlt hv
        by_cases heq:v=1
        · subst v
          obtain ⟨u,q,ht,hu,htw,hq⟩:=valid_budget_from668 rows n B (i+1) hlen hwidth hn hB (by omega)
          refine ⟨u,_,valid_yes_step668 rows n i hri hlt hr hd u p q hsym ht,hu,?_,?_⟩
          · intro hu j hj hjn
            by_cases he:j=i
            · subst j;simpa [Nat.shiftLeft_eq] using hr
            · exact htw hu j (by omega) hjn
          · simp only [validFrom668,scale668,Pair.le_def,Pair.add_W,Pair.add_C,Nat.sub_zero] at hp hq hl ⊢
            rw [hm]
            simp only [Nat.add_mul,Nat.one_mul,Nat.mul_add,Nat.mul_one] at *
            omega
        · refine ⟨0,_,valid_sym_no668 rows n i hri hlt hr hd v p heq hsym,by omega,by simp,?_⟩
          simp only [validFrom668,scale668,Pair.le_def,Pair.add_W,Pair.add_C,Nat.sub_zero] at hp hl ⊢
          rw [hm]
          simp only [Nat.add_mul,Nat.one_mul,Nat.mul_add,Nat.mul_one] at *
          omega
      · refine ⟨0,_,valid_diag_no668 rows n i hri hlt hr hd,by omega,by simp,?_⟩
        simp only [validFrom668,scale668,Pair.le_def,Pair.add_W,Pair.add_C,Nat.add_mul,Nat.one_mul] at hloc0 ⊢
        omega
    · refine ⟨0,_,valid_range_no668 rows n i hri hlt hr,by omega,by simp,?_⟩
      simp only [validFrom668,scale668,Pair.le_def,Pair.add_W,Pair.add_C,Nat.add_mul,Nat.one_mul] at hloc0 ⊢
      omega
  · have he:i=n:=by omega
    subst i
    refine ⟨1,_,valid_base668 rows n n (by omega),by omega,?_,?_⟩
    · intro _ j hj hlt;omega
    · simpa [validFrom668,scale668,Pair.le_def] using valid_base_cap668 B n n hn hB (by omega)
termination_by n-i
decreasing_by all_goals omega

theorem validRows_budget (rows:List Nat)(n B:Nat)(hlen:rows.length=n)
 (hwidth:∀ r∈rows,bits r≤B)(hn:n+1≤B)(hB:3≤B):
 ∃ v p, Call program 5 [rowV rows,.nat n,.nat 0] (.nat v) p ∧ v≤1 ∧
    (v=1→∀ r∈rows,r<2^n) ∧ p≤validTotal B n:=by
  obtain ⟨v,p,h,hv,hr,hp⟩:=valid_budget_from668 rows n B 0 hlen hwidth hn hB (by omega)
  refine ⟨v,p,h,hv,?_,by simpa [validFrom668,validTotal] using hp⟩
  intro hv r hm
  obtain ⟨j,hj,he⟩:=List.getElem_of_mem hm
  have ht:=hr hv j (by omega) (by omega)
  simpa [rowAt668,List.getElem?_eq_getElem hj,he] using ht
#print axioms validRows_budget
end LoomE4.Ramsey668
