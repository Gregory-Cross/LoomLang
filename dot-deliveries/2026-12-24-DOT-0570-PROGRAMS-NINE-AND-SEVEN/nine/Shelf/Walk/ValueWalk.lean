import Shelf.Walk.ValueArrays
namespace LoomE3.ShortestShelf
open Edges CertifiedWalk
open scoped Classical
set_option maxRecDepth 30000
set_option linter.unusedSimpArgs false

def mathEdge (e : Edges.Edge) : CertifiedWalk.Edge := ⟨e.u,e.v,(↑e.a : Int)-(↑e.b : Int)⟩
def followIds (G:List Edges.Edge) : List Nat → Nat → Nat → Nat → Option (Nat×Nat×Nat)
  | [], c, a, b => some (c,a,b)
  | j::ids,c,a,b => if isVertex G.length j then
      match G[j-1]? with
      | none => none
      | some e => if e.u=c then followIds G ids e.v (a+e.a) (b+e.b) else none
    else none

def followValue : Option (Nat×Nat×Nat) → Value
  | none => Edges.no
  | some (c,a,b) => .tuple [.nat c,.nat a,.nat b]

theorem walk_value (G:List Edges.Edge) (ids:List Nat) (i c a b:Nat) (hi:i≤ids.length) :
    program.value 24 [.tuple (G.map Edges.Edge.value),.nat G.length,maskVal ids,.nat ids.length,.nat i,.nat c,.nat a,.nat b] =
    some (followValue (followIds G (ids.drop i) c a b)) := by
  rw [walk_def,walkBody]
  by_cases h:i<ids.length
  · have hid:=get_nat_map h
    simp only [ev,evs,evArms,evElse,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,primEvent,orderOf,order,h,ite_true,truth,hid,vertex_value]
    rw [List.drop_eq_getElem_cons h]
    by_cases hj:isVertex G.length ids[i]=true
    · have hbounds : 1≤ids[i] ∧ ids[i]≤G.length := by simpa [isVertex] using hj
      have hjg:ids[i]-1<G.length:=by omega
      let e:=G[ids[i]-1]'hjg
      have hg:=graph_get (G:=G) hjg
      have hr:=walk_value G ids (i+1) e.v (a+e.a) (b+e.b) (by omega)
      have heq:G[ids[i]-1]?=some e:=List.getElem?_eq_getElem hjg
      simp only [hj,Edges.bool,Value.empty,Bool.toNat_true,Option.bind_some,Choice.mk.injEq,ite_true,ite_false,reduceCtorEq,evArms,hg,
        Edges.Edge.value,get_first,get_second,get_nat,eq_value]
      cases hb:e.u==c
      · have hne:G[ids[i]-1].u≠c:=by simpa only [e] using (show e.u≠c from by simpa using hb)
        simp [hb,hne,followIds,followValue,hj,heq,Edges.bool,Value.empty,truth,e,eq_value,Edges.no]
      · have he:e.u=c:=by simpa using hb
        simp [hb,he,followIds,followValue,hj,heq,Edges.bool,Value.empty,truth,e,hr,Edges.Edge.value,get_nat,add_nat,eq_value]
    · have hn:isVertex G.length ids[i]=false:=Bool.eq_false_iff.mpr hj
      simp [hn,followIds,followValue,Edges.bool,Value.empty,truth,Edges.no]
  · have he:i=ids.length:=by omega
    subst i
    simp [ev,evs,evArms,evElse,primEvent,orderOf,order,Edges.bool,Value.empty,followIds,followValue,truth]
termination_by ids.length-i

theorem bounded_value (G:List Edges.Edge) (ids:List Nat) (lim s:Nat) :
    program.value 1 [.tuple (G.map Edges.Edge.value),.nat G.length,maskVal ids,.nat lim,.nat s] =
    some (if ids.length≤lim then followValue (followIds G ids s 0 0) else Edges.no) := by
  rw [boundedWalk_def,boundedWalkBody]
  have hr:=walk_value G ids 0 s 0 0 (by omega)
  by_cases h:ids.length≤lim
  · simp [ev,evs,evArms,evElse,maskVal,len_tuple,le_value,Edges.bool,Value.empty,truth,h] 
    simpa [maskVal] using hr
  · simp [ev,evs,evArms,evElse,maskVal,len_tuple,le_value,Edges.bool,Value.empty,truth,h,Edges.no]

theorem follow_sound (G:List Edges.Edge) (ids:List Nat) (c a b t x y:Nat)
    (h:followIds G ids c a b=some (t,x,y)) :
    Walk (G.map mathEdge) c t (ids.filterMap fun j=>(G.map mathEdge)[j-1]?) ∧
      cost (ids.filterMap fun j=>(G.map mathEdge)[j-1]?)=(↑x:Int)-↑y-((↑a:Int)-↑b) := by
  induction ids generalizing c a b with
  | nil =>
    simp [followIds] at h
    obtain ⟨rfl,rfl,rfl⟩:=h
    exact ⟨.nil c,by simp [CertifiedWalk.cost]⟩
  | cons j ids ih =>
    simp only [followIds] at h
    split at h
    · split at h
      · contradiction
      · rename_i e he
        split at h
        · rename_i hu
          have ⟨hw,hcost⟩:=ih e.v (a+e.a) (b+e.b) h
          simp only [List.getElem?_map] at hw hcost
          have hmem : mathEdge e∈G.map mathEdge := List.mem_map.mpr ⟨e,List.mem_of_getElem? he,rfl⟩
          simp only [List.filterMap_cons,List.getElem?_map,he,Option.map_some]
          refine ⟨?_,?_⟩
          · rw [←hu]
            exact .cons hmem hw
          · simp only [CertifiedWalk.cost,hcost,mathEdge]
            omega
        · contradiction
    · contradiction

theorem boundedSound (q:Input) (x y:Nat)
    (h:program.value 1 q.walkArgs=some (.tuple [.nat q.t,.nat x,.nat y])) :
    Walk q.edges q.s q.t q.path ∧ cost q.path=(↑x:Int)-↑y := by
  change program.value 1 [.tuple (q.G.map Edges.Edge.value),.nat q.G.length,maskVal q.ids,.nat (q.n-1),.nat q.s] = _ at h
  rw [bounded_value] at h
  split at h
  · cases he:followIds q.G q.ids q.s 0 0 with
    | none => simp [he,followValue,Edges.no] at h
    | some v =>
      rcases v with ⟨t,x',y'⟩
      simp [he,followValue] at h
      obtain ⟨rfl,rfl,rfl⟩:=h
      change Walk (q.G.map mathEdge) q.s q.t (q.ids.filterMap fun j=>(q.G.map mathEdge)[j-1]?) ∧ CertifiedWalk.cost (q.ids.filterMap fun j=>(q.G.map mathEdge)[j-1]?) = _
      simpa using follow_sound q.G q.ids q.s 0 0 _ _ _ he
  · simp [Edges.no] at h

#print axioms boundedSound
end LoomE3.ShortestShelf
