import Shelf4.Cost.Bound
import Shelf4.Cost.PriceBridge
import Shelf4.Prime.Arithmetic
/-
The formula covers each operation on numbers of at most D digits, and program 08's product.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost.Numeric
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000
set_option linter.unusedVariables false
abbrev prog := Generated.program
def R (n:Nat) : Pair := ⟨n,0⟩
def scale (n:Nat) (p:Pair) : Pair := ⟨n*p.W,n*p.C⟩
def Tmul (D:Nat) : Pair := ⟨D*D+10*D+8*bits (2*(2*D+2)),2*D⟩
def Tdiv (D:Nat) : Pair := ⟨D*D+14*D+13+8*bits (2*(3*D+2)),2*D+4⟩
def Tcmp (D:Nat) : Pair := ⟨4*D+4+4*bits (2*(2*D+2)),2⟩
def Tcmp2 (D:Nat) : Pair :=
 ⟨max (Tcmp D).W (3*D+4+4*bits (2*(3*D+2))),2⟩
def Tsub (D:Nat) : Pair := ⟨5*D+2+4*bits (2*(2*D+2)),D⟩
def Tband (D:Nat) : Pair := ⟨D+4+4*bits (2*(D+3)),1⟩
def Tshr (D:Nat) : Pair := ⟨3*D+2+4*bits (2*(D+2)),D⟩
def M (D:Nat) : Pair := R 2 + Tmul D
def MM (D:Nat) : Pair := R 4 + Tmul D + Tdiv D + ⟨D+2,0⟩
def powTurn (D:Nat) : Pair :=
 R 20 + scale 3 (Tcmp D) + Tshr D + Tband D + scale 2 (MM D)
def powEnd (D:Nat) : Pair := R 3 + Tcmp D
def powBudget (D k:Nat) : Pair := scale k (powTurn D) + powEnd D
def P (D:Nat) : Pair := R 5 + powBudget D D
def prodTurn (D:Nat) : Pair := R 15 + Tcmp D + Tcmp2 D + Tsub D + M D
def prodEnd (D:Nat) : Pair := R 4+Tcmp D
def prodBudget (D k:Nat) : Pair := scale k (prodTurn D) + prodEnd D
def Q (D:Nat) : Pair := prodBudget D D
theorem scale_succ (k:Nat) (p:Pair) : scale (k+1) p=p+scale k p := by
  apply Pair.ext' <;> simp [scale,Pair.add_W,Pair.add_C,Nat.add_mul,Nat.add_comm]
theorem cmp_bound (D x y:Nat) (hx:bits x≤D) (hy:bits y≤D) :
    (compareQuote x y).price≤Tcmp D := by
  have hp:pw (bits x) (bits y)≤bits (2*(2*D+2)):=bits_mono (by omega)
  by_cases h:bits x=bits y
  · rw [h] at hp
    constructor <;> simp [compareQuote,Tcmp,h,Quote.price,Quote.known] <;> omega
  · constructor <;> simp [compareQuote,Tcmp,h,Quote.price,Quote.known] <;> omega
theorem cmp2_bound (D x y:Nat) (hx:bits x≤2*D) (hy:bits y≤D) :
    (compareQuote x y).price≤Tcmp2 D := by
  by_cases h:bits x=bits y
  · have ha:=cmp_bound D x y (by omega) hy
    exact ⟨Nat.le_trans ha.1 (Nat.le_max_left ..),ha.2⟩
  · have hp:pw (bits x) (bits y)≤bits (2*(3*D+2)):=bits_mono (by omega)
    unfold compareQuote Tcmp2
    simp only [h,ite_false]
    constructor
    · have hh:=Nat.le_max_right (Tcmp D).W (3*D+4+4*bits (2*(3*D+2)))
      simp [Quote.price,Quote.known]
      omega
    · simp [Quote.price,Quote.known]
theorem sub_bound (D x y:Nat) (hx:bits x≤D) (hy:bits y≤D) :
    (subQuote x y).price≤Tsub D := by
  have hp:pw (bits x) (bits y)≤bits (2*(2*D+2)):=bits_mono (by omega)
  have hz:=bits_mono (Nat.sub_le x y)
  constructor <;> simp [Tsub,subQuote,Quote.price] <;> omega
