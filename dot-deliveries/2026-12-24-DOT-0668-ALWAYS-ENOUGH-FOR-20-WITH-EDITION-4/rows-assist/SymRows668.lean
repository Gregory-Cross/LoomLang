import Budget20
namespace LoomE4.Ramsey668
open Tariff668 ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def rowAt668 (rows:List Nat)(i:Nat):Nat:=rows[i]?.getD 0
def rowPrice668 (i:Nat):Pair:=(Quote.known .getInside (2+bits i) 0).price
theorem row_get668 (rows:List Nat)(i:Nat)(hi:i<rows.length):
    getEvent (rowV rows) (.nat i)=(.known .getInside (2+bits i) 0,.nat (rowAt668 rows i)) :=by
  simp [rowV,rowAt668,getEvent,List.getElem?_eq_getElem hi,List.getElem?_eq_getElem (show i<(rows.map Value.nat).length by simpa using hi)]
theorem row_width668 {rows:List Nat}{i B:Nat}(hi:i<rows.length)
   (h:∀ r∈rows,bits r≤B):bits (rowAt668 rows i)≤B:=by
  simpa [rowAt668,List.getElem?_eq_getElem hi] using h rows[i] (List.getElem_mem hi)
theorem bits_succ668 (n:Nat):bits n≤n+1:=by
  unfold bits
  split
  · omega
  · have h:=Nat.log2_le_self n;omega
theorem flag_bits668 {B:Nat}(hB:1≤B)(p:Prop)[Decidable p]:
    bits (if p then 1 else 0)≤B:=by
  split <;> simpa [show bits 1=1 by decide,bits_zero] using hB
theorem bitval_width668 {B x i:Nat}(hB:1≤B):
    bits ((x>>>i)&&&1)≤B:=by
  have h:bits ((x>>>i)&&&1)≤min (bits (x>>>i)) (bits 1):=(and_range (x>>>i) 1).2
  have ho:bits 1=1:=by decide
  omega
theorem rowPrice_cap668 {B i:Nat}(hi:bits i≤B)(hB:1≤B):rowPrice668 i≤qGet B:=by
  simp [rowPrice668,qGet,Quote.known,Quote.price,Pair.le_def];omega

-- Extend the exact oracle at exactly one actual callee and argument list.
noncomputable def extend668 (o:Oracle)(f:Nat)(as:List Value)(v:Value)(p:Pair):Oracle := by
  classical
  exact fun g xs=>if g=f then if xs=as then some (v,p) else none else o g xs
theorem extend_ok668 {o:Oracle}{f:Nat}{as:List Value}{v:Value}{p:Pair}
    (ho:OracleOK program o)(hc:Call program f as v p):
    OracleOK program (extend668 o f as v p):=by
  intro g xs u q h
  unfold extend668 at h
  split at h
  · rename_i hf
    split at h
    · rename_i ha
      subst g; subst xs; cases h;exact hc
    · cases h
  · exact ho _ _ _ _ h

def symArgs668 (rows:List Nat)(n i j:Nat):List Value:=[rowV rows,.nat n,.nat i,.nat j]
def flag668 (p:Prop)[Decidable p]:Nat:=if p then 1 else 0
def testPrice668 (a b:Nat)(v:Nat):Pair:=⟨4,0⟩+eqPrice a b+(compareQuote v 1).price
def bitRead668 (r i j:Nat):Pair:=⟨4,0⟩+rowPrice668 i+bitPrice r j
def simPre668 (n j:Nat):Pair:=testPrice668 j n (flag668 (j<n))
def simCheck668 (rows:List Nat)(i j:Nat):Pair:=
  let a:=(rowAt668 rows i>>>j)&&&1
  let b:=(rowAt668 rows j>>>i)&&&1
  bitRead668 (rowAt668 rows i) i j+bitRead668 (rowAt668 rows j) j i+⟨2,0⟩+
    eqPrice a b+(compareQuote (flag668 (a=b)) 1).price
def simRec668 (j:Nat):Pair:=⟨6,0⟩+(addQuote j 1).price

theorem sym_base668 (rows:List Nat)(n i j:Nat)(h:¬j<n):
 Call program 4 (symArgs668 rows n i j) (.nat 1) (simPre668 n j+⟨1,0⟩):=by
  refine ⟨symDef,symBody,rfl,rfl,eval_sound base_ok _ 256 _ _ _ ?_⟩
  simp [symBody,symArgs668,eval,args,baseOracle,simPre668,testPrice668,flag668,primEvent,analyse,findArm,orderOf,order,h]
  apply Pair.ext' <;> simp [localQuote,literalQuote,callQuote,Quote.known,Quote.price] <;> omega

theorem sym_no668 (rows:List Nat)(n i j:Nat)(hi:i<rows.length)(hj:j<rows.length)(hjn:j<n)
 (h:((rowAt668 rows i>>>j)&&&1)≠((rowAt668 rows j>>>i)&&&1)):
 Call program 4 (symArgs668 rows n i j) (.nat 0) (simPre668 n j+simCheck668 rows i j+⟨1,0⟩):=by
  simp at h
  refine ⟨symDef,symBody,rfl,rfl,eval_sound base_ok _ 256 _ _ _ ?_⟩
  simp [symBody,symArgs668,eval,args,baseOracle,simPre668,simCheck668,testPrice668,bitRead668,flag668,primEvent,analyse,findArm,orderOf,order,hjn,row_get668 rows i hi,row_get668 rows j hj,h]
  apply Pair.ext' <;> simp [localQuote,literalQuote,callQuote,Quote.known,Quote.price,rowPrice668] <;> omega

