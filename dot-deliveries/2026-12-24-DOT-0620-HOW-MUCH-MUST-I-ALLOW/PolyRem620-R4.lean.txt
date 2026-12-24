import Shelf.Poly.Program
import Shelf.Reading
namespace LoomE3.PolyRem620
open Poly12.Generated
def si (i:Nat) : Site := ⟨"q_rem","s"++toString i⟩
def exprCmp (i a b:Nat) : Expr := .prim (si i) .compare (.loc (si (i+1)) a) (.loc (si (i+2)) b)
def exprSub (i:Nat) : Expr := .prim (si i) .sub (.loc (si (i+1)) 1) (.loc (si (i+2)) 4)
def nested (b:Nat):Expr :=
 .caseOf (si (b+6)) (exprCmp (b+7) 3 0) order
 [(0,exprSub (b+10)),(1,exprSub (b+13)),(2,.loc (si (b+16)) 1)] none
def branch (b:Nat):Expr :=
 .letIn (si b) (.call (si (b+1)) 10
  [.loc (si (b+2)) 1,.prim (si (b+3)) .add (.loc (si (b+4)) 2) (.loc (si (b+5)) 2)]) (nested b)

theorem bodyEq : body_q_rem =
 .caseOf (si 0) (exprCmp 1 1 0) order [(0,branch 4),(1,branch 21),(2,.loc (si 38) 1)] none := rfl

def afterValue (d r:Nat) := if d≤r then r-d else r
def afterPrice (d r:Nat) : Pair :=
 ⟨2,0⟩+(compareQuote d r).price+
   (if d≤r then ⟨2,0⟩+(subQuote r d).price else ⟨1,0⟩)
def extra (d r:Nat) : Pair := ⟨4,0⟩+(addQuote d d).price+afterPrice d r
theorem after_compute (b n d r:Nat) :
 Computes program [.nat r,.empty,.nat n,.nat d] (nested b) (.nat (afterValue d r)) (afterPrice d r) := by
 have cmp : Computes program [.nat r,.empty,.nat n,.nat d] (exprCmp (b+7) 3 0)
   (orderOf d r) (localQuote.price+localQuote.price+(compareQuote d r).price) :=
   computes_compare (computes_loc rfl) (computes_loc rfl)
 have sa (i:Nat) : Computes program [.empty,.nat r,.empty,.nat n,.nat d] (exprSub i)
   (.nat (r-d)) (localQuote.price+localQuote.price+(subQuote r d).price) :=
   computes_sub (computes_loc rfl) (computes_loc rfl)
 by_cases hlt:d<r
 · have ha : analyse [.nat r,.empty,.nat n,.nat d] order
      [(0,exprSub (b+10)),(1,exprSub (b+13)),(2,.loc (si (b+16)) 1)] none (orderOf d r)
       =some (.eval [.empty,.nat r,.empty,.nat n,.nat d] (exprSub (b+10))) := by
      simp [analyse,orderOf,order,hlt,findArm]
   have h := computes_caseOf (s:=si (b+6)) cmp ha (sa (b+10))
   simp only [nested,afterValue,afterPrice,ite_eq_left (Nat.le_of_lt hlt)]
   apply h.cast
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,Quote.price,Quote.known] <;> omega
 · by_cases he:d=r
   · subst r
     have ha : analyse [.nat d,.empty,.nat n,.nat d] order
       [(0,exprSub (b+10)),(1,exprSub (b+13)),(2,.loc (si (b+16)) 1)] none (orderOf d d)
       =some (.eval [.empty,.nat d,.empty,.nat n,.nat d] (exprSub (b+13))) := by simp [analyse,orderOf,order,findArm]
     have h:=computes_caseOf (s:=si (b+6)) cmp ha (sa (b+13))
     rw [Nat.sub_self] at h
     simp [nested,afterValue,afterPrice]
     apply h.cast
     apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,Quote.price,Quote.known] <;> omega
   · have hd:¬d≤r:=by omega
     have ha : analyse [.nat r,.empty,.nat n,.nat d] order
       [(0,exprSub (b+10)),(1,exprSub (b+13)),(2,.loc (si (b+16)) 1)] none (orderOf d r)
       =some (.eval [.empty,.nat r,.empty,.nat n,.nat d] (.loc (si (b+16)) 1)) := by simp [analyse,orderOf,order,hlt,he,findArm]
     have h:=computes_caseOf (s:=si (b+6)) cmp ha (computes_loc (v:=.nat r) rfl)
     simp only [nested,afterValue,afterPrice,ite_eq_right hd]
     apply h.cast
     apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,Quote.price,Quote.known] <;> omega

