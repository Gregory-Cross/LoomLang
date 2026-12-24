import ExactClose646
import Shelf.Code.Program
namespace LoomE3.ExactCode646
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
open Exact646
open ShelfCode
def row (xs:List Nat):Value:=.tuple (xs.map Value.nat)
def rows (xs:List (List Nat)):Value:=.tuple (xs.map row)
def question (n:Nat)(G:List (List Nat))(d:Nat)(coef word:List Nat)(lower:List (List Nat)):Value:=
 .tuple [.nat n,rows G,.nat d,.nat 0,rows [coef,word],rows lower]
def plainPrice (x:Value)(fuel:Nat):Option (Value×Pair):=
 (close program exactTariff 100 fuel program.entry [x]).map fun (v,b)=>(v,entryQuote.price+b)
theorem plainPrice_sound {x fuel v b}(h:plainPrice x fuel=some (v,b)):
 Returns program x v b:=by
 unfold plainPrice at h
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
#print axioms plainPrice_sound
end LoomE3.ExactCode646
