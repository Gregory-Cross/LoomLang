import Graph692Candidate
import HeightNat692
namespace LoomE4.Poly692Candidate
open LoomE4.Poly682.Height692 LoomE4.Poly682.Main LoomE4.Poly682.Guards LoomE4.Poly682.Arithmetic
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

theorem height_value (u V d:Nat):
    program.value 17 [.nat u,.nat V,.nat d]=some (.nat (heightNat u V d)):=by
 induction d generalizing u V with
 | zero=>
   rw [value_plain (d:=def_heightNat) rfl rfl]
   simp [body_heightNat,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,heightNat]
 | succ d ih=>
   rw [value_plain (d:=def_heightNat) rfl rfl]
   simp [body_heightNat,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,heightNat,ih]
#print axioms height_value
end LoomE4.Poly692Candidate
