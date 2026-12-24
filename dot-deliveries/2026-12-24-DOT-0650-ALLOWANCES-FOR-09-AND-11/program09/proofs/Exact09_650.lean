import ExactClose646
import Shelf.Walk.ShortestShelf
namespace LoomE3.WalkExact650
open Exact646 ShortestShelf
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
def nv (xs:List Nat):Value:=.tuple (xs.map Value.nat)
def pv (a b:Nat):Value:=.tuple [.nat a,.nat b]
def pvs (xs:List (Nat×Nat)):Value:=.tuple (xs.map fun (a,b)=>pv a b)
def edge (u v a b:Nat):Value:=.tuple [.nat u,.nat v,pv a b]
def graph (G:List (Nat×Nat×Nat×Nat)):Value:=.tuple (G.map fun (u,v,a,b)=>edge u v a b)
def input (n s t:Nat)(G:List (Nat×Nat×Nat×Nat))(cert:Value):Value:=.tuple [.nat n,.nat s,.nat t,graph G,cert]
def price09 (x:Value):Option (Value×Pair):=
 (close program exactTariff 160 128 program.entry [x]).map fun (v,b)=>(v,entryQuote.price+b)
theorem price09_sound {x v b}(h:price09 x=some (v,b)):Returns program x v b:=by
 unfold price09 at h
 cases hh:close program exactTariff 160 128 program.entry [x] with
 | none=>simp [hh] at h
 | some u=>
   rcases u with ⟨w,c⟩
   simp [hh] at h
   rcases h with ⟨rfl,rfl⟩
   obtain ⟨d,e,env,hd,hsel,q,hq,hc⟩:=close_sound program exactTariff exactOK 160 128 program.entry [x] w c hh
   have hdef:program.defs[program.entry]?=some ⟨"check",1,.plain checkBody⟩:=rfl
   rw [hdef] at hd;cases hd
   rcases hsel with ⟨he,rfl⟩|⟨rs,he,hm⟩
   · have ee:checkBody=e:=by simpa using he
     subst e;rw [←hc];exact program_returns_whole hdef rfl hq
   · simp at he
