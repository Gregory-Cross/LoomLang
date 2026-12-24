import Meaning
namespace LoomE4.Drawer613
theorem typed_eq (P:Program) (f:Nat) (name:String) (a b:Nat)
    (hd:P.defs[f]?=some (def_eq name)) :
    P.value f [.nat a,.nat b]=some (yes (if a=b then 1 else 0)) :=
  contextual_eq P f name (.nat a) (.nat b) hd
theorem equal_lt (P:Program) (f:Nat) (name:String) (a:Value)
    (hd:P.defs[f]?=some (def_lt name)) :
    P.value f [a,a]=some (binary (fun x y=>yes (if x<y then 1 else 0)) a a) :=
  contextual_lt P f name a a hd
theorem fixed_min (P:Program) (a b:Value)
    (hd:P.defs[0]?=some (def_min "min")) :
    P.value 0 [a,b]=some (binary (fun x y=>yes (min x y)) a b) :=
  contextual_min P 0 "min" a b hd
theorem zero_mul (P:Program) (f:Nat) (name:String) (a:Value)
    (hd:P.defs[f]?=some (def_mul name)) :
    P.value f [a,.nat 0]=some (binary (fun x y=>yes (x*y)) a (.nat 0)) :=
  contextual_mul P f name a (.nat 0) hd
theorem positive_quotient (P:Program) (f:Nat) (name:String) (a b:Nat) (hb:0<b)
    (hd:P.defs[f]?=some (def_quotient name)) :
    P.value f [.nat a,.nat b]=some (yes (a/b)) := by
  rw [contextual_quotient P f name (.nat a) (.nat b) hd]
  simp [binary,Nat.ne_of_gt hb]
theorem low_bit (P:Program) (f:Nat) (name:String) (a:Value)
    (hd:P.defs[f]?=some (def_bit name)) :
    P.value f [a,.nat 0]=some (binary (fun x y=>yes ((x>>>y)&&&1)) a (.nat 0)) :=
  contextual_bit P f name a (.nat 0) hd
#print axioms typed_eq
#print axioms equal_lt
#print axioms fixed_min
#print axioms zero_mul
#print axioms positive_quotient
#print axioms low_bit
end LoomE4.Drawer613
