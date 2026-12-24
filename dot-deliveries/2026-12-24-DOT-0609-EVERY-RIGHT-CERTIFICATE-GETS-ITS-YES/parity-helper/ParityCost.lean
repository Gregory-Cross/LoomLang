import Shelf4.Rows.Program
import Shelf4.Rows.Fold
namespace LoomE4.ShelfRows.Price
open LoomE4 ShelfRows RowsMath
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false
def rd : Pair := localQuote.price
def lit : Pair := literalQuote.price
def call : Pair := callQuote.price
def cp (op:PrimOp) (a b:Nat):Pair := (primEvent op (.nat a) (.nat b)).1.price
def scalarPrice (a b:Nat):Pair := rd+rd+cp .compare a b+lit
theorem eqCompute (a b:Nat) : Computes program [.nat a,.nat b] body_eq (if a=b then tr 1 else tr 0) (scalarPrice a b) := by
 rw [body_eq,scalarPrice]
 have h := computes_prim (P:=program) (env:=[.nat a,.nat b]) (s:=⟨"eq","s1"⟩) (op:=.compare)
   (computes_loc (s:=⟨"eq","s2"⟩) (i:=0) rfl)
   (computes_loc (s:=⟨"eq","s3"⟩) (i:=1) rfl)
 by_cases hl:a<b
 · simp [primEvent,orderOf,order,hl,Nat.ne_of_lt hl,cp,rd] at h ⊢
   exact computes_caseOf h rfl computes_lit
 · by_cases he:a=b <;> simp [primEvent,orderOf,order,hl,he,cp,rd,tr] at h ⊢ <;>
     exact computes_caseOf h rfl computes_lit
theorem ltCompute (a b:Nat) : Computes program [.nat a,.nat b] body_lt (if a<b then tr 1 else tr 0) (scalarPrice a b) := by
 rw [body_lt,scalarPrice]
 have h := computes_prim (P:=program) (env:=[.nat a,.nat b]) (s:=⟨"lt","s1"⟩) (op:=.compare)
   (computes_loc (s:=⟨"lt","s2"⟩) (i:=0) rfl)
   (computes_loc (s:=⟨"lt","s3"⟩) (i:=1) rfl)
 by_cases hl:a<b
 · simp [primEvent,orderOf,order,hl,cp,rd,tr] at h ⊢
   exact computes_caseOf h rfl computes_lit
 · by_cases he:a=b <;> simp [primEvent,orderOf,order,hl,he,cp,rd,tr] at h ⊢ <;>
     exact computes_caseOf h rfl computes_lit
theorem leCompute (a b:Nat) : Computes program [.nat a,.nat b] body_le (if a≤b then tr 1 else tr 0) (scalarPrice a b) := by
 rw [body_le,scalarPrice]
 have h := computes_prim (P:=program) (env:=[.nat a,.nat b]) (s:=⟨"le","s1"⟩) (op:=.compare)
   (computes_loc (s:=⟨"le","s2"⟩) (i:=0) rfl)
   (computes_loc (s:=⟨"le","s3"⟩) (i:=1) rfl)
 by_cases hl:a<b
 · simp [primEvent,orderOf,order,hl,Nat.le_of_lt hl,cp,rd,tr] at h ⊢
   exact computes_caseOf h rfl computes_lit
 · by_cases he:a=b <;> simp [primEvent,orderOf,order,hl,he,cp,rd,tr,show a≤b↔a=b by omega] at h ⊢ <;>
     exact computes_caseOf h rfl computes_lit
def guardPrice (n s:Nat):Pair := (rd+rd)+call+scalarPrice s n
def endPrice (v:Nat):Pair := rd+lit+cp .band v 1
def stepPrice (s v:Nat):Pair :=
 (rd+((rd+rd)+cp .add s s+(rd+((rd+rd)+cp .shr v s)+cp .bxor v (v>>>s))))+call
def parityPrice (n s v:Nat):Pair :=
 if _hs:0<s ∧ s<n then guardPrice n s + (stepPrice s v + parityPrice n (s+s) (v^^^(v>>>s)))
 else guardPrice n s+endPrice v