theorem branch_compute (b n d r:Nat) (p:Pair)
 (h:Computes program [.nat n,.nat (d+d)] body_q_rem (.nat r) p) :
 Computes program [.empty,.nat n,.nat d] (branch b) (.nat (afterValue d r)) (⟨4,0⟩+(addQuote d d).price+p+afterPrice d r) := by
 have ca : Obtains program [.empty,.nat n,.nat d]
  [.loc (si (b+2)) 1,.prim (si (b+3)) .add (.loc (si (b+4)) 2) (.loc (si (b+5)) 2)]
  [.nat n,.nat (d+d)] _ := obtains_cons (computes_loc rfl) (obtains_cons (computes_add (computes_loc rfl) (computes_loc rfl)) obtains_nil)
 have cb := computes_call (s:=si (b+1)) (d:=definition_q_rem) (f:=10) ca rfl rfl h
 have hc := computes_let (s:=si b) cb (after_compute b n d r)
 -- Price association, all five ordinary fixed charges counted directly by proof.
 unfold branch
 apply hc.cast
 apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,callQuote,Quote.price,Quote.known] <;> omega

theorem bits_mono {x y : Nat} (h:x≤y) : bits x≤bits y := by
  by_cases hx:x=0
  · subst x
    by_cases hy:y=0 <;> simp [bits,hy]
  · have hy:y≠0:=by omega
    have hlog:x.log2≤y.log2 := (Nat.le_log2 hy).mpr (Nat.le_trans (Nat.log2_self_le hx) h)
    simp [bits,hx,hy]; omega

def P (D:Nat):Nat := bits (4*D+4)
theorem pw_bound {x y D:Nat} (hx:bits x≤D) (hy:bits y≤D) : pw (bits x) (bits y)≤P D := by
  unfold pw P
  apply bits_mono
  omega

theorem cmp_bound {x y D:Nat} (hx:bits x≤D) (hy:bits y≤D) :
    (compareQuote x y).price≤⟨4*D+4+4*P D,2⟩ := by
  have hw:=pw_bound hx hy
  have hm: max (bits x) (bits y)≤D := Nat.max_le.mpr ⟨hx,hy⟩
  constructor <;> simp only [compareQuote] <;> split <;> simp [Quote.price,Quote.known] <;> omega

theorem add_bound {x y D:Nat} (hx:bits x≤D) (hy:bits y≤D) (hz:bits (x+y)≤D) :
    (addQuote x y).price≤⟨5*D+3+4*P D,D⟩ := by
  have hw:=pw_bound hx hy
  have hm: max (bits x) (bits y)≤D := Nat.max_le.mpr ⟨hx,hy⟩
  constructor <;> simp [addQuote,Quote.price] <;> omega

theorem sub_bound {x y D:Nat} (hx:bits x≤D) (hy:bits y≤D) :
    (subQuote x y).price≤⟨5*D+2+4*P D,D⟩ := by
  have hw:=pw_bound hx hy
  have hm: max (bits x) (bits y)≤D := Nat.max_le.mpr ⟨hx,hy⟩
  have hz: bits (x-y)≤D:=Nat.le_trans (bits_mono (Nat.sub_le x y)) hx
  constructor <;> simp [subQuote,Quote.price] <;> omega


def turnW (D:Nat):Nat := 18*D+23+16*P D
def turnC (D:Nat):Nat := 2*D+4