theorem shr_bound (D x:Nat) (hD:3≤D) (hx:bits x≤D) :
    (shrQuote x 1).price≤Tshr D := by
  have hp:bits (2*(bits x+2))≤bits (2*(D+2)):=bits_mono (by omega)
  have h1:bits 1=1:=by decide
  have h2:=bits_pos x
  have h3:=bits_pos (bits x)
  simp only [shrQuote,h1,leastOf,ite_true,Nat.sub_zero,show 1≤bits (bits x) from h3,show max 1 (bits x)=bits x from by omega]
  constructor <;> simp [Quote.price,Tshr] <;> omega
theorem band_bound (D x:Nat) (hD:3≤D) (hx:bits x≤D) :
    (andQuote x 1).price≤Tband D := by
  have h1:bits 1=1:=by decide
  have h2:=bits_pos x
  have hp:pw (bits x) (bits 1)≤bits (2*(D+3)):=bits_mono (by rw [h1];omega)
  have hz:bits (x&&&1)≤bits 1:=bits_mono (Nat.and_le_right (n:=x) (m:=1))
  rw [h1] at hp hz
  constructor <;> simp only [andQuote,Quote.price,Tband,bitSteps,h1] <;> omega
theorem mulQ_bound (D a b:Nat) (ha:bits a≤D)(hb:bits b≤D) :
    (mulQuote a b).price≤Tmul D := LoomE4.Cost.Quote.mul_quote_bound D a b ha hb
theorem divQ_bound (D a b:Nat) (hD:1≤D) (ha:bits a≤2*D)(hb:bits b≤D) :
    (divmodQuote a b).price≤Tdiv D := LoomE4.Cost.Quote.div_quote_bound D a b hD ha hb
theorem mul_bits (D a b:Nat) (ha:bits a≤D)(hb:bits b≤D) : bits (a*b)≤2*D := by
  have h := (LoomE4.Cost.Quote.mul_quote_bound D a b ha hb).2
  exact h
theorem mul_bound (D a b:Nat) (ha:bits a≤D)(hb:bits b≤D) :
    Bounded prog [.nat a,.nat b] Generated.body_mul (.nat (a*b)) (M D) := by
  unfold Generated.body_mul
  have h:Big prog [.nat a,.nat b] (.prim ⟨"mul","n0"⟩ .mul (.loc ⟨"mul","n1"⟩ 0) (.loc ⟨"mul","n2"⟩ 1))
      (.nat (a*b)) (localQuote.price+localQuote.price+(mulQuote a b).price) :=
    .prim (v:=.nat a) (w:=.nat b) (.loc rfl) (.loc rfl)
  exact ⟨_,h,pair_add_le (pair_refl (R 2)) (mulQ_bound D a b ha hb)⟩
theorem mmul_bound (D a b n:Nat) (hD:3≤D) (ha:bits a≤D)(hb:bits b≤D)(hn:bits n≤D) :
    Bounded prog [.nat a,.nat b,.nat n] Generated.body_mmul (.nat (a*b%n)) (MM D) := by
  unfold Generated.body_mmul
  have h:Big prog [.nat a,.nat b,.nat n]
      (.get ⟨"mmul","n0"⟩ (.prim ⟨"mmul","n1"⟩ .divmod
          (.prim ⟨"mmul","n2"⟩ .mul (.loc ⟨"mmul","n3"⟩ 0) (.loc ⟨"mmul","n4"⟩ 1))
          (.loc ⟨"mmul","n5"⟩ 2)) (.lit ⟨"mmul","n6"⟩ (.nat 1)))
      (.nat (a*b%n))
      (localQuote.price+localQuote.price+(mulQuote a b).price+localQuote.price+
        (divmodQuote (a*b) n).price+literalQuote.price+⟨3,0⟩) :=
    .get (v:=divmodOf (a*b) n) (w:=.nat 1) (.prim (v:=.nat (a*b)) (w:=.nat n) (.prim (v:=.nat a) (w:=.nat b) (.loc rfl) (.loc rfl)) (.loc rfl)) .lit
  refine ⟨_,h,?_⟩
  have hm:=mulQ_bound D a b ha hb
  have hd:=divQ_bound D (a*b) n (by omega) (mul_bits D a b ha hb) hn
  constructor <;> simp [MM,R,Quote.price,localQuote,literalQuote,Quote.known,Pair.add_W,Pair.add_C] <;>
    have hmw:=hm.1 <;> have hmc:=hm.2 <;> have hdw:=hd.1 <;> have hdc:=hd.2 <;> simp only [Quote.price] at hmw hmc hdw hdc <;> omega
end LoomE4.Cost.Numeric
