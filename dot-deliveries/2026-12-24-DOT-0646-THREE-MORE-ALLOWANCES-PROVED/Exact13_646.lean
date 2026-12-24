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
def sample := question 3 [[1,1,1]] 3 [1] [1,1,1] [[0,0,0],[1,1,1]]
def wrong := question 3 [[1,1,1]] 4 [1] [1,1,1] [[0,0,0],[1,1,1]]
#eval plainPrice sample 64
#eval plainPrice wrong 64
theorem sample_ok : plainPrice sample 64 = some (.case ⟨"code",4⟩ 0 .empty,⟨4115,256⟩):=rfl
theorem wrong_ok : plainPrice wrong 64 = some (.case truth 0 .empty,⟨2293,143⟩):=rfl
def panel1_right := question 3 [[1, 1, 1]] 3 [1] [1, 1, 1] [[0, 0, 0], [1, 1, 1]]
#eval plainPrice panel1_right 64
def panel1_wrong := question 3 [[1, 1, 1]] 4 [1] [1, 1, 1] [[0, 0, 0], [1, 1, 1]]
#eval plainPrice panel1_wrong 64
def panel2_right := question 3 [[1, 0, 0], [0, 1, 0]] 1 [1, 0] [1, 0, 0] [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0]]
#eval plainPrice panel2_right 64
def panel2_wrong := question 3 [[1, 0, 0], [0, 1, 0]] 2 [1, 0] [1, 0, 0] [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0]]
#eval plainPrice panel2_wrong 64
def panel3_right := question 3 [[1, 0, 0], [0, 1, 0], [0, 0, 1]] 1 [1, 0, 0] [1, 0, 0] [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]]
#eval plainPrice panel3_right 64
def panel3_wrong := question 3 [[1, 0, 0], [0, 1, 0], [0, 0, 1]] 2 [1, 0, 0] [1, 0, 0] [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]]
#eval plainPrice panel3_wrong 64
def panel4_right := question 4 [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]] 1 [1, 0, 0, 0] [1, 0, 0, 0] [[0, 0, 0, 0], [1, 0, 0, 0], [0, 1, 0, 0], [1, 1, 0, 0], [0, 0, 1, 0], [1, 0, 1, 0], [0, 1, 1, 0], [1, 1, 1, 0], [0, 0, 0, 1], [1, 0, 0, 1], [0, 1, 0, 1], [1, 1, 0, 1], [0, 0, 1, 1], [1, 0, 1, 1], [0, 1, 1, 1], [1, 1, 1, 1]]
#eval plainPrice panel4_right 64
def panel4_wrong := question 4 [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]] 2 [1, 0, 0, 0] [1, 0, 0, 0] [[0, 0, 0, 0], [1, 0, 0, 0], [0, 1, 0, 0], [1, 1, 0, 0], [0, 0, 1, 0], [1, 0, 1, 0], [0, 1, 1, 0], [1, 1, 1, 0], [0, 0, 0, 1], [1, 0, 0, 1], [0, 1, 0, 1], [1, 1, 0, 1], [0, 0, 1, 1], [1, 0, 1, 1], [0, 1, 1, 1], [1, 1, 1, 1]]
#eval plainPrice panel4_wrong 64
def panel5_right := question 5 [[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 1, 0], [0, 0, 0, 0, 1]] 1 [1, 0, 0, 0, 0] [1, 0, 0, 0, 0] [[0, 0, 0, 0, 0], [1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [1, 1, 0, 0, 0], [0, 0, 1, 0, 0], [1, 0, 1, 0, 0], [0, 1, 1, 0, 0], [1, 1, 1, 0, 0], [0, 0, 0, 1, 0], [1, 0, 0, 1, 0], [0, 1, 0, 1, 0], [1, 1, 0, 1, 0], [0, 0, 1, 1, 0], [1, 0, 1, 1, 0], [0, 1, 1, 1, 0], [1, 1, 1, 1, 0], [0, 0, 0, 0, 1], [1, 0, 0, 0, 1], [0, 1, 0, 0, 1], [1, 1, 0, 0, 1], [0, 0, 1, 0, 1], [1, 0, 1, 0, 1], [0, 1, 1, 0, 1], [1, 1, 1, 0, 1], [0, 0, 0, 1, 1], [1, 0, 0, 1, 1], [0, 1, 0, 1, 1], [1, 1, 0, 1, 1], [0, 0, 1, 1, 1], [1, 0, 1, 1, 1], [0, 1, 1, 1, 1], [1, 1, 1, 1, 1]]
#eval plainPrice panel5_right 64
def panel5_wrong := question 5 [[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 1, 0], [0, 0, 0, 0, 1]] 2 [1, 0, 0, 0, 0] [1, 0, 0, 0, 0] [[0, 0, 0, 0, 0], [1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [1, 1, 0, 0, 0], [0, 0, 1, 0, 0], [1, 0, 1, 0, 0], [0, 1, 1, 0, 0], [1, 1, 1, 0, 0], [0, 0, 0, 1, 0], [1, 0, 0, 1, 0], [0, 1, 0, 1, 0], [1, 1, 0, 1, 0], [0, 0, 1, 1, 0], [1, 0, 1, 1, 0], [0, 1, 1, 1, 0], [1, 1, 1, 1, 0], [0, 0, 0, 0, 1], [1, 0, 0, 0, 1], [0, 1, 0, 0, 1], [1, 1, 0, 0, 1], [0, 0, 1, 0, 1], [1, 0, 1, 0, 1], [0, 1, 1, 0, 1], [1, 1, 1, 0, 1], [0, 0, 0, 1, 1], [1, 0, 0, 1, 1], [0, 1, 0, 1, 1], [1, 1, 0, 1, 1], [0, 0, 1, 1, 1], [1, 0, 1, 1, 1], [0, 1, 1, 1, 1], [1, 1, 1, 1, 1]]
#eval plainPrice panel5_wrong 64
theorem sample_checked : Returns program sample (.case ⟨"code",4⟩ 0 .empty) ⟨4115,256⟩ := plainPrice_sound sample_ok
theorem wrong_checked : Returns program wrong (.case truth 0 .empty) ⟨2293,143⟩ := plainPrice_sound wrong_ok
#print axioms sample_checked
#print axioms wrong_checked
end LoomE3.ExactCode646