#print axioms price09_sound
def finite2_right := input 2 1 2 [(1,2,1,0)] (.tuple [.nat 0,nv [1,1],nv [1,1],pvs [(0,0),(1,0)],nv [1]])
#eval price09 finite2_right
def finite2_early := input 2 1 2 [(1,2,1,0)] (.tuple [.nat 0,nv [0,1],nv [1,1],pvs [(0,0),(1,0)],nv [1]])
#eval price09 finite2_early
def finite2_late := input 2 1 2 [(1,2,1,0)] (.tuple [.nat 0,nv [1,1],nv [1,1],pvs [(0,0),(1,0)],nv [0]])
#eval price09 finite2_late
def nopath2_right := input 2 1 2 [(2,1,1,0)] (.tuple [.nat 1,nv [1,0]])
#eval price09 nopath2_right
def nopath2_early := input 2 1 2 [(2,1,1,0)] (.tuple [.nat 1,nv [1,1]])
#eval price09 nopath2_early
def nopath2_late := input 2 1 2 [(2,1,1,0),(1,2,1,0)] (.tuple [.nat 1,nv [1,0]])
#eval price09 nopath2_late
def negative2_right := input 2 1 2 [(1,1,0,1),(1,2,1,0)] (.tuple [.nat 2,.nat 1,nv [],nv [1],nv [2]])
#eval price09 negative2_right
def negative2_early := input 2 1 2 [(1,1,0,1),(1,2,1,0)] (.tuple [.nat 2,.nat 0,nv [],nv [1],nv [2]])
#eval price09 negative2_early
def negative2_late := input 2 1 2 [(1,1,0,1),(1,2,1,0)] (.tuple [.nat 2,.nat 1,nv [],nv [1],nv [0]])
#eval price09 negative2_late
def finite3_right := input 3 1 3 [(1,2,1,0),(2,3,1,0)] (.tuple [.nat 0,nv [1,1,1],nv [1,1,1],pvs [(0,0),(1,0),(2,0)],nv [1,2]])
#eval price09 finite3_right
def finite3_early := input 3 1 3 [(1,2,1,0),(2,3,1,0)] (.tuple [.nat 0,nv [0,1,1],nv [1,1,1],pvs [(0,0),(1,0),(2,0)],nv [1,2]])
#eval price09 finite3_early
def finite3_late := input 3 1 3 [(1,2,1,0),(2,3,1,0)] (.tuple [.nat 0,nv [1,1,1],nv [1,1,1],pvs [(0,0),(1,0),(2,0)],nv [1,1]])
#eval price09 finite3_late
def nopath3_right := input 3 1 3 [(2,3,1,0)] (.tuple [.nat 1,nv [1,0,0]])
#eval price09 nopath3_right
def nopath3_early := input 3 1 3 [(2,3,1,0)] (.tuple [.nat 1,nv [1,0,1]])
#eval price09 nopath3_early
def nopath3_late := input 3 1 3 [(2,3,1,0),(1,3,1,0)] (.tuple [.nat 1,nv [1,0,0]])
#eval price09 nopath3_late
def negative3_right := input 3 1 3 [(1,1,0,1),(1,2,1,0),(2,3,1,0)] (.tuple [.nat 2,.nat 1,nv [],nv [1],nv [2,3]])
#eval price09 negative3_right
def negative3_early := input 3 1 3 [(1,1,0,1),(1,2,1,0),(2,3,1,0)] (.tuple [.nat 2,.nat 0,nv [],nv [1],nv [2,3]])
#eval price09 negative3_early
def negative3_late := input 3 1 3 [(1,1,0,1),(1,2,1,0),(2,3,1,0)] (.tuple [.nat 2,.nat 1,nv [],nv [1],nv [2,2]])
#eval price09 negative3_late
def finite4_right := input 4 1 4 [(1,2,1,0),(2,3,1,0),(3,4,1,0)] (.tuple [.nat 0,nv [1,1,1,1],nv [1,1,1,1],pvs [(0,0),(1,0),(2,0),(3,0)],nv [1,2,3]])
#eval price09 finite4_right
def finite4_early := input 4 1 4 [(1,2,1,0),(2,3,1,0),(3,4,1,0)] (.tuple [.nat 0,nv [0,1,1,1],nv [1,1,1,1],pvs [(0,0),(1,0),(2,0),(3,0)],nv [1,2,3]])
#eval price09 finite4_early
def finite4_late := input 4 1 4 [(1,2,1,0),(2,3,1,0),(3,4,1,0)] (.tuple [.nat 0,nv [1,1,1,1],nv [1,1,1,1],pvs [(0,0),(1,0),(2,0),(3,0)],nv [1,2,1]])
#eval price09 finite4_late
def nopath4_right := input 4 1 4 [(2,3,1,0),(3,4,1,0)] (.tuple [.nat 1,nv [1,0,0,0]])
#eval price09 nopath4_right
def nopath4_early := input 4 1 4 [(2,3,1,0),(3,4,1,0)] (.tuple [.nat 1,nv [1,0,0,1]])
#eval price09 nopath4_early
def nopath4_late := input 4 1 4 [(2,3,1,0),(3,4,1,0),(1,4,1,0)] (.tuple [.nat 1,nv [1,0,0,0]])
#eval price09 nopath4_late
def negative4_right := input 4 1 4 [(1,1,0,1),(1,2,1,0),(2,3,1,0),(3,4,1,0)] (.tuple [.nat 2,.nat 1,nv [],nv [1],nv [2,3,4]])
#eval price09 negative4_right
def negative4_early := input 4 1 4 [(1,1,0,1),(1,2,1,0),(2,3,1,0),(3,4,1,0)] (.tuple [.nat 2,.nat 0,nv [],nv [1],nv [2,3,4]])
#eval price09 negative4_early
def negative4_late := input 4 1 4 [(1,1,0,1),(1,2,1,0),(2,3,1,0),(3,4,1,0)] (.tuple [.nat 2,.nat 1,nv [],nv [1],nv [2,3,2]])
#eval price09 negative4_late
def finite6_right := input 6 1 6 [(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0)] (.tuple [.nat 0,nv [1,1,1,1,1,1],nv [1,1,1,1,1,1],pvs [(0,0),(1,0),(2,0),(3,0),(4,0),(5,0)],nv [1,2,3,4,5]])
#eval price09 finite6_right
def finite6_early := input 6 1 6 [(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0)] (.tuple [.nat 0,nv [0,1,1,1,1,1],nv [1,1,1,1,1,1],pvs [(0,0),(1,0),(2,0),(3,0),(4,0),(5,0)],nv [1,2,3,4,5]])
#eval price09 finite6_early
def finite6_late := input 6 1 6 [(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0)] (.tuple [.nat 0,nv [1,1,1,1,1,1],nv [1,1,1,1,1,1],pvs [(0,0),(1,0),(2,0),(3,0),(4,0),(5,0)],nv [1,2,3,4,1]])
#eval price09 finite6_late
def nopath6_right := input 6 1 6 [(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0)] (.tuple [.nat 1,nv [1,0,0,0,0,0]])
#eval price09 nopath6_right
def nopath6_early := input 6 1 6 [(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0)] (.tuple [.nat 1,nv [1,0,0,0,0,1]])
#eval price09 nopath6_early
def nopath6_late := input 6 1 6 [(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0),(1,6,1,0)] (.tuple [.nat 1,nv [1,0,0,0,0,0]])
#eval price09 nopath6_late
def negative6_right := input 6 1 6 [(1,1,0,1),(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0)] (.tuple [.nat 2,.nat 1,nv [],nv [1],nv [2,3,4,5,6]])
#eval price09 negative6_right
def negative6_early := input 6 1 6 [(1,1,0,1),(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0)] (.tuple [.nat 2,.nat 0,nv [],nv [1],nv [2,3,4,5,6]])
#eval price09 negative6_early
def negative6_late := input 6 1 6 [(1,1,0,1),(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0)] (.tuple [.nat 2,.nat 1,nv [],nv [1],nv [2,3,4,5,2]])
#eval price09 negative6_late
def finite10_right := input 10 1 10 [(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0),(6,7,1,0),(7,8,1,0),(8,9,1,0),(9,10,1,0)] (.tuple [.nat 0,nv [1,1,1,1,1,1,1,1,1,1],nv [1,1,1,1,1,1,1,1,1,1],pvs [(0,0),(1,0),(2,0),(3,0),(4,0),(5,0),(6,0),(7,0),(8,0),(9,0)],nv [1,2,3,4,5,6,7,8,9]])
#eval price09 finite10_right
def finite10_early := input 10 1 10 [(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0),(6,7,1,0),(7,8,1,0),(8,9,1,0),(9,10,1,0)] (.tuple [.nat 0,nv [0,1,1,1,1,1,1,1,1,1],nv [1,1,1,1,1,1,1,1,1,1],pvs [(0,0),(1,0),(2,0),(3,0),(4,0),(5,0),(6,0),(7,0),(8,0),(9,0)],nv [1,2,3,4,5,6,7,8,9]])
#eval price09 finite10_early
def finite10_late := input 10 1 10 [(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0),(6,7,1,0),(7,8,1,0),(8,9,1,0),(9,10,1,0)] (.tuple [.nat 0,nv [1,1,1,1,1,1,1,1,1,1],nv [1,1,1,1,1,1,1,1,1,1],pvs [(0,0),(1,0),(2,0),(3,0),(4,0),(5,0),(6,0),(7,0),(8,0),(9,0)],nv [1,2,3,4,5,6,7,8,1]])
#eval price09 finite10_late
def nopath10_right := input 10 1 10 [(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0),(6,7,1,0),(7,8,1,0),(8,9,1,0),(9,10,1,0)] (.tuple [.nat 1,nv [1,0,0,0,0,0,0,0,0,0]])
#eval price09 nopath10_right
def nopath10_early := input 10 1 10 [(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0),(6,7,1,0),(7,8,1,0),(8,9,1,0),(9,10,1,0)] (.tuple [.nat 1,nv [1,0,0,0,0,0,0,0,0,1]])
#eval price09 nopath10_early
def nopath10_late := input 10 1 10 [(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0),(6,7,1,0),(7,8,1,0),(8,9,1,0),(9,10,1,0),(1,10,1,0)] (.tuple [.nat 1,nv [1,0,0,0,0,0,0,0,0,0]])
#eval price09 nopath10_late
def negative10_right := input 10 1 10 [(1,1,0,1),(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0),(6,7,1,0),(7,8,1,0),(8,9,1,0),(9,10,1,0)] (.tuple [.nat 2,.nat 1,nv [],nv [1],nv [2,3,4,5,6,7,8,9,10]])
#eval price09 negative10_right
def negative10_early := input 10 1 10 [(1,1,0,1),(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0),(6,7,1,0),(7,8,1,0),(8,9,1,0),(9,10,1,0)] (.tuple [.nat 2,.nat 0,nv [],nv [1],nv [2,3,4,5,6,7,8,9,10]])
#eval price09 negative10_early
def negative10_late := input 10 1 10 [(1,1,0,1),(1,2,1,0),(2,3,1,0),(3,4,1,0),(4,5,1,0),(5,6,1,0),(6,7,1,0),(7,8,1,0),(8,9,1,0),(9,10,1,0)] (.tuple [.nat 2,.nat 1,nv [],nv [1],nv [2,3,4,5,6,7,8,9,2]])
#eval price09 negative10_late
end LoomE3.WalkExact650