termination_by n-s
decreasing_by omega
theorem parityCompute (n s v z:Nat)(hs:0<s)(hb:Blocks s z v)(hz:z<2^n) :
 Computes program [.nat n,.nat s,.nat v] body_parityLoop (.nat (bitNat (parity n z))) (parityPrice n s v) := by
 rw [body_parityLoop,parityPrice]
 have a:=computes_loc (P:=program) (env:=[.nat n,.nat s,.nat v]) (s:=⟨"parityLoop","s2"⟩) (i:=1) rfl
 have b:=computes_loc (P:=program) (env:=[.nat n,.nat s,.nat v]) (s:=⟨"parityLoop","s3"⟩) (i:=0) rfl
 have g:=computes_call (s:=⟨"parityLoop","s1"⟩) (f:=2) (obtains_two a b) (d:=def_lt) rfl rfl (ltCompute s n)
 by_cases h:s<n
 · simp only [hs,h,true_and,ite_true,dite_eq_left] at g ⊢
   have h8:=computes_loc (P:=program) (env:=[.tuple [],.nat n,.nat s,.nat v]) (s:=⟨"parityLoop","s8"⟩) (i:=1) rfl
   have h10:=computes_loc (P:=program) (env:=[.tuple [],.nat n,.nat s,.nat v]) (s:=⟨"parityLoop","s10"⟩) (i:=2) rfl
   have h11:=computes_loc (P:=program) (env:=[.tuple [],.nat n,.nat s,.nat v]) (s:=⟨"parityLoop","s11"⟩) (i:=2) rfl
   have h9:=computes_add (s:=⟨"parityLoop","s9"⟩) h10 h11
   have h13:=computes_loc (P:=program) (env:=[.tuple [],.nat n,.nat s,.nat v]) (s:=⟨"parityLoop","s13"⟩) (i:=3) rfl
   have h15:=computes_loc (P:=program) (env:=[.tuple [],.nat n,.nat s,.nat v]) (s:=⟨"parityLoop","s15"⟩) (i:=3) rfl
   have h16:=computes_loc (P:=program) (env:=[.tuple [],.nat n,.nat s,.nat v]) (s:=⟨"parityLoop","s16"⟩) (i:=2) rfl
   have h14:=computes_shr (s:=⟨"parityLoop","s14"⟩) h15 h16
   have h12:=computes_xor (s:=⟨"parityLoop","s12"⟩) h13 h14
   have hrec:=parityCompute n (s+s) (v^^^(v>>>s)) z (by omega) (blocks_step hb) hz
   have hc:=computes_call (s:=⟨"parityLoop","s7"⟩) (f:=4) (obtains_cons h8 (obtains_cons h9 (obtains_one h12))) (d:=def_parityLoop) rfl rfl hrec
   have H:=computes_caseOf (s:=⟨"parityLoop","s0"⟩) g (c:=⟨"truth",2⟩) (arms:=[(0,(.prim ⟨"parityLoop","s4"⟩ .band (.loc ⟨"parityLoop","s5"⟩ 3) (.lit ⟨"parityLoop","s6"⟩ (.nat 1)))),(1,(.call ⟨"parityLoop","s7"⟩ 4 [(.loc ⟨"parityLoop","s8"⟩ 1),(.prim ⟨"parityLoop","s9"⟩ .add (.loc ⟨"parityLoop","s10"⟩ 2) (.loc ⟨"parityLoop","s11"⟩ 2)),(.prim ⟨"parityLoop","s12"⟩ .bxor (.loc ⟨"parityLoop","s13"⟩ 3) (.prim ⟨"parityLoop","s14"⟩ .shr (.loc ⟨"parityLoop","s15"⟩ 3) (.loc ⟨"parityLoop","s16"⟩ 2)))]) )]) (els:=none) rfl hc
   exact H
 · simp only [h,and_false,ite_false,dite_eq_right] at g ⊢
   have h5:=computes_loc (P:=program) (env:=[.tuple [],.nat n,.nat s,.nat v]) (s:=⟨"parityLoop","s5"⟩) (i:=3) rfl
   have h6:=computes_lit (P:=program) (env:=[.tuple [],.nat n,.nat s,.nat v]) (s:=⟨"parityLoop","s6"⟩) (v:=.nat 1)
   have he:=computes_and (s:=⟨"parityLoop","s4"⟩) h5 h6
   rw [blocks_final hb (by omega) hz] at he
   exact computes_caseOf g rfl he
termination_by n-s
decreasing_by omega
#print axioms eqCompute
#print axioms leCompute
#print axioms ltCompute
#print axioms parityCompute
end LoomE4.ShelfRows.Price