theorem oneStep (n d r D:Nat) (hn:bits n≤D) (hd:bits d≤D) (hr:bits r≤D)
    (hdd:bits (d+d)≤D) :
  ⟨2,0⟩+(compareQuote d n).price+extra d r ≤ ⟨turnW D,turnC D⟩ := by
  have hc:=cmp_bound hd hn
  have ha:=add_bound hd hd hdd
  have hc2:=cmp_bound hd hr
  have hs:=sub_bound hr hd
  have hw:=hc.1;have hcc:=hc.2
  have haw:=ha.1;have hac:=ha.2
  have hcw:=hc2.1;have hcc2:=hc2.2
  have hsw:=hs.1;have hsc:=hs.2
  simp only at hw hcc haw hac hcw hcc2 hsw hsc
  constructor <;> simp [extra,afterPrice,Pair.add_W,Pair.add_C,turnW,turnC] <;> split <;>
    simp [Pair.add_W,Pair.add_C] <;> omega

def baseCost (n d:Nat):Pair:=⟨3,0⟩+(compareQuote d n).price
theorem base_compute (n d:Nat) (h:n<d) :
 Computes program [.nat n,.nat d] body_q_rem (.nat n) (baseCost n d) := by
 rw [bodyEq]
 have cmp : Computes program [.nat n,.nat d] (exprCmp 1 1 0) (orderOf d n)
    (localQuote.price+localQuote.price+(compareQuote d n).price):=computes_compare (computes_loc rfl) (computes_loc rfl)
 have ha : analyse [.nat n,.nat d] order [(0,branch 4),(1,branch 21),(2,.loc (si 38) 1)] none (orderOf d n)
    =some (.eval [.empty,.nat n,.nat d] (.loc (si 38) 1)) := by
       simp [analyse,orderOf,order,findArm,show ¬d<n by omega,show d≠n by omega]
 have hh:=computes_caseOf (s:=si 0) cmp ha (computes_loc (v:=.nat n) rfl)
 apply hh.cast
 apply Pair.ext' <;> simp [baseCost,Pair.add_W,Pair.add_C,localQuote,Quote.price,Quote.known] <;> omega

theorem step_compute (n d r:Nat) (p:Pair) (h:d≤n)
  (hc:Computes program [.nat n,.nat (d+d)] body_q_rem (.nat r) p) :
 Computes program [.nat n,.nat d] body_q_rem (.nat (afterValue d r))
   (⟨2,0⟩+(compareQuote d n).price+extra d r+p) := by
 rw [bodyEq]
 have cmp : Computes program [.nat n,.nat d] (exprCmp 1 1 0) (orderOf d n)
    (localQuote.price+localQuote.price+(compareQuote d n).price):=computes_compare (computes_loc rfl) (computes_loc rfl)
 by_cases hlt:d<n
 · have ha : analyse [.nat n,.nat d] order [(0,branch 4),(1,branch 21),(2,.loc (si 38) 1)] none (orderOf d n)
      =some (.eval [.empty,.nat n,.nat d] (branch 4)) := by simp [analyse,orderOf,order,findArm,hlt]
   have hh:=computes_caseOf (s:=si 0) cmp ha (branch_compute 4 n d r p hc)
   apply hh.cast
   apply Pair.ext' <;> simp [extra,Pair.add_W,Pair.add_C,localQuote,Quote.price,Quote.known] <;> omega
 · have he:d=n:=by omega
   have ha : analyse [.nat n,.nat d] order [(0,branch 4),(1,branch 21),(2,.loc (si 38) 1)] none (orderOf d n)
      =some (.eval [.empty,.nat n,.nat d] (branch 21)) := by simp [analyse,orderOf,order,findArm,he]
   have hh:=computes_caseOf (s:=si 0) cmp ha (branch_compute 21 n d r p hc)
   apply hh.cast
   apply Pair.ext' <;> simp [extra,Pair.add_W,Pair.add_C,localQuote,Quote.price,Quote.known] <;> omega

