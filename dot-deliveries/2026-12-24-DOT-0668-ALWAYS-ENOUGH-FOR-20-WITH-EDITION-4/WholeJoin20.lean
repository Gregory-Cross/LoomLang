import MainEarlyCap20
import MainPositiveCap20
import SearchWhole667
namespace LoomE4.Ramsey668
open Tariff668 ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
noncomputable def oracleTriple (rows:List Nat)(n s t v a b:Nat)(p q r:Pair):Oracle := by
 classical
 exact fun f xs =>
  if f=5 ∧ xs=[rowV rows,.nat n,.nat 0] then some (.nat v,p)
  else if f=6 ∧ xs=[rowV rows,.nat n,.nat s,.nat 0,.nat (fullMask n),.nat 0,.nat 0] then some (.nat a,q)
  else if f=6 ∧ xs=[rowV rows,.nat n,.nat t,.nat 0,.nat (fullMask n),.nat 0,.nat 1] then some (.nat b,r) else none
theorem oracleTriple_ok {rows n s t v a b p q r}
 (hv:Call program 5 [rowV rows,.nat n,.nat 0] (.nat v) p)
 (ha:Call program 6 [rowV rows,.nat n,.nat s,.nat 0,.nat (fullMask n),.nat 0,.nat 0] (.nat a) q)
 (hb:Call program 6 [rowV rows,.nat n,.nat t,.nat 0,.nat (fullMask n),.nat 0,.nat 1] (.nat b) r):
 OracleOK program (oracleTriple rows n s t v a b p q r) := by
 classical
 intro f xs xx P hx
 unfold oracleTriple at hx
 split at hx
 · rename_i h; obtain ⟨rfl,rfl⟩:=h; cases hx; exact hv
 · split at hx
   · rename_i h;obtain ⟨rfl,rfl⟩:=h;cases hx;exact ha
   · split at hx
     · rename_i h;obtain ⟨rfl,rfl⟩:=h;cases hx;exact hb
     · cases hx
noncomputable def oracleOne (rows:List Nat)(n v:Nat)(p:Pair):Oracle := by
 classical
 exact fun f xs => if f=5 ∧ xs=[rowV rows,.nat n,.nat 0] then some (.nat v,p) else none
theorem oracleOne_ok {rows n v p}
 (hv:Call program 5 [rowV rows,.nat n,.nat 0] (.nat v) p):
 OracleOK program (oracleOne rows n v p):=by
 classical
 intro f xs xx P h
 unfold oracleOne at h
 split at h
 · rename_i hh;obtain ⟨rfl,rfl⟩:=hh;cases h;exact hv
 · cases h
theorem callMainReturns {x v p}(h:Call program 7 [x] v p):
 Returns program x v (entryQuote.price+p):=by
 obtain ⟨d,e,hd,he,hc⟩:=h
 exact program_returns_whole hd he hc
/-- Actual E4 main and search join; missing validation lemma made explicit
as a premise until the typed validation proof is checked independently. -/
theorem wholeBudget_of_validation (rows:List Nat)(n s t B:Nat)
 (hlen:rows.length=n)(hn:n+1≤B)(hbn:bits n≤B)(hB:3≤B)
 (hbs:bits s≤B)(hbt:bits t≤B)
 (validate:∃ v p, Call program 5 [rowV rows,.nat n,.nat 0] (.nat v) p ∧ v≤1 ∧
  (v=1→∀ r∈rows,r<2^n) ∧ p≤validTotal B n):
 ∃ v p, Returns program (mainInput rows n s t) v p ∧ p≤wholeBudget B n s t:=by
 classical
 by_cases hstop:s=0 ∨ t=0
 · obtain ⟨p,h,hp⟩:=mainEarlyCap rows n s t B hlen hB hbn hbs hbt hstop
   refine ⟨_,_,callMainReturns h,?_⟩
   simp [wholeBudget,Pair.le_def] at *
   omega
 · have hs:0<s:=by omega
   have ht:0<t:=by omega
   obtain ⟨v,p,hv,hv1,hwidth,hp⟩:=validate
   by_cases hv0:v=0
   · subst v
     let o:=oracleOne rows n 0 p
     have hoo:OracleOK program o:=oracleOne_ok hv
     have hval:o 5 [rowV rows,.nat n,.nat 0]=some (.nat 0,p):=by simp [o,oracleOne]
     obtain ⟨P,h,hP⟩:=mainInvalidRowsCap rows n s t B o hoo hlen hs ht p hval hB hbn hbs hbt
     refine ⟨_,_,callMainReturns h,?_⟩
     simp [wholeBudget,Pair.le_def] at *
     omega
   · have hvv:v=1:=by omega
     subst v
     have hrows:=hwidth rfl
     have hmask:fullMask n<2^n:=by unfold fullMask;rw [Nat.shiftLeft_eq];simp;have:=Nat.two_pow_pos n;omega
     have hzero:0<2^n:=Nat.two_pow_pos n
     obtain ⟨a,q,ha,haw,hq⟩:=search_budget rows n s 0 (fullMask n) 0 0 B hlen hrows (by omega) hmask hzero (by omega) hbs hn hB
     obtain ⟨b,r,hb,hbw,hr⟩:=search_budget rows n t 0 (fullMask n) 0 1 B hlen hrows (by omega) hmask hzero (by omega) hbt hn hB
     have hba:bits a≤B:=by have:=bits_mono haw;rw [bits_two_pow] at this;omega
     have hbb:bits b≤B:=by have:=bits_mono hbw;rw [bits_two_pow] at this;omega
     let o:=oracleTriple rows n s t 1 a b p q r
     have hoo:OracleOK program o:=oracleTriple_ok hv ha hb
     have hval:o 5 [rowV rows,.nat n,.nat 0]=some (.nat 1,p):=by simp [o,oracleTriple]
     have hqa:o 6 [rowV rows,.nat n,.nat s,.nat 0,.nat (fullMask n),.nat 0,.nat 0]=some (.nat a,q):=by simp [o,oracleTriple]
     have hrb:o 6 [rowV rows,.nat n,.nat t,.nat 0,.nat (fullMask n),.nat 0,.nat 1]=some (.nat b,r):=by simp [o,oracleTriple]
     obtain ⟨P,h,hP⟩:=mainPositiveCap rows n s t B o hoo hlen hs ht p q r a b hval hqa hrb hB hbn hn hbs hbt hba hbb
     refine ⟨_,_,callMainReturns h,?_⟩
     simp [wholeBudget,Pair.le_def] at *
     omega
#print axioms wholeBudget_of_validation
end LoomE4.Ramsey668
