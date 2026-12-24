import Init
namespace Signed641

inductive S where
  | pos : Nat → S
  | neg : Nat → S
  deriving DecidableEq

def Good : S → Prop
  | .pos _ => True
  | .neg n => 0 < n

def value : S → Int
  | .pos n => (n : Int)
  | .neg n => -(n : Int)

def fromNat (n:Nat) : S := .pos n
def negative (n:Nat) : S := if n=0 then .pos 0 else .neg n
def negate : S → S
  | .pos n => negative n
  | .neg n => fromNat n
def abs : S → Nat
  | .pos n | .neg n => n
def difference (a b:Nat) : S := if a<b then negative (b-a) else fromNat (a-b)
def add : S → S → S
  | .pos a,.pos b => fromNat (a+b)
  | .pos a,.neg b => difference a b
  | .neg a,.pos b => difference b a
  | .neg a,.neg b => negative (a+b)
def subtract (a b:S) : S := add a (negate b)
def multiply : S → S → S
  | .pos a,.pos b => fromNat (a*b)
  | .pos a,.neg b => negative (a*b)
  | .neg a,.pos b => negative (a*b)
  | .neg a,.neg b => fromNat (a*b)
def orderNat (a b:Nat) : Nat := if a<b then 0 else if a=b then 1 else 2
def compare : S → S → Nat
  | .pos a,.pos b => orderNat a b
  | .pos _,.neg _ => 2
  | .neg _,.pos _ => 0
  | .neg a,.neg b => orderNat b a
def orderInt (a b:Int) : Nat := if a<b then 0 else if a=b then 1 else 2
def dividePositive (x:S)(d:Nat) : S × Nat :=
  match x with
  | .pos n => (fromNat (n/d), n%d)
  | .neg n =>
    let q:=n/d
    let r:=n%d
    if r=0 then (negative q,0) else (negative (q+1),d-r)

@[simp] theorem fromNat_good (n) : Good (fromNat n) := trivial
@[simp] theorem fromNat_value (n) : value (fromNat n) = (n:Int) := rfl
@[simp] theorem negative_good (n) : Good (negative n) := by
  unfold negative
  split <;> simp_all [Good] <;> omega
@[simp] theorem negative_value (n) : value (negative n) = -(n:Int) := by
  unfold negative
  split <;> simp_all [value]
theorem canonical_unique (a b:S)(ha:Good a)(hb:Good b)(h:value a=value b):a=b := by
  cases a <;> cases b <;> simp_all [Good,value] <;> omega
theorem canonical_exists (z:Int) : ∃ a:S, Good a ∧ value a=z := by
  cases z with
  | ofNat n => exact ⟨.pos n,trivial,rfl⟩
  | negSucc n => refine ⟨.neg (n+1),by simp [Good],?_⟩; rfl
theorem negate_good (a:S):Good (negate a) := by cases a <;> simp [negate]
theorem negate_value (a:S): value (negate a) = -value a := by cases a <;> simp only [negate,negative_value,fromNat_value] <;> simp [value]
theorem abs_value (a:S):abs a=(value a).natAbs := by cases a <;> simp [abs,value]
theorem difference_good (a b:Nat):Good (difference a b) := by unfold difference; split <;> simp
theorem difference_value (a b:Nat):value (difference a b)=(a:Int)-(b:Int) := by
  unfold difference
  split <;> simp <;> omega
theorem add_good (a b:S):Good (add a b) := by cases a <;> cases b <;> simp [add,difference_good]
theorem add_value (a b:S):value (add a b)=value a+value b := by
  cases a <;> cases b <;> simp only [add,fromNat_value,negative_value,difference_value] <;> simp [value] <;> omega
theorem subtract_good (a b:S):Good (subtract a b) := by simp [subtract,add_good]
theorem subtract_value (a b:S):value (subtract a b)=value a-value b := by
  rw [subtract,add_value,negate_value]; omega
theorem multiply_good (a b:S):Good (multiply a b) := by cases a <;> cases b <;> simp [multiply]
theorem multiply_value (a b:S):value (multiply a b)=value a*value b := by
  cases a <;> cases b <;> simp only [multiply,fromNat_value,negative_value] <;> simp [value,Int.neg_mul,Int.mul_neg]