theorem remBoundFuel (n M k d:Nat) (hM:n+n≤M) (hdM:d≤M) (hd:0<d) (hk:n<d*2^k) :
 ∃ r p, Computes program [.nat n,.nat d] body_q_rem (.nat r) p ∧ r≤n ∧
   p≤⟨(k+1)*turnW (bits M),(k+1)*turnC (bits M)⟩ := by
 induction k generalizing d with
 | zero =>
   have h:n<d:=by simpa using hk
   have hc:=cmp_bound (bits_mono hdM) (bits_mono (show n≤M by omega))
   refine ⟨n,baseCost n d,base_compute n d h,Nat.le_refl _,?_⟩
   have hw:=hc.1;have hc2:=hc.2
   simp only at hw hc2
   constructor <;> simp [baseCost,Pair.add_W,Pair.add_C,turnW,turnC] <;> omega
 | succ k ih =>
   by_cases h:n<d
   · have hc:=cmp_bound (bits_mono hdM) (bits_mono (show n≤M by omega))
     refine ⟨n,baseCost n d,base_compute n d h,Nat.le_refl _,?_⟩
     have hw:=hc.1;have hc2:=hc.2
     simp only at hw hc2
     have hw0 : turnW (bits M)≤(k+1+1)*turnW (bits M):=by
       calc
         _=1*turnW (bits M):=by simp
         _≤_:=Nat.mul_le_mul_right _ (by omega)
     have hc0 : turnC (bits M)≤(k+1+1)*turnC (bits M):=by
       calc
         _=1*turnC (bits M):=by simp
         _≤_:=Nat.mul_le_mul_right _ (by omega)
     have bw:(baseCost n d).W≤turnW (bits M):=by simp [baseCost,Pair.add_W,turnW];omega
     have bc:(baseCost n d).C≤turnC (bits M):=by simp [baseCost,Pair.add_C,turnC];omega
     exact ⟨Nat.le_trans bw hw0,Nat.le_trans bc hc0⟩
   · have hdn:d≤n:=by omega
     have hddM:d+d≤M:=by omega
     have hnext:n<(d+d)*2^k:=by
       rw [Nat.pow_succ, ←Nat.mul_assoc] at hk
       rw [Nat.add_mul]
       omega
     obtain ⟨r,p,hcomp,hr,hpb⟩:=ih (d+d) hddM (by omega) hnext
     have hs:=step_compute n d r p hdn hcomp
     have hret:afterValue d r≤n:=by unfold afterValue;split <;> omega
     refine ⟨afterValue d r,⟨2,0⟩+(compareQuote d n).price+extra d r+p,hs,hret,?_⟩
     have hs1:=oneStep n d r (bits M) (bits_mono (show n≤M by omega)) (bits_mono hdM) (bits_mono (show r≤M by omega)) (bits_mono hddM)
     have hsw: (⟨2,0⟩+(compareQuote d n).price+extra d r : Pair).W≤turnW (bits M):=hs1.1
     have hsc: (⟨2,0⟩+(compareQuote d n).price+extra d r : Pair).C≤turnC (bits M):=hs1.2
     have hpw: p.W≤(k+1)*turnW (bits M):=hpb.1
     have hpc: p.C≤(k+1)*turnC (bits M):=hpb.2
     constructor <;> simp only [Pair.add_W,Pair.add_C,Nat.add_mul] at * <;> omega

-- No claim about whole polynomial checker price: this is the exact q_rem body.
theorem qrem_allowance (n d:Nat) (hd:0<d) :
 ∃ r p, Computes program [.nat n,.nat d] body_q_rem (.nat r) p ∧ r≤n ∧
   p≤⟨(bits n+1)*turnW (bits (max (n+n) d)),(bits n+1)*turnC (bits (max (n+n) d))⟩ := by
 have h0:n<2^(bits n):=by
   unfold bits;split
   · rename_i h;subst n;decide
   · exact Nat.lt_log2_self
 have hk: n<d*2^(bits n) := by
   calc
     n<2^(bits n):=h0
     _=1*2^(bits n):=by simp
     _≤_:=Nat.mul_le_mul_right _ (by omega)
 exact remBoundFuel n (max (n+n) d) (bits n) d (Nat.le_max_left _ _) (Nat.le_max_right _ _) hd hk
#print axioms qrem_allowance
end LoomE3.PolyRem620
