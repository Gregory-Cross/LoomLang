import NumericTariffs581
namespace LoomE4.Cost581.Numeric
set_option maxHeartbeats 2000000
def Tlength (D:Nat) : Pair := ⟨D+1,D⟩
def Tget (D:Nat) : Pair := ⟨D+2,0⟩
def Tadd (D:Nat) : Pair := ⟨5*D+3+4*bits (2*(2*D+2)),D⟩
theorem compare_any_bound (D:Nat) (x y:Value) (hD:3≤D) (hx:x.h≤D) (hy:y.h≤D) :
    (primEvent .compare x y).1.price≤Tcmp D := by
  cases x <;> cases y
  case nat.nat a b => exact cmp_bound D a b hx hy
  all_goals constructor <;> simp [primEvent,wrongQuote,Quote.price,Quote.known,Value.h,Tcmp] at * <;> omega
theorem length_bound (D:Nat) (v:Value) (hD:3≤D) (hv:v.h≤D)
    (hl:∀ vs,v=.tuple vs→bits vs.length≤D) :
    (lengthEvent v).1.price≤Tlength D := by
  cases v with
  | nat n => constructor <;> simp [lengthEvent,Quote.price,Quote.known,Value.h,Tlength] at * <;> omega
  | tuple vs =>
    have hh:=hl vs rfl
    constructor <;> simp [lengthEvent,Quote.price,Quote.known,Tlength] <;> omega
  | case c j v => constructor <;> simp [lengthEvent,Quote.price,Quote.known,Value.h,Tlength] at * <;> omega
theorem get_tuple_bound (D:Nat) (vs:List Value) (i:Value) (hD:3≤D) (hi:i.h≤D) :
    (getEvent (.tuple vs) i).1.price≤Tget D := by
  cases i with
  | nat n =>
    cases hh:vs[n]? <;> constructor <;> simp [getEvent,hh,Quote.price,Quote.known,Value.h,Tget] at * <;> omega
  | tuple ts => constructor <;> simp [getEvent,Quote.price,Quote.known,Value.h,Tget] at * <;> omega
  | case c j v => constructor <;> simp [getEvent,Quote.price,Quote.known,Value.h,Tget] at * <;> omega
theorem add_bound (D a b:Nat) (ha:bits a≤D) (hb:bits b≤D) (hr:bits (a+b)≤D) :
    (addQuote a b).price≤Tadd D := by
  have hp:pw (bits a) (bits b)≤bits (2*(2*D+2)):=bits_mono (by omega)
  constructor <;> simp [addQuote,Quote.price,Tadd] <;> omega
#print axioms compare_any_bound
#print axioms length_bound
#print axioms get_tuple_bound
#print axioms add_bound
end LoomE4.Cost581.Numeric
