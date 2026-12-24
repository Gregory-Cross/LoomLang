import Ramsey20
import ExactBody20
namespace LoomE4.Ramsey668
open ExactBody668
def price20 (x:Value)(fuel:Nat):Option (Value×Pair):=
 (close program 256 fuel program.entry [x]).map fun (v,p)=>(v,entryQuote.price+p)
theorem price20_sound {x fuel v p}(h:price20 x fuel=some (v,p)):Returns program x v p:=by
 unfold price20 at h
 cases h0:close program 256 fuel program.entry [x] with
 | none=>simp [h0] at h
 | some y=>
   rcases y with ⟨w,q⟩
   simp [h0] at h
   rcases h with ⟨rfl,rfl⟩
   obtain ⟨d,e,hd,he,hc⟩:=close_sound program 256 fuel program.entry [x] w q h0
   have hmain:program.defs[program.entry]?=some mainDef:=rfl
   rw [hmain] at hd
   cases hd
   have hb:mainBody=e:=by simpa [mainDef] using he
   subst e
   exact program_returns_whole hmain rfl hc
#print axioms price20_sound
end LoomE4.Ramsey668