theorem compare_value (a b:S)(ha:Good a)(hb:Good b):compare a b=orderInt (value a) (value b) := by
  cases a with
  | pos a =>
    cases b with
    | pos b =>
      have he : ((a:Int)=(b:Int)) ↔ a=b := by omega
      simp [compare,orderNat,orderInt,value,he]
    | neg b =>
      have hb' : 0<b := hb
      have h1 : ¬ (a:Int)< -(b:Int) := by omega
      have h2 : (a:Int) ≠ -(b:Int) := by omega
      simp [compare,orderInt,value,h1,h2]
  | neg a =>
    cases b with
    | pos b =>
      have ha' : 0<a := ha
      have h1 : -(a:Int)<(b:Int) := by omega
      simp [compare,orderInt,value,h1]
    | neg b =>
      have h1 : (-(a:Int)< -(b:Int)) ↔ b<a := by omega
      have h2 : (-(a:Int)= -(b:Int)) ↔ b=a := by omega
      simp [compare,orderNat,orderInt,value,h1,h2,eq_comm]
theorem divide_good (x:S)(d:Nat):Good (dividePositive x d).1 := by
  cases x <;> simp [dividePositive]; split <;> simp
theorem positive_nat_identity (n d:Nat):
    ((n/d:Nat):Int)*(d:Int)+((n%d:Nat):Int)=(n:Int) := by
  have h := Nat.mod_add_div n d
  have hh : ((n%d + d*(n/d):Nat):Int) = (n:Int) := by rw [h]
  rw [← Int.ofNat_add_out,← Int.ofNat_mul_out] at hh
  rw [Int.mul_comm] at hh
  omega
theorem divide_identity (x:S)(d:Nat)(hd:0<d):
    value (dividePositive x d).1*(d:Int)+((dividePositive x d).2:Int)=value x ∧
      (dividePositive x d).2<d := by
  cases x with
  | pos n =>
    change value (fromNat (n/d))*(d:Int)+((n%d:Nat):Int)=(n:Int) ∧ n%d<d
    exact ⟨by rw [fromNat_value,positive_nat_identity],Nat.mod_lt n hd⟩
  | neg n =>
    unfold dividePositive
    dsimp only
    have em := positive_nat_identity n d
    have hr : n%d<d := Nat.mod_lt n hd
    split
    next h =>
      change value (negative (n/d))*(d:Int)+(0:Int)= -(n:Int) ∧ 0<d
      rw [negative_value]
      have hr0 : ((n%d:Nat):Int)=0 := by rw [h];rfl
      rw [hr0,Int.add_zero] at em
      constructor
      · rw [Int.neg_mul,em]; simp
      · exact hd
    next h =>
      change value (negative (n/d+1))*(d:Int)+((d-n%d:Nat):Int)= -(n:Int) ∧ d-n%d<d
      rw [negative_value,Int.neg_mul,Int.natCast_add,Int.add_mul,Int.ofNat_sub (by omega)]
      constructor
      · simp only [Int.ofNat_one,Int.one_mul]; omega
      · omega
theorem divide_value (x:S)(d:Nat)(hd:0<d):
    value (dividePositive x d).1 = value x / (d:Int) ∧
    ((dividePositive x d).2:Int) = value x % (d:Int) := by
  obtain ⟨he,hr⟩ := divide_identity x d hd
  have hp : (0:Int)<d := by omega
  have h0 : (d:Int)≠0 := by omega
  have hn : 0≤((dividePositive x d).2:Int) := by omega
  have hlt : (((dividePositive x d).2:Nat):Int)<(d:Int) := by omega
  constructor
  · rw [←he,Int.mul_add_ediv_right _ _ h0,Int.ediv_eq_zero_of_lt hn hlt,Int.add_zero]
  · rw [←he,Int.mul_add_emod_self_right,Int.emod_eq_of_lt hn hlt]

#print axioms canonical_unique
#print axioms canonical_exists
#print axioms negate_value
#print axioms abs_value
#print axioms add_good
#print axioms add_value
#print axioms subtract_good
#print axioms subtract_value
#print axioms multiply_good
#print axioms multiply_value
#print axioms compare_value
#print axioms divide_good
#print axioms divide_identity
#print axioms divide_value
end Signed641
