import Shelf.Poly.IntList
namespace LoomE3.Poly12.IntList

/-- Zero padding is extensional, never a new leading coefficient. -/
def coeffZ : List Int → Nat → Int
  | [],_ => 0
  | a::_,0 => a
  | _::as,n+1 => coeffZ as n

theorem coeff_consP (a : Int) (as : List Int) (i : Nat) :
    coeffZ (consP a as) i = coeffZ (a::as) i := by
  cases as with
  | nil => by_cases h:a=0 <;> cases i <;> simp [consP,h,coeffZ]
  | cons b bs => rfl

theorem coeff_addP (a b : List Int) (i : Nat) :
    coeffZ (addP a b) i = coeffZ a i + coeffZ b i := by
  induction a generalizing b i with
  | nil => simp [addP,coeffZ]
  | cons x xs ih =>
    cases b with
    | nil => simp [addP,coeffZ]
    | cons y ys =>
      rw [addP,coeff_consP]
      cases i <;> simp [coeffZ,ih]

theorem coeff_scaleP (b : Int) (a : List Int) (i : Nat) :
    coeffZ (scaleP b a) i = coeffZ a i * b := by
  induction a generalizing i with
  | nil => simp [scaleP,coeffZ]
  | cons x xs ih =>
    by_cases h : b=0
    · simp [scaleP,h,coeffZ]
    · cases i <;> simp [scaleP,h,coeffZ,ih]

def convZ : List Int → List Int → Nat → Int
  | [],_,_ => 0
  | a::as,b,0 => a*coeffZ b 0
  | a::as,b,i+1 => a*coeffZ b (i+1)+convZ as b i

theorem convZ_nil (a : List Int) (i : Nat) : convZ a [] i=0 := by
  induction a generalizing i with
  | nil => rfl
  | cons c cs ih => cases i <;> simp [convZ,coeffZ,ih]

theorem coeff_mulP (a b : List Int) (i : Nat) :
    coeffZ (mulP a b) i=convZ a b i := by
  induction a generalizing b i with
  | nil => rfl
  | cons c cs ih =>
    cases b with
    | nil => simp [mulP,coeffZ,convZ_nil]
    | cons d ds =>
      rw [mulP,coeff_addP,coeff_scaleP,coeff_consP]
      cases i <;> simp [coeffZ,convZ,ih,Int.mul_comm]

/-- Integer evaluation is useful for the shift proof; the modular proof separately
uses coefficientwise congruence, not evaluation at finitely many field points. -/
def evalZ (x : Int) : List Int → Int
  | [] => 0
  | a::as => a+x*evalZ x as

theorem eval_consP (x a : Int) (as : List Int) :
    evalZ x (consP a as) = a+x*evalZ x as := by
  cases as with
  | nil => by_cases h:a=0 <;> simp [consP,h,evalZ]
  | cons b bs => rfl

theorem eval_addP (x : Int) (a b : List Int) :
    evalZ x (addP a b) = evalZ x a + evalZ x b := by
  induction a generalizing b with
  | nil => simp [addP,evalZ]
  | cons c cs ih =>
    cases b with
    | nil => simp [addP,evalZ]
    | cons d ds =>
      rw [addP,eval_consP,ih]
      simp only [evalZ,Int.mul_add]
      ac_rfl

theorem eval_scaleP (x b : Int) (a : List Int) :
    evalZ x (scaleP b a) = evalZ x a * b := by
  induction a with
  | nil => simp [scaleP,evalZ]
  | cons c cs ih =>
    by_cases h : b=0
    · simp [scaleP,h,evalZ]
    · simp only [scaleP,h,ite_false,evalZ,ih,Int.add_mul]
      ac_rfl

theorem eval_mulP (x : Int) (a b : List Int) :
    evalZ x (mulP a b) = evalZ x a * evalZ x b := by
  induction a generalizing b with
  | nil => simp [mulP,evalZ]
  | cons c cs ih =>
    cases b with
    | nil => simp [mulP,evalZ]
    | cons d ds =>
      rw [mulP,eval_addP,eval_scaleP,eval_consP,ih]
      simp only [evalZ,Int.zero_add,Int.add_mul,Int.mul_add]
      ac_rfl

theorem eval_shiftP (x : Int) (a : List Int) :
    evalZ x (shiftP a) = evalZ (x+1) a := by
  induction a with
  | nil => rfl
  | cons c cs ih =>
    rw [shiftP,eval_addP,eval_consP,eval_mulP,ih]
    simp only [evalZ,Int.mul_zero,Int.add_zero,Int.mul_one]
    rw [Int.add_comm 1 x]

#print axioms coeff_mulP
#print axioms coeff_addP
#print axioms coeff_scaleP
#print axioms eval_mulP
#print axioms eval_shiftP
end LoomE3.Poly12.IntList