theorem sym_yes_step668 (rows:List Nat)(n i j:Nat)(hi:i<rows.length)(hj:j<rows.length)(hjn:j<n)
 (h:((rowAt668 rows i>>>j)&&&1)=((rowAt668 rows j>>>i)&&&1))
 (v:Nat)(p:Pair)(rec:Call program 4 (symArgs668 rows n i (j+1)) (.nat v) p):
 Call program 4 (symArgs668 rows n i j) (.nat v) (simPre668 n j+simCheck668 rows i j+simRec668 j+p):=by
  classical
  simp at h
  refine ⟨symDef,symBody,rfl,rfl,eval_sound (extend_ok668 base_ok rec) _ 256 _ _ _ ?_⟩
  simp [symBody,symArgs668,eval,args,baseOracle,extend668,simPre668,simCheck668,simRec668,testPrice668,bitRead668,flag668,primEvent,analyse,findArm,orderOf,order,hjn,row_get668 rows i hi,row_get668 rows j hj,h]
  apply Pair.ext' <;> simp [localQuote,literalQuote,callQuote,Quote.known,Quote.price,rowPrice668] <;> omega

theorem sym_local_cap668 (rows:List Nat)(B n i j:Nat)(hlen:rows.length=n)
  (hwidth:∀ r∈rows,bits r≤B)(hn:n+1≤B)(hB:3≤B)(hi:i<n)(hj:j<n):
  simPre668 n j+simCheck668 rows i j+simRec668 j≤symBill B n := by
  have h1:1≤B:=by omega
  have hb:=Nat.le_trans (bits_succ668 n) hn
  have hbi:=Nat.le_trans (bits_mono (by omega:i≤n)) hb
  have hbj:=Nat.le_trans (bits_mono (by omega:j≤n)) hb
  have hbinc:=Nat.le_trans (bits_mono (by omega:j+1≤n)) hb
  have hb1:bits 1≤B:=by simpa [show bits 1=1 by decide] using h1
  have hri:=row_width668 (by omega:i<rows.length) hwidth
  have hrj:=row_width668 (by omega:j<rows.length) hwidth
  have hl:=eq_cap hbj hb
  have hlc:=compare_cap (flag_bits668 h1 (j<n)) hb1
  have hbi0:=bit_cap h1 hri (show j≤n by omega)
  have hbj0:=bit_cap h1 hrj (show i≤n by omega)
  have he:=eq_cap (bitval_width668 h1 : bits ((rowAt668 rows i>>>j)&&&1)≤B) (bitval_width668 h1 : bits ((rowAt668 rows j>>>i)&&&1)≤B)
  have hc:=compare_cap (flag_bits668 h1 (((rowAt668 rows i>>>j)&&&1)=((rowAt668 rows j>>>i)&&&1))) hb1
  have hgi:=rowPrice_cap668 hbi h1
  have hgj:=rowPrice_cap668 hbj h1
  have ha:=add_cap hbj hb1 (show bits (j+1)≤B+1 by omega)
  simp [simPre668,simCheck668,simRec668,bitRead668,testPrice668,symBill,scale668,flag668,Pair.le_def] at *
  omega

theorem sym_base_cap668 (B n j:Nat)(hn:n+1≤B)(hB:3≤B)(hj:j≤n):
 simPre668 n j+⟨1,0⟩≤symBill B n:=by
  have h1:1≤B:=by omega
  have hb:=Nat.le_trans (bits_succ668 n) hn
  have hbj:=Nat.le_trans (bits_mono hj) hb
  have hb1:bits 1≤B:=by simpa [show bits 1=1 by decide] using h1
  have hl:=eq_cap hbj hb
  have hlc:=compare_cap (flag_bits668 h1 (j<n)) hb1
  simp [simPre668,testPrice668,symBill,scale668,flag668,Pair.le_def] at *
  omega

theorem sym_budget_from668 (rows:List Nat)(n B i j:Nat)(hlen:rows.length=n)
 (hwidth:∀ r∈rows,bits r≤B)(hn:n+1≤B)(hB:3≤B)(hi:i<n)(hj:j≤n):
 ∃ v p, Call program 4 (symArgs668 rows n i j) (.nat v) p ∧ v≤1 ∧ p≤scale668 (n-j+1) (symBill B n) :=by
  by_cases hlt:j<n
  · have hloc:=sym_local_cap668 rows B n i j hlen hwidth hn hB hi hlt
    by_cases h:((rowAt668 rows i>>>j)&&&1)=((rowAt668 rows j>>>i)&&&1)
    · obtain ⟨v,p,hrec,hv,hcost⟩:=sym_budget_from668 rows n B i (j+1) hlen hwidth hn hB hi (by omega)
      refine ⟨v,_,sym_yes_step668 rows n i j (by omega) (by omega) hlt h v p hrec,hv,?_⟩
      have hm:n-j+1=(n-(j+1)+1)+1:=by omega
      simp only [hm,scale668,Pair.le_def,Pair.add_W,Pair.add_C,Nat.add_mul] at *
      omega
    · refine ⟨0,_,sym_no668 rows n i j (by omega) (by omega) hlt h,by omega,?_⟩
      have hm:n-j+1=(n-j)+1:=rfl
      simp only [hm,scale668,Pair.le_def,Pair.add_W,Pair.add_C,Nat.add_mul] at *
      have hs:(simRec668 j).W≥1:=by simp [simRec668]; omega
      omega
  · have hh:j=n:=by omega
    subst j
    exact ⟨1,_,sym_base668 rows n i n (by omega),by omega,by simpa [scale668] using sym_base_cap668 B n n hn hB (by omega)⟩
termination_by n-j
decreasing_by all_goals omega
#print axioms sym_budget_from668
end LoomE4.Ramsey668
