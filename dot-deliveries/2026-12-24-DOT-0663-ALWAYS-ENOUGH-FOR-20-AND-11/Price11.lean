import ExactClose646
import Shelf.Planar.Program
namespace LoomE3.ExactPlan663
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
open Exact646
open ShelfPlanar
def price11 (x:Value)(fuel:Nat):Option (Value×Pair):=
 (close program exactTariff 100 fuel program.entry [x]).map fun (v,b)=>(v,entryQuote.price+b)
theorem price11_sound {x fuel v b}(h:price11 x fuel=some (v,b)):
 Returns program x v b:=by
 unfold price11 at h
 cases hh:close program exactTariff 100 fuel program.entry [x] with
 | none=>simp [hh] at h
 | some u=>
   rcases u with ⟨w,c⟩
   simp [hh] at h
   rcases h with ⟨rfl,rfl⟩
   obtain ⟨d,e,env,hd,hsel,q,hq,hc⟩:=close_sound program exactTariff exactOK 100 fuel program.entry [x] w c hh
   have hdef:program.defs[program.entry]?=some checkDef:=rfl
   rw [hdef] at hd
   cases hd
   rcases hsel with ⟨he,rfl⟩|⟨rs,he,hm⟩
   · have ee:checkBody=e:=by simpa [checkDef] using he
     subst e
     rw [←hc]; exact program_returns_whole hdef rfl hq
   · simp [checkDef] at he
#print axioms price11_sound
end LoomE3.ExactPlan663
