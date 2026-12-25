import Shelf.Planar.Program
import ExactBody11
namespace LoomE3.ExactPlan672
open ExactBody672
open ShelfPlanar
def price11 (x:Value)(fuel:Nat):Option (Value×Pair):=
 (close program 256 fuel program.entry [x]).map fun (v,p)=>(v,entryQuote.price+p)
theorem price11_sound {x fuel v p}(h:price11 x fuel=some (v,p)):Returns program x v p:=by
 unfold price11 at h
 cases h0:close program 256 fuel program.entry [x] with
 | none=>simp [h0] at h
 | some y=>
   rcases y with ⟨w,q⟩
   simp [h0] at h
   rcases h with ⟨rfl,rfl⟩
   obtain ⟨d,e,hd,he,hc⟩:=close_sound program 256 fuel program.entry [x] w q h0
   have hmain:program.defs[program.entry]?=some checkDef:=rfl
   rw [hmain] at hd
   cases hd
   have hb:checkBody=e:=by simpa [checkDef] using he
   subst e
   exact program_returns_whole hmain rfl hc
#print axioms price11_sound
end LoomE3.ExactPlan672
