import FractionDivide647
namespace LoomE4.Fraction647
open FractionGraph647 FractionSigned647
open Signed641 (S)
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000

def gcdCost (a b:Nat):Pair :=
 if h:b=0 then U 3+cmpP b 0
 else U 10+cmpP b 0+divP a b+gcdCost b (a%b)
termination_by b
decreasing_by exact Nat.mod_lt _ (Nat.pos_of_ne_zero h)

macro "frac_price" : tactic => `(tactic| apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,U,Quote.price,localQuote,literalQuote,callQuote,Quote.known,K,cmpP,addP,subP,mulP,divP,getEvent,divmodOf,show bits 0=1 by decide,show bits 1=1 by decide] <;> omega)

theorem gcd_body (a b:Nat):
 Computes program [.nat a,.nat b] body_gcdNat (.nat (Nat.gcd a b)) (gcdCost a b) := by
 by_cases h:b=0
 · subst b
   rw [Nat.gcd_zero_right,gcdCost]
   simp only [dif_pos rfl,body_gcdNat]
   refine Computes.cast (computes_caseOf (computes_compare (computes_loc rfl) computes_lit) rfl (computes_loc rfl)) ?_
   frac_price
 · have ih:=gcd_body b (a%b)
   have gcdEq:Nat.gcd a b=Nat.gcd b (a%b):=by
     rw [Nat.gcd_comm a b,Nat.gcd_rec b a,Nat.gcd_comm (a%b) b]
   rw [gcdEq,gcdCost]
   simp only [dif_neg h,body_gcdNat]
   refine Computes.cast
      (computes_caseOf
        (env':=[.nat a,.nat b])
        (e':=.call ⟨"gcdNat","s5"⟩ 10 [.loc ⟨"gcdNat","s6"⟩ 1,.get ⟨"gcdNat","s7"⟩ (.prim ⟨"gcdNat","s8"⟩ .divmod (.loc ⟨"gcdNat","s9"⟩ 0) (.loc ⟨"gcdNat","s10"⟩ 1)) (.lit ⟨"gcdNat","s11"⟩ (.nat 1))])
        (computes_compare (computes_loc rfl) computes_lit) ?_
        (computes_call (obtains_two (computes_loc rfl) (computes_get (computes_divmod (computes_loc rfl) (computes_loc rfl)) computes_lit)) rfl rfl ih)) ?_
   · simp [analyse,orderOf,order,Value.empty,h,findArm]
   · frac_price
termination_by b
decreasing_by exact Nat.mod_lt _ (Nat.pos_of_ne_zero h)

def fenc (n:S)(d:Nat):Value := .tuple [enc n,.nat d]
def normNum (n:S)(d:Nat):S := (Signed641.dividePositive n (Nat.gcd (Signed641.abs n) d)).1
def normDen (n:S)(d:Nat):Nat := d/(Nat.gcd (Signed641.abs n) d)
def normV (n:S)(d:Nat):Value:=fenc (normNum n d) (normDen n d)
def normCost (n:S)(d:Nat):Pair :=
 let g:=Nat.gcd (Signed641.abs n) d
 U 17+absCost+gcdCost (Signed641.abs n) d+divideCost n g+divP d g+(tupleQuote [enc (normNum n d),.nat (normDen n d)]).price

theorem norm_body (n:S)(d:Nat):Computes program [enc n,.nat d] body_normalizeFrac (normV n d) (normCost n d) := by
 unfold body_normalizeFrac normV fenc normNum normDen
 refine Computes.cast (computes_let
    (computes_call (obtains_two (computes_call (obtains_one (computes_loc rfl)) rfl rfl (abs_body n)) (computes_loc rfl)) rfl rfl (gcd_body (Signed641.abs n) d))
    (computes_tup (obtains_two
       (computes_get (computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl (divide_body n (Nat.gcd (Signed641.abs n) d))) computes_lit)
       (computes_get (computes_divmod (computes_loc rfl) (computes_loc rfl)) computes_lit)))) ?_
 simp only [normCost,normNum,normDen,absCost,divideOut]
 frac_price

#print axioms gcd_body
#print axioms norm_body
end LoomE4.Fraction647
